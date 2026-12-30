// A wall of things seen as the game draws them: its own shaders (`scene/shaders.gen.blood`), its light and its angle, each
// in a cell of one canvas, turned about by a finger. It knows records, corners and triangles, and nothing of what they are.
const SIZES = { float32: [5126, 4, false], uint32: [5125, 4, true], sint32: [5124, 4, true], uint16: [5123, 2, true], sint16: [5122, 2, true], uint8: [5121, 1, true], sint8: [5120, 1, true] }
const NORMED = { unorm8: [5121, 1], snorm8: [5120, 1], unorm16: [5123, 2] }
function format(name) {
    const [kind, n] = name.split('x')
    return kind in NORMED ? { n: +n, type: NORMED[kind][0], whole: false, normed: true } : { n: +n, type: SIZES[kind][0], whole: SIZES[kind][2], normed: false }
}
function sections(code) {
    const found = { layout: '' }
    let now = 'layout'
    for (const line of code.split('\n')) if (line.startsWith('--- ')) found[(now = line.slice(4))] = ''; else found[now] += `${line}\n`
    return found
}
const FLOOR_V = `#version 300 es
in vec2 at; out vec2 p; uniform vec4 cell; uniform vec2 view;
void main() { p = cell.xy + (at * 0.5 + 0.5) * cell.zw; gl_Position = vec4((p / view * 2.0 - 1.0) * vec2(1.0, -1.0), 0.9999, 1.0); }`
// The ground under it: the game's own grass or stones, darker where the thing stands and away from the sun.
const FLOOR_F = `#version 300 es
precision highp float; in vec2 p; out vec4 color;
uniform vec2 origin; uniform float zoom, ang, foot, chosen, layer; uniform vec4 sun; uniform vec3 sky; uniform highp sampler2D ground;
void main() {
    vec2 q = (p - origin) / zoom; q.y *= 2.0;
    float c = cos(ang), s = sin(ang); vec2 g = vec2(c * q.x + s * q.y, -s * q.x + c * q.y) / 24.0;
    vec2 t = vec2(g.x + g.y, g.y - g.x) * 0.5;
    vec2 uv = fract(t / 7.0); vec2 cellat = vec2(mod(layer, 3.0), floor(layer / 3.0));
    vec2 full = vec2(textureSize(ground, 0)); vec3 own = pow(textureLod(ground, (cellat + clamp(uv, 0.003, 0.997)) / 3.0, max(0.0, log2(full.x / 3.0 / 7.0 / (48.0 * zoom)))).rgb, vec3(2.2));
    vec2 away = t - vec2(0.28, -0.96) * foot * 0.35 * min(0.7 / max(sun.w, 0.25), 1.6);
    float shade = 1.0 - 0.62 * (1.0 - smoothstep(foot * 0.55, foot * 1.35, length(away)));
    vec3 light = own * (sun.rgb * max(sun.w, 0.1) / sqrt(1.0 + sun.w * sun.w) * shade + sky * (0.6 + 0.4 * shade));
    float much = dot(light, vec3(0.25, 0.6, 0.15)); light = mix(light, vec3(much), 0.42);
    vec3 y = clamp(light * (2.51 * light + 0.03) / (light * (2.43 * light + 0.59) + 0.14), 0.0, 1.0);
    color = vec4(pow(y, vec3(1.0 / 2.2)) * mix(0.93, 1.12, chosen), 1.0);
}`

