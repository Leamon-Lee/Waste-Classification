import { createCanvas, loadImage } from '@napi-rs/canvas'
import fs from 'fs'
const [,, svgPath, outJpg, scale='0.55', q='92'] = process.argv
let svg = fs.readFileSync(svgPath, 'utf8')
const sc = parseFloat(scale)
const mw = svg.match(/<svg[^>]*\bwidth="([\d.]+)"/)
const mh = svg.match(/<svg[^>]*\bheight="([\d.]+)"/)
const origW = parseFloat(mw[1]), origH = parseFloat(mh[1])
svg = svg.replace(/<svg([^>]*)\bwidth="[\d.]+"([^>]*)\bheight="[\d.]+"/, `<svg$1width="${origW*sc}"$2height="${origH*sc}"`)
const canvas = createCanvas(Math.round(origW*sc), Math.round(origH*sc))
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#ffffff'; ctx.fillRect(0,0,canvas.width,canvas.height)
const img = await loadImage('data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64'))
ctx.drawImage(img, 0, 0)
fs.writeFileSync(outJpg, canvas.toBuffer('image/jpeg', parseInt(q)))
console.log('jpg saved', outJpg, canvas.width, canvas.height)
