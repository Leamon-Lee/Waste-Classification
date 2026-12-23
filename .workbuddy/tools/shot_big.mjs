import { createCanvas, loadImage } from '@napi-rs/canvas'
import fs from 'fs'
const [,, svgPath, outPng, scale='0.5'] = process.argv
let svg = fs.readFileSync(svgPath, 'utf8')
const sc = parseFloat(scale)
const mw = svg.match(/<svg[^>]*\bwidth="([\d.]+)"/); const mh = svg.match(/<svg[^>]*\bheight="([\d.]+)"/)
const ow = parseFloat(mw[1]), oh = parseFloat(mh[1])
const W = Math.round(ow*sc), H = Math.round(oh*sc)
svg = svg.replace(/<svg([^>]*)\bwidth="[\d.]+"([^>]*)\bheight="[\d.]+"/, `<svg$1width="${W}"$2height="${H}"`)
const canvas = createCanvas(W, H)
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#ffffff'; ctx.fillRect(0,0,W,H)
const img = await loadImage('data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64'))
ctx.drawImage(img, 0, 0)
const rc = canvas.toBuffer('image/png')
// convert RGBA -> RGB (drop alpha) reusing zlib: simpler: output jpeg
fs.writeFileSync(outPng.replace(/\.png$/,'.jpg'), canvas.toBuffer('image/jpeg', 95))
console.log('saved jpg', W, H)