export class Wall {
    constructor(canvas) {
        this.canvas = canvas
        this.gl = canvas.getContext('webgl2', { antialias: true, alpha: false, preserveDrawingBuffer: true })
        this.programs = new Map(); this.textures = new Map(); this.files = new Map()
        this.floor = this.link(FLOOR_V, FLOOR_F)
        const gl = this.gl
        this.square = gl.createVertexArray(); gl.bindVertexArray(this.square); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
        const at = gl.getAttribLocation(this.floor, 'at'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null)
        this.door = gl.createBuffer(); this.numbers = gl.createBuffer()
        this.cells = []; this.across = 4; this.down = 3; this.turn = 0; this.time = 1
    }
    link(vertex, fragment) {
        const gl = this.gl, program = gl.createProgram()
        for (const [kind, code] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
            const stage = gl.createShader(kind)
            gl.shaderSource(stage, code); gl.compileShader(stage); gl.attachShader(program, stage)
            if (!gl.getShaderParameter(stage, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(stage))
        }
        gl.linkProgram(program)
        if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
        return program
    }
    /** The game's shader of that name, as `shaders.gen.blood` has it: given again, it is seen at once. */
    shader(name, code) {
        const gl = this.gl, parts = sections(code), program = this.link(parts.vertex, parts.fragment), made = { program, record: 0, shape: 0, fields: [], shapes: [] }
        for (const line of parts.layout.split('\n')) {
            const [what, a, b, c] = line.split(' ')
            if (what === 'record' || what === 'shape') made[what] = +a
            else if (what === 'field' || what === 'shape_field') made[what === 'field' ? 'fields' : 'shapes'].push([+a, format(b), +c])
        }
        for (const stage of ['vs', 'fs']) {
            for (const [block, at] of [['door', 0], ['numbers', 1]]) { const i = gl.getUniformBlockIndex(program, `${block}_${stage}`); if (i !== gl.INVALID_INDEX) gl.uniformBlockBinding(program, i, at) }
            const at = gl.getUniformLocation(program, `picture0_${stage}`)
            if (at) { gl.useProgram(program); gl.uniform1i(at, 0) }
        }
        this.programs.set(name, made)
    }
    /** A sheet of `across` by `down` squares as layers that repeat, the way a door cuts it. */
    async stuffs(name, url, across, down) {
        const gl = this.gl, bitmap = await createImageBitmap(await (await fetch(url)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), w = bitmap.width / across, h = bitmap.height / down
        const whole = gl.createTexture(), copy = gl.createFramebuffer(), array = gl.createTexture()
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false)
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, whole); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bitmap)
        gl.bindFramebuffer(gl.FRAMEBUFFER, copy); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, whole, 0)
        gl.bindTexture(gl.TEXTURE_2D_ARRAY, array); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1 + Math.floor(Math.log2(w)), gl.RGBA8, w, h, across * down)
        for (let i = 0; i < across * down; i++) gl.copyTexSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, (i % across) * w, Math.floor(i / across) * h, w, h)
        gl.generateMipmap(gl.TEXTURE_2D_ARRAY)
        for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.REPEAT]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v)
        gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(copy); gl.deleteTexture(whole)
        this.textures.set(name, array)
    }
    async ground(url) {
        const gl = this.gl, bitmap = await createImageBitmap(await (await fetch(url)).blob(), { premultiplyAlpha: 'none' })
        this.earth = gl.createTexture()
        gl.bindTexture(gl.TEXTURE_2D, this.earth); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bitmap); gl.generateMipmap(gl.TEXTURE_2D)
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    }
    /** Corners and triangles for the chip. Let go of them with `drop`. */
    shape(v, i) {
        const gl = this.gl, made = { v: gl.createBuffer(), i: gl.createBuffer(), n: i.length / 2 }
        gl.bindVertexArray(null)
        gl.bindBuffer(gl.ARRAY_BUFFER, made.v); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW)
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, made.i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, i, gl.STATIC_DRAW)
        return made
    }
    drop(shape) { if (shape) { this.gl.deleteBuffer(shape.v); this.gl.deleteBuffer(shape.i) } }
    size() { const ratio = Math.min(devicePixelRatio || 1, 2), w = this.canvas.clientWidth, h = this.canvas.clientHeight; if (this.canvas.width !== Math.round(w * ratio) || this.canvas.height !== Math.round(h * ratio)) { this.canvas.width = Math.round(w * ratio); this.canvas.height = Math.round(h * ratio) } return { ratio, w, h } }
    box(k) { const w = this.canvas.clientWidth / this.across, h = this.canvas.clientHeight / this.down; return { x: (k % this.across) * w, y: Math.floor(k / this.across) * h, w, h } }
    /** Which cell a place of the canvas is in. */
    at(x, y) { return Math.floor(y / (this.canvas.clientHeight / this.down)) * this.across + Math.floor(x / (this.canvas.clientWidth / this.across)) }
    /** Paints all cells: `{ draws: [{ shader, records, shape, texture }], wide, high, foot, zoom, chosen }`, sizes in tiles. */
    paint(numbers, { layer = 0 } = {}) {
        const gl = this.gl, { ratio, w, h } = this.size(), c = Math.cos(this.turn), s = Math.sin(this.turn)
        gl.viewport(0, 0, this.canvas.width, this.canvas.height)
        gl.disable(gl.SCISSOR_TEST); gl.clearColor(0.07, 0.07, 0.08, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
        gl.enable(gl.SCISSOR_TEST); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
        gl.bindBuffer(gl.UNIFORM_BUFFER, this.numbers); gl.bufferData(gl.UNIFORM_BUFFER, numbers, gl.DYNAMIC_DRAW)
        gl.bindBufferBase(gl.UNIFORM_BUFFER, 1, this.numbers)
        this.cells.forEach((cell, k) => {
            if (!cell || k >= this.across * this.down) return
            const pad = cell.pad ?? 15, b = this.box(k), high = cell.high * 29.394, wide = cell.wide * 34
            const zoom = (cell.zoom ?? 1) * Math.min(b.w / (2 * wide + pad), b.h / (high + wide * 1.25 + pad)), origin = [b.x + b.w / 2, b.y + b.h / 2 + (high * 0.5 - wide * 0.02) * zoom]
            gl.scissor(Math.round((b.x + 1) * ratio), Math.round(this.canvas.height - (b.y + b.h - 1) * ratio), Math.round((b.w - 2) * ratio), Math.round((b.h - 2) * ratio))
            if (this.earth) {
                gl.useProgram(this.floor); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.bindVertexArray(this.square)
                const u = (name) => gl.getUniformLocation(this.floor, name)
                gl.uniform4f(u('cell'), b.x, b.y, b.w, b.h); gl.uniform2f(u('view'), w, h); gl.uniform2f(u('origin'), ...origin); gl.uniform1f(u('zoom'), zoom); gl.uniform1f(u('ang'), this.turn)
                gl.uniform1f(u('foot'), cell.foot ?? 1); gl.uniform1f(u('chosen'), cell.chosen ? 1 : 0); gl.uniform1f(u('layer'), layer); gl.uniform4fv(u('sun'), numbers.subarray(0, 4)); gl.uniform3fv(u('sky'), numbers.subarray(4, 7))
                gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.earth); gl.uniform1i(u('ground'), 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
            }
            const door = new Float32Array(28)
            door.set([w, h, ratio, this.time, ...origin, zoom, 1, b.x, b.y, b.w, b.h, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 0, 0, c, -s, s / 2, c / 2])
            gl.bindBuffer(gl.UNIFORM_BUFFER, this.door); gl.bufferData(gl.UNIFORM_BUFFER, door, gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, this.door)
            for (const draw of cell.draws) this.draw(draw)
        })
        gl.disable(gl.SCISSOR_TEST)
    }
    draw({ shader, records, shape, texture }) {
        const gl = this.gl, made = this.programs.get(shader)
        if (!made || !shape) return
        gl.useProgram(made.program); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); gl.frontFace(gl.CCW); gl.enable(gl.BLEND)
        if (texture) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.textures.get(texture)) }
        this.array ??= gl.createVertexArray(); this.record ??= gl.createBuffer()
        gl.bindVertexArray(this.array)
        for (let i = 0; i < 12; i++) gl.disableVertexAttribArray(i)
        const lay = (fields, stride, each) => { for (const [at, f, from] of fields) { gl.enableVertexAttribArray(at); f.whole ? gl.vertexAttribIPointer(at, f.n, f.type, stride, from) : gl.vertexAttribPointer(at, f.n, f.type, f.normed, stride, from); gl.vertexAttribDivisor(at, each) } }
        gl.bindBuffer(gl.ARRAY_BUFFER, this.record); gl.bufferData(gl.ARRAY_BUFFER, records, gl.STREAM_DRAW); lay(made.fields, made.record, 1)
        gl.bindBuffer(gl.ARRAY_BUFFER, shape.v); lay(made.shapes, made.shape, 0)
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, shape.i)
        gl.drawElementsInstanced(gl.TRIANGLES, shape.n, gl.UNSIGNED_SHORT, 0, records.byteLength / made.record)
        gl.bindVertexArray(null)
    }
}

