const labels = {
  outcome: ['识别结果','Scan result'], again: ['再识别','New scan'],
  question: ['这是什么垃圾？','Where does it go?'],
  bins: [['可回收垃圾','厨余垃圾','有害垃圾','其他垃圾'],['Recyclables','Food waste','Hazardous waste','Other waste']],
  shortBins: [['可回收物','厨余垃圾','有害垃圾','其他垃圾'],['Recycle','Food','Hazardous','Other']],
  guide: ['分类指南','Sorting guide'], recent: ['最近识别','Recent scans'],
  tabs: [['识别','指南','统计','我的'], ['Scan','Guide','Stats','Me']],
  lang: ['EN','ZH'], light: ['浅色','Light'], dark: ['深色','Dark'],
  today: ['今天','Today'], year: ['近365天','365 days'], days: ['天','d'],
  start: ['开启相机','Start camera'], hint: ['将单件物品放在画面中央','Center one item in the frame'],
  album: ['选照片','Album'], shoot: ['拍照识别','Scan'], system: ['拍一张','Photo'],
  auto: ['每 3 秒自动识别','Auto scan every 3s'], busy: ['识别中…','Scanning…'],
  access: ['请在设置中允许使用相机，或从相册选择图片','Allow camera access in Settings or select a photo'],
  settings: ['打开设置','Settings'], ready: ['模型就绪','Ready'], offline: ['连接失败','Offline'],
  pending: ['模型未就绪','Model unavailable'], checking: ['连接中','Connecting'],
  failed: ['识别失败，请检查图片或模型状态','Check the image or model and try again'],
  large: ['图片过大，请换一张较小的图片','Image too large. Choose a smaller image'],
  readError: ['无法读取图片，请重新选择','Cannot read image. Choose another'],
  retry: ['重试','Retry'], uncertain: ['暂时无法确定','Uncertain'], other: ['其他可能','Other matches'],
  possible: ['可能是','Possible matches'], tips: ['投放建议','Disposal tips'],
  history: ['本机识别历史','Device history'], empty: ['暂无记录','No records yet'], noScans: ['还没有记录，试试拍照识别吧','Your scans will appear here'],
  rule: ['仅保留置信度达到 50% 的最近 50 条结果','Last 50 results with at least 50% confidence'],
  noMatches: ['未找到相关物品，试试其他名称','No matches. Try another name.'],
  search: ['搜索物品名称','Search items'], all: ['全部','All'], refresh: ['刷新','Refresh'],
  total: ['识别次数','Scans'], items: ['上榜物品','Ranked items'], types: ['垃圾类别','Categories'],
  chart: ['分类占比','Category mix'], trend: ['每日识别','Daily scans'], top: ['热门物品','Top items'],
  scope: ['所有设备的统计数据','All devices'], loading: ['加载中…','Loading…'],
  saveFail: ['本机存储失败','Could not save locally'], more: ['查看全部','View all'],
  preview: ['返回相机','Back to camera'], close: ['关闭相机','Stop camera']
}
function get(key, fallback) {
  try { return wx.getStorageSync('greeneye-' + key) || fallback } catch (_) { return fallback }
}
function save(key, value) {
  try { wx.setStorageSync('greeneye-' + key, value) }
  catch (_) { wx.showToast({ title: labels.saveFail[1], icon: 'none' }) }
}
function sync() {
  const en = get('lang', wx.getAppBaseInfo && /^zh/.test(wx.getAppBaseInfo().language) ? 'zh' : 'en') === 'en'
  if (!get('lang')) save('lang', en ? 'en' : 'zh')
  const dark = get('theme','light') === 'dark'
  const t = {}
  Object.keys(labels).forEach(k => { t[k] = labels[k][en ? 1 : 0] })

  this.setData({ t, dark, en })
  if (this.localize) this.localize()
  const backgroundColor = dark ? '#0d1716' : '#f1f6f4'
  wx.setNavigationBarColor({ frontColor: dark ? '#ffffff' : '#000000', backgroundColor })
  wx.setBackgroundColor({ backgroundColor })
  wx.setTabBarStyle({ backgroundColor: dark ? '#152320' : '#ffffff',
    color: dark ? '#bdcbc6' : '#53655f', selectedColor: dark ? '#62e1b3' : '#047857' })
  t.tabs.forEach((text, index) => wx.setTabBarItem({ index, text }))
}
const ui = {
  sync,
  language() { save('lang', this.data.en ? 'zh' : 'en'); this.sync() },
  theme() { save('theme', this.data.dark ? 'light' : 'dark'); this.sync() }
}
module.exports = { ui, get, save }
