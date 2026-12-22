const api = require('../../utils/api')
const { ui, get, save } = require('../../utils/ui')

function format(data) {
  const confident = data.confidence >= 50
  const predictions = data.top_predictions || []
  const choices = confident ? predictions.slice(1).filter(p => p.score > 5) : predictions.slice(0, 5)
  return {
    label: data.label, name: data.display_name || data.label, category: data.category,
    icon: (data.category_info || {}).icon || '', confident,
    score: data.confidence.toFixed(1), ms: data.inference_ms,
    choices: choices.map(p => ({ label: p.label, name: p.display_name || p.label, score: p.score.toFixed(1) })),
    tips: (data.guide || {}).tips || [], time: new Date().toLocaleString()
  }
}

Page({
  ...ui,
  data: { tab: 0, camera: false, ready: false, auto: false, busy: false,
    status: 'checking', today: '–', year: '–', history: [], path: '', error: '' },
  localize() {
    const localize = require('../../utils/localize')
    const history = get('history', []).map(row => localize(row, this.data.en))
    this.setData({ history, result: localize(this.data.result, this.data.en) })
  },
  onShow() {
    this.visible = true
    this.sync()

    this.refresh()
    clearInterval(this.poll)
    this.poll = setInterval(() => this.refresh(), 30000)
    if (this.pendingPath) {
      const path = this.pendingPath
      this.pendingPath = ''
      this.run(path)
    }
  },
  onHide() {
    this.visible = false
    clearInterval(this.poll)
    this.stop()
    clearTimeout(this.updateTimer)
  },
  onUnload() { this.onHide() },
  refresh() {
    const seq = this.seq = (this.seq || 0) + 1
    const update = patch => { if (this.visible && seq === this.seq) this.setData(patch) }
    api.health().then(h => update({ status: h.classifier_loaded ? 'ready' : 'pending' }))
      .catch(() => update({ status: 'offline' }))
    for (const days of [1, 365]) {
      const key = days === 1 ? 'today' : 'year'
      api.stats(days).then(s => update({ [key]: s.total })).catch(() => update({ [key]: '–' }))
    }
  },
  guide(e) {
    getApp().guideCategory = e.currentTarget.dataset.category
    wx.switchTab({ url: '/pages/guide/guide', fail: () => { getApp().guideCategory = '' } })
  },
  reset() {
    this.setData({ path: '', result: null, error: '' })
  },
  start() {
    this.setData({ camera: true, ready: false, path: '', error: '', result: null })
  },
  initialized() { if (this.data.camera) this.setData({ ready: true }) },
  stop() {
    clearTimeout(this.timer)
    this.job = null
    this.setData({ camera: false, auto: false, busy: false, ready: false })
  },
  denied() { this.stop(); this.setData({ error: 'access' }) },
  settings() {
    wx.openSetting({ success: res => { if (res.authSetting['scope.camera']) this.start() } })
  },
  toggle(e) {
    this.setData({ auto: e.detail.value })
    this.schedule()
  },
  schedule() {
    clearTimeout(this.timer)
    if (this.visible && this.data.auto && this.data.ready && !this.data.busy) {
      this.timer = setTimeout(() => this.capture(), 3000)
    }
  },
  async choose(e) {
    if (this.data.busy) return
    this.stop()
    try {
      const media = await api.call(wx.chooseMedia, { count: 1, mediaType: ['image'],
        sourceType: [e.currentTarget.dataset.source], sizeType: ['compressed'] })
      const path = media.tempFiles[0].tempFilePath
      this.setData({ path, result: null, error: '' })
      if (this.visible) this.run(path)
      else this.pendingPath = path
    } catch (err) {
      if (!/cancel/.test(err.errMsg || '')) {
        const error = api.mediaError(err, 'readError')
        console.warn('Media selection failed', this.data.t[error])
        this.setData({ error })
      }
    }
  },
  capture() { if (this.data.ready) this.run() },
  retry() { if (this.data.path) this.run(this.data.path); else this.capture() },
  async run(path) {
    if (this.job || !this.visible) return
    clearTimeout(this.timer)
    const job = this.job = {}
    const active = () => this.job === job && this.visible
    this.setData({ busy: true, error: '', result: this.data.auto ? this.data.result : null })
    try {
      if (!path) {
        const camera = wx.createCameraContext()
        const photo = await api.call(camera.takePhoto.bind(camera), { quality: 'normal' })
        path = photo.tempImagePath
        if (!path) throw Error('captureFailed')
      }
      if (!active()) return
      const result = require('../../utils/localize')(format(await api.predict(path, active)), this.data.en)
      if (!active()) return
      const history = this.data.history
      if (result.confident) {
        history.unshift(result)
        history.splice(50)
        save('history', history)
      }
      this.setData({ result, history, status: 'ready' })
      clearTimeout(this.updateTimer)
      this.updateTimer = setTimeout(() => this.refresh(), 450)
    } catch (err) {
      if (!active()) return
      const fallback = path ? 'failed' : 'captureFailed'
      const error = err && ['large','readError','failed','loginRequired','offline'].includes(err.message)
        ? err.message : api.mediaError(err, fallback)
      this.setData({ auto: false, result: null, error })
    } finally {
      if (active()) {
        this.job = null
        this.setData({ busy: false })
        this.schedule()
      }
    }
  }
})
