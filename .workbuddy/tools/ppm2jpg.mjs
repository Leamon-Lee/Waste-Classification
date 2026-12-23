import { createCanvas } from '@napi-rs/canvas'
import fs from 'fs'
const [,, ppmPath, jpgPath, w='3600', h='1500', quality='92'] = process.argv
const W=parseInt(w), H=parseInt(h)
const buf = fs.readFileSync(ppmPath)
// parse PPM header
let pos=0; const lines=[]
while(lines.length<3){ const nl=buf.indexOf(10,pos); const line=buf.slice(pos,nl).toString(); lines.push(line); pos=nl+1; }
const pixels = buf.slice(pos)
const canvas = createCanvas(W, H)
const ctx = canvas.getContext('2d')
const imgData = ctx.createImageData(W, H)
for(let i=0,j=0;i<W*H;i++){ imgData.data[i*4]=pixels[j++]; imgData.data[i*4+1]=pixels[j++]; imgData.data[i*4+2]=pixels[j++]; imgData.data[i*4+3]=255; }
ctx.putImageData(imgData, 0, 0)
fs.writeFileSync(jpgPath, canvas.toBuffer('image/jpeg', parseInt(quality)))
console.log('jpg written', fs.statSync(jpgPath).size)
