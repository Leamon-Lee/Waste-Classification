const { ui } = require('../../utils/ui')
const api = require('../../utils/api')

function dailySeries(data, days) {
  const counts = {}
  data.daily.forEach(d => { counts[d.day] = d.count })
  const end = Date.parse(data.end_date.slice(0, 10) + 'T00:00:00Z')
  const max = Math.max(1, ...data.daily.map(d => d.count))
  return Array.from({ length: days }, (_, i) => {
    const date = new Date(end - (days - 1 - i) * 86400000).toISOString().slice(0, 10)
    const count = counts[date] || 0
    return { date: date.slice(5), count, height: Math.round(count / max * 100) }
  })
}

Page({
  ...ui,
  data: { tab: 2, ranges: [1, 7, 14, 30, 90], days: 7, loading: true },
  onShow() { this.sync() },
  localize() { this.load() },
  range(e) { this.setData({ days: e.currentTarget.dataset.days }); this.load() },
  async load() {
    const token = this.token = {}
    const days = this.data.days
    this.setData({ loading: true, failed: false })
    try {
      const health = await api.health()
      if (health.status !== 'ok') throw Error()
      const data = await api.stats(days)
      if (token !== this.token) return
      const categories = data.categories.map(c => ({
        ...c, ...data.category_info[c.category],
        pct: (100 * c.count / data.total).toFixed(1)
      }))
      const top = data.top_items.map(i => ({ ...i, pct: i.count * 100 / data.top_items[0].count }))
      this.setData({ total: data.total, categories, top, daily: dailySeries(data, days),
        loading: false, dates: data.start_date.slice(0,10) + ' — ' + data.end_date.slice(0,10)
      }, () => {
        if (data.total && this.token === token) {
          this.draw()
          this.setData({ endBar: 'day' + (days - 1) })
        }
      })
    } catch (_) {
      if (this.token === token) this.setData({ failed: true, loading: false })
    }
  },
  draw() {
    this.createSelectorQuery().select('#ring').fields({ node: true, size: true }).exec(res => {
      const el = res[0]
      if (!el || !el.node) return
      const canvas = el.node
      // DevTools can return no window information in guest mode.
      const info = wx.getWindowInfo && wx.getWindowInfo()
      const ratio = (info && info.pixelRatio) || 1
      canvas.width = canvas.height = el.width * ratio
      const ctx = canvas.getContext('2d')
      const r = canvas.width / 2
      ctx.lineWidth = r * 0.29
      let angle = -Math.PI / 2
      this.data.categories.forEach(c => {
        const next = angle + Math.PI * 2 * c.count / this.data.total
        ctx.beginPath()
        ctx.strokeStyle = c.color || '#718096'
        ctx.arc(r, r, r * 0.84, angle, next)
        ctx.stroke()
        angle = next
      })
    })
  }
})
