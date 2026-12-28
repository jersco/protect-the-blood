import { Failure } from 'blood'

let context
const open = new Map(), early = new Map()
// A browser lets sound begin only within a tap, and may take it back while the page is hidden.
for (const tap of ['pointerdown', 'touchend', 'keydown']) addEventListener(tap, () => { if (context?.state === 'suspended') context.resume() }, { capture: true, passive: true })
// Nobody listens to a page that is hidden, and it can stop nothing itself then.
document.addEventListener('visibilitychange', () => { if (document.hidden) context?.suspend(); else context?.resume() })

const ramp = ({ gain }, to, secs) => {
    const now = context.currentTime
    if (gain.cancelAndHoldAtTime) gain.cancelAndHoldAtTime(now)
    else { gain.cancelScheduledValues(now); gain.setValueAtTime(gain.value, now) }
    gain.linearRampToValueAtTime(Math.max(0, Math.min(1, to)), now + Math.max(secs, 0.02))
}

/** Parts that go round together. The first to be there sets the clock. */
class Loops {
    parts = new Map()
    constructor(files, length, lead, begun, failed) { Object.assign(this, { files, length, lead, begun, failed }) }
    blend(parts) {
        for (const { path, to, secs } of parts) {
            const part = this.parts.get(path)
            if (part) { part.to = to; part.secs = secs; if (part.gain) ramp(part.gain, to, secs) }
            else if (to > 0) { const made = { to, secs }; this.parts.set(path, made); this.fetch(path, made).catch((e) => { this.parts.delete(path); this.failed(e, path) }) }
        }
    }
    async fetch(path, part) {
        const url = await this.files.url(path), buffer = await context.decodeAudioData(await (await fetch(url)).arrayBuffer())
        URL.revokeObjectURL(url)
        if (this.closed) return
        part.gain = context.createGain()
        part.gain.gain.value = 0
        part.gain.connect(context.destination)
        part.source = Object.assign(context.createBufferSource(), { buffer, loop: true, loopStart: this.lead, loopEnd: this.lead + this.length })
        part.source.connect(part.gain)
        const at = context.currentTime + 0.05, first = this.clock === undefined
        this.clock ??= at
        part.source.start(at, this.lead + ((at - this.clock) % this.length))
        ramp(part.gain, part.to, part.secs)
        if (first) this.begun()
    }
    close() { this.closed = true; for (const { source, gain } of this.parts.values()) { source?.stop(); source?.disconnect(); gain?.disconnect() }; this.parts.clear() }
}

export default {
    async open({ parts, length, lead }, answers) {
        context ??= new AudioContext()
        if (context.state === 'suspended') context.resume()
        const loops = new Loops(this.files, length, lead, () => answers.send('begun'), (_, path) => answers.fail(new Failure('failed', `${path} cannot be played.`)))
        open.set(answers.id, loops)
        answers.onStop(() => { open.delete(answers.id); early.delete(answers.id); loops.close() })
        if (loops.closed) return
        loops.blend(parts)
        for (const more of early.get(answers.id) ?? []) loops.blend(more)
        early.delete(answers.id)
    },
    async blend({ id, parts }) {
        const loops = open.get(id)
        if (loops) loops.blend(parts)
        else early.set(id, [...(early.get(id) ?? []), parts])
    },
}
