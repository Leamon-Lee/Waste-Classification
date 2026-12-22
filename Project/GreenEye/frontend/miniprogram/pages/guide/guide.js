const { ui } = require('../../utils/ui')
const catalog = require('../../utils/catalog')

Page({
  ...ui,
  data: { tab: 1, categories: [], selected: '', query: '', open: -1, list: [] },
  onShow() {
    this.sync()
    const app = getApp()
    if (app.guideCategory) {
      this.filter('', app.guideCategory)
      app.guideCategory = ''
    }
  },
  localize() {
    this.guides = catalog[this.data.en ? 'en' : 'zh']
    this.setData({ categories: Array.from(new Set(this.guides.map(g => g.category))) })
    this.filter(this.data.query, '')
  },
  input(e) { this.filter(e.detail.value, this.data.selected) },
  select(e) { this.filter(this.data.query, e.currentTarget.dataset.category || '') },
  filter(query, selected) {
    const list = this.guides.filter(g => (!selected || g.category === selected) &&
      g.display_name.toLowerCase().includes(query.trim().toLowerCase()))
    this.setData({ query, selected, list, open: -1 })
  },
  expand(e) {
    const i = e.currentTarget.dataset.index
    this.setData({ open: i === this.data.open ? -1 : i })
  }
})
