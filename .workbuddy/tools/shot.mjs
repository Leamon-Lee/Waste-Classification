import { createCanvas, loadImage } from '@napi-rs/canvas'
import fs from 'fs'
import path from 'path'
const [,, svgPath, outPng, w='1600'] = process.argv
const svg = fs.readFileSync(svgPath, 'utf8')
const width = parseInt(w)
// read width/height from svg root
let height = 900
const m = svg.match(/<svg[^>]*\bheight="([\d.]+)"/)
const mw = svg.match(/<svg[^>]*\bwidth="([\d.]+)"/)
if (m) height = Math.round(parseFloat(m[1]) * (width / (mw ? parseFloat(mw[1]) : width)))
const canvas = createCanvas(width, height)
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#ffffff'
ctx.fillRect(0,0,width,height)
const img = await loadImage('data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64'))
ctx.drawImage(img, 0, 0, width, height)
fs.writeFileSync(outPng, canvas.toBuffer('image/png'))
console.log('saved', outPng, width, height)
