// 将 SVG 渲染为不透明 RGB PNG（无 alpha 通道），避免 Word 渲染 RGBA 时出现绿色条纹
import { createCanvas, loadImage } from '@napi-rs/canvas'
import fs from 'fs'
const [,, svgPath, outPng, scale='0.55'] = process.argv
let svg = fs.readFileSync(svgPath, 'utf8')
const sc = parseFloat(scale)
const mw = svg.match(/<svg[^>]*\bwidth="([\d.]+)"/)
const mh = svg.match(/<svg[^>]*\bheight="([\d.]+)"/)
const origW = parseFloat(mw[1]), origH = parseFloat(mh[1])
svg = svg.replace(/<svg([^>]*)\bwidth="[\d.]+"([^>]*)\bheight="[\d.]+"/, `<svg$1width="${origW*sc}"$2height="${origH*sc}"`)
const canvas = createCanvas(Math.round(origW*sc), Math.round(origH*sc))
const ctx = canvas.getContext('2d')
ctx.fillStyle = '#ffffff'
ctx.fillRect(0,0,canvas.width,canvas.height)
const img = await loadImage('data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64'))
ctx.drawImage(img, 0, 0)
// 输出 JPEG 作为中间格式（RGB，无 alpha），再用 canvas 读回编码为 RGB PNG
const jpg = canvas.toBuffer('image/jpeg', 95)
const img2 = await loadImage(jpg)
const c2 = createCanvas(canvas.width, canvas.height)
const x2 = c2.getContext('2d')
x2.fillStyle = '#ffffff'; x2.fillRect(0,0,c2.width,c2.height)
x2.drawImage(img2, 0, 0)
// 强制去掉 alpha：用 dataURL 不行，直接用 toBuffer('image/png') 仍是 RGBA；改用纯 RGB 像素重新编码
const imgData = x2.getImageData(0,0,c2.width,c2.height)
const rgb = Buffer.alloc(c2.width*c2.height*3)
for (let i=0,j=0;i<imgData.data.length;i+=4){ rgb[j++]=imgData.data[i]; rgb[j++]=imgData.data[i+1]; rgb[j++]=imgData.data[i+2]; }
// 使用 zlib 手工写 PNG（color type 2 = RGB, 无 alpha）
import zlib from 'zlib'
function crc32(buf){ let c, crc=0xFFFFFFFF; for (let n=0;n<buf.length;n++){ c=(crc^buf[n])&0xff; for(let k=0;k<8;k++) c = c&1 ? 0xEDB88320 ^ (c>>>1) : c>>>1; crc=(crc>>>8)^c; } return (crc^0xFFFFFFFF)>>>0 }
function chunk(type, data){ const len=Buffer.alloc(4); len.writeUInt32BE(data.length); const t=Buffer.from(type,'latin1'); const crc=Buffer.alloc(4); crc.writeUInt32BE(crc32(Buffer.concat([t,data]))>>>0); return Buffer.concat([len,t,data,crc]) }
const w=c2.width, h=c2.height
const raw = Buffer.alloc((w*3+1)*h)
for (let y=0;y<h;y++){ raw[y*(w*3+1)]=0; rgb.copy(raw, y*(w*3+1)+1, y*w*3, (y+1)*w*3) }
const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w,0); ihdr.writeUInt32BE(h,4); ihdr[8]=8; ihdr[9]=2; ihdr[10]=0; ihdr[11]=0; ihdr[12]=0
const png = Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]), chunk('IHDR',ihdr), chunk('IDAT', zlib.deflateSync(raw, {level:9})), chunk('IEND', Buffer.alloc(0))])
fs.writeFileSync(outPng, png)
console.log('saved RGB', outPng, w, h)
