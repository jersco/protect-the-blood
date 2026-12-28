import AVFoundation

final class LayersPlugin: Plugin, LayersCalls {
    private var open: [Int: Loops] = [:]
    private var early: [Int: [LayersPart]] = [:]

    func open(parts: [LayersPart], length: Double, lead: Double, answers: Answers<LayersEvent>) async throws {
        try answers.hold(.effect)
        let id = answers.id
        let loops = Loops(length: length, lead: lead, begun: { answers.send(.begun) }, failed: { answers.fail($0) })
        open[id] = loops
        answers.whenOver { [weak self] in
            self?.open.removeValue(forKey: id)
            self?.early.removeValue(forKey: id)
            loops.close()
        }
        loops.blend(parts + (early.removeValue(forKey: id) ?? []))
    }

    func blend(id: Int, parts: [LayersPart]) async throws {
        if let loops = open[id] { loops.blend(parts) } else { early[id, default: []] += parts }
    }
}

/// One turn of a loop, read once and only played from then on.
private struct Turn: @unchecked Sendable {
    let buffer: AVAudioPCMBuffer

    static func read(_ url: URL, length: Double, lead: Double) throws -> Turn {
        let file = try AVAudioFile(forReading: url), rate = file.processingFormat.sampleRate
        let many = AVAudioFrameCount((length * rate).rounded())
        file.framePosition = AVAudioFramePosition((lead * rate).rounded())
        guard let buffer = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: many) else { throw Failure(.failed, "There is no room for \(url.lastPathComponent).") }
        // A file may be read in several goes.
        while buffer.frameLength < many {
            let left = many - buffer.frameLength
            guard let some = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: left) else { break }
            try file.read(into: some, frameCount: left)
            if some.frameLength == 0 { throw Failure(.failed, "\(url.lastPathComponent) is shorter than its loop.") }
            Turn.copy(some, from: 0, many: some.frameLength, to: buffer)
        }
        return Turn(buffer: buffer)
    }

    /// What is left of the turn from `frame` on.
    func rest(from frame: AVAudioFrameCount) -> AVAudioPCMBuffer? {
        guard frame > 0, let left = AVAudioPCMBuffer(pcmFormat: buffer.format, frameCapacity: buffer.frameLength - frame) else { return nil }
        Turn.copy(buffer, from: frame, many: buffer.frameLength - frame, to: left)
        return left
    }

    private static func copy(_ from: AVAudioPCMBuffer, from start: AVAudioFrameCount, many: AVAudioFrameCount, to: AVAudioPCMBuffer) {
        guard let source = from.floatChannelData, let target = to.floatChannelData else { return }
        for c in 0..<Int(from.format.channelCount) { (target[c] + Int(to.frameLength)).update(from: source[c] + Int(start), count: Int(many)) }
        to.frameLength += many
    }
}

/// Parts that go round together. The first to be there sets the clock, and is never stopped before the others.
@MainActor private final class Loops {
    @MainActor private final class Part {
        let node = AVAudioPlayerNode()
        var turn: Turn?
        var to: Double, step = 0.0, level = 0.0
        init(to: Double, secs: Double) { self.to = to; aim(to, secs) }
        func aim(_ to: Double, _ secs: Double) { self.to = max(0, min(1, to)); step = abs(self.to - level) / max(secs, 0.02) * Loops.beat }
    }
    private static let beat = 1.0 / 30
    /// Seconds from asking a part to play until it does.
    private static let soon = 0.15
    private let engine = AVAudioEngine()
    private var parts: [String: Part] = [:]
    private var first: Part?
    /// When the first one began, by the clock of the device.
    private var clock: UInt64 = 0
    private var fades: Timer?
    private var changes: NSObjectProtocol?
    private let length: Double, lead: Double, begun: () -> Void, failed: (Error) -> Void
    private var closed = false

    init(length: Double, lead: Double, begun: @escaping () -> Void, failed: @escaping (Error) -> Void) {
        self.length = length
        self.lead = lead
        self.begun = begun
        self.failed = failed
        // Other headphones, another speaker: the engine has stopped and has to be begun again.
        changes = NotificationCenter.default.addObserver(forName: .AVAudioEngineConfigurationChange, object: engine, queue: .main) { [weak self] _ in MainActor.assumeIsolated { self?.again() } }
    }

