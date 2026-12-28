// The light of the hours as `show/land/light.blood` has it: its table is read from the source, so that what is changed there is seen here.
const part = (a, b, t) => a + (b - a) * t
const numbers = (s) => [...s.matchAll(/-?\d+\.\d+/g)].map((m) => +m[0])

export function readHours(source) {
    const hours = [...source.matchAll(/Hour \{ at: ([\d.]+), sun: \[([^\]]+)\], sky: \[([^\]]+)\], haze: \[([^\]]+)\], shafts: ([\d.]+) \}/g)]
        .map(([, at, sun, sky, haze, shafts]) => ({ at: +at, sun: numbers(sun), sky: numbers(sky), haze: numbers(haze), shafts: +shafts }))
    return { hours, bleak: +(source.match(/const BLEAK: f32 = ([\d.]+)/)?.[1] ?? 0.75) }
}

/** What the shaders of the land are told, for a minute of the day; `snow` 0 to 1, `lamp` one light at the foot of what is shown. */
export function lightAt({ hours, bleak }, minute, { snow = 0, stuffs = 62 } = {}) {
    let i = 0
    while (i + 1 < hours.length && hours[i + 1].at <= minute) i++
    const a = hours[i], b = hours[(i + 1) % hours.length], end = i + 1 === hours.length ? 1300 : b.at, t = Math.min(Math.max((minute - a.at) / (end - a.at), 0), 1)
    const sun = a.sun.map((x, k) => part(x, b.sun[k], t)), sky = a.sky.map((x, k) => part(x, b.sky[k], t)), haze = a.haze.map((x, k) => part(x, b.haze[k], t))
    const dark = minute < 300 || minute > 1260 ? 1 : minute < 400 ? (400 - minute) / 100 : minute > 1100 ? (minute - 1100) / 160 : 0, back = 0.13 * Math.min(sun[3] + 0.35, 1)
    const out = new Float32Array(6 * 4 + 40 * 4 + 4 + 8 * 4)
    out.set([...sun, ...sky, Math.min(Math.max((dark - 0.375) / 0.625, 0), 1)])
    out.set([sun[0] * back + 0.4 * sky[0], sun[1] * back * 0.92 + 0.4 * sky[1], sun[2] * back * 0.66 + 0.3 * sky[2], dark, ...haze, snow > 0 ? 17 : 40, snow, 0, 1 + bleak], 8)
    // One lamp stands before it when it is dark.
    out.set([stuffs, 0, dark, dark > 0 ? 1 : 0, 10, 46, 150, 0.8], 20)
    out[184] = 1
    return out
}