const byte = (x) => Math.round(Math.min(Math.max(x, 0), 1) * 255)
/** A building's record (`Solid` in Life's shader/shape.blood). */
export function solidRecord(own) {
    const out = new ArrayBuffer(56), f = new Float32Array(out), b = new Uint8Array(out)
    f.set([0, 0, 0, 1])
    b.set([128, 128, 128, 255, ...own.map(byte), 0], 32)
    return b
}
/** A person's record (`Person` in scene/shader/person.blood): `kind` is what they do, `dress` what they have on. */
export function personRecord({ kind, facing = 0, beat = 0, seed = 0, dress, tint, tall = 19, x = 0, y = 0 }) {
    const out = new ArrayBuffer(40), v = new DataView(out)
    ;[x, y, 0, tall].forEach((n, i) => v.setFloat32(4 * i, n, true))
    ;[Math.round(((facing % 1) + 1) % 1 * 65535), Math.round(((beat % 1) + 1) % 1 * 65535), seed, kind].forEach((n, i) => v.setUint16(16 + 2 * i, n, true))
    v.setUint32(24, dress.wears >>> 0, true)
    ;[...tint.map(byte), 255, 0, dress.main, dress.other, Math.min(Math.round(dress.broad * 2.55), 255), 0, 0, 255, 0].forEach((n, i) => v.setUint8(28 + i, n))
    return new Uint8Array(out)
}
