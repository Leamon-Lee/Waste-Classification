const { ui, get } = require('../../utils/ui')
Page({
  ...ui,
  data: { tab: 3, history: [] },
  localize() {
    const localize = require('../../utils/localize')
    this.setData({ history: get('history', []).map(row => localize(row, this.data.en)) })
  },
  onShow() { this.sync() }
})
