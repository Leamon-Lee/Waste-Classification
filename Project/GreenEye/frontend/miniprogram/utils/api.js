const { get } = require('./ui')
const { baseURL } = require('../config')

function mediaError(err, fallback) {
  const message = err && (err.errMsg || err.message) || ''
  return /login is required|access_token missing/i.test(message) ? 'loginRequired' : fallback
}

function call(api, options) {
  return new Promise((resolve, reject) => {
    api({ ...options, success: resolve, fail: reject })
  })
}

async function request(path, data) {
  const res = await call(wx.request, {
    url: baseURL + path + (path.includes('?') ? '&' : '?') + 'lang=' + (get('lang','en') === 'zh' ? 'zh' : 'en'), method: data ? 'POST' : 'GET',
    data: data || {}, timeout: 60000,
    header: { 'content-type': 'application/json' }
  }).catch(err => { throw Error(mediaError(err, 'offline')) })
  if (res.statusCode === 413) throw Error('large')
  if (res.statusCode !== 200 || !res.data) throw Error('failed')
  return res.data
}

async function predict(filePath, active) {
  const fs = wx.getFileSystemManager()
  const read = path => call(fs.readFile.bind(fs), { filePath: path, encoding: 'base64' })
  const limit = 10 * 1024 * 1024
  let image
  try {
    const { size } = await call(fs.getFileInfo.bind(fs), { filePath })
    if (size <= limit * 0.75) image = (await read(filePath)).data
    else {
      const compressed = await call(wx.compressImage, { src: filePath, quality: 65 })
      image = (await read(compressed.tempFilePath)).data
    }
  } catch (e) { throw Error(mediaError(e, 'readError')) }
  return predictBase64(image, active)
}

async function predictBase64(image, active) {
  const limit = 10 * 1024 * 1024
  if (!image || image.length > limit) throw Error('large')
  if (!active()) throw Error('cancel')
  const result = await request('/api/predict', { image })
  if (!result.success || !result.label) throw Error('failed')
  return result
}

module.exports = { call, mediaError, predict, predictBase64, health: () => request('/api/health'),
  stats: days => request('/api/stats?days=' + days) }