    func blend(_ asked: [LayersPart]) {
        if first != nil, !engine.isRunning { again() }
        for one in asked {
            if let part = parts[one.path] {
                part.aim(one.to, one.secs)
            } else if one.to > 0 {
                let part = Part(to: one.to, secs: one.secs)
                parts[one.path] = part
                fetch(one.path, part, one.secs)
            }
        }
        fade()
    }

    func close() {
        closed = true
        fades?.invalidate()
        if let changes { NotificationCenter.default.removeObserver(changes) }
        engine.stop()
        parts = [:]
    }

    private func fetch(_ path: String, _ part: Part, _ secs: Double) {
        let url = BloodFiles.url(path), length = length, lead = lead
        Task {
            do {
                let turn = try await Task.detached { try Turn.read(url, length: length, lead: lead) }.value
                guard !closed else { return }
                part.turn = turn
                part.node.volume = 0
                engine.attach(part.node)
                engine.connect(part.node, to: engine.mainMixerNode, format: turn.buffer.format)
                try begin(part)
                part.aim(part.to, secs)
                fade()
            } catch {
                parts.removeValue(forKey: path)
                failed(error)
            }
        }
    }

    /// Plays a part from where the first one is.
    private func begin(_ part: Part) throws {
        guard let turn = part.turn else { return }
        if !engine.isRunning { try engine.start() }
        let soon = AVAudioTime.hostTime(forSeconds: Loops.soon), rate = turn.buffer.format.sampleRate
        var at = mach_absolute_time() + soon
        guard let first else {
            clock = at
            first = part
            part.node.scheduleBuffer(turn.buffer, at: nil, options: .loops)
            part.node.play(at: AVAudioTime(hostTime: at))
            return begun()
        }
        // By the first one's own count; before it is heard at all, by the moment it will be.
        var frame: Int64
        if let now = first.node.lastRenderTime, now.isHostTimeValid, let there = first.node.playerTime(forNodeTime: now), there.sampleTime >= 0 {
            at = now.hostTime + soon
            frame = there.sampleTime + Int64((Loops.soon * rate).rounded())
        } else {
            at = max(at, clock)
            frame = Int64((AVAudioTime.seconds(forHostTime: at - clock) * rate).rounded())
        }
        frame %= Int64(turn.buffer.frameLength)
        if let rest = turn.rest(from: AVAudioFrameCount(frame)) { part.node.scheduleBuffer(rest) }
        part.node.scheduleBuffer(turn.buffer, at: nil, options: .loops)
        part.node.play(at: AVAudioTime(hostTime: at))
    }

    /// All parts from the beginning, at one moment.
    private func again() {
        guard !closed, first != nil else { return }
        do { try engine.start() } catch { return failed(error) }
        clock = mach_absolute_time() + AVAudioTime.hostTime(forSeconds: Loops.soon)
        let at = AVAudioTime(hostTime: clock)
        for part in parts.values {
            guard let turn = part.turn else { continue }
            part.node.stop()
            part.node.scheduleBuffer(turn.buffer, at: nil, options: .loops)
            part.node.play(at: at)
        }
    }

    /// Goes on for as long as a part is not yet as loud as it should be.
    private func fade() {
        guard fades == nil, !closed else { return }
        let timer = Timer(timeInterval: Loops.beat, repeats: true) { [weak self] timer in
            MainActor.assumeIsolated {
                guard let self else { return timer.invalidate() }
                var moves = false
                for part in self.parts.values where part.turn != nil && part.level != part.to {
                    part.level = part.level < part.to ? min(part.to, part.level + part.step) : max(part.to, part.level - part.step)
                    part.node.volume = Float(part.level)
                    moves = true
                }
                if !moves { timer.invalidate(); self.fades = nil }
            }
        }
        RunLoop.main.add(timer, forMode: .common)
        fades = timer
    }
}
