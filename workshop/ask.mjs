// Runs a piece of JavaScript in the open studio and prints what it gives: `node workshop/ask.mjs 'await sheet("day", HOURS)'`.
// The words it may use are at the end of page.js.
import { request } from 'node:http'
const code = process.argv[2], port = process.env.STUDIO ?? 8410
const q = request({ host: '127.0.0.1', port, path: '/studio/ask', method: 'POST', headers: { 'x-studio': '1' } }, (r) => {
    let said = ''
    r.on('data', (d) => (said += d))
    r.on('end', () => { console.log(said); process.exit(r.statusCode === 200 ? 0 : 1) })
})
q.on('error', (e) => { console.error(e.code === 'ECONNREFUSED' ? 'The studio is not running: node workshop/studio.mjs' : e.message); process.exit(1) })
q.setTimeout(+(process.env.WAIT ?? 45000), () => { console.error('no answer'); process.exit(1) })
q.end(code)
