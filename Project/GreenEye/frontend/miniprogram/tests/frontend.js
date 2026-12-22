const assert = require('node:assert/strict')
const store = {}
const noop = () => {}
let score = 88
let requests = 0
const category = '厨余垃圾'
global.wx = {
  getStorageSync: k => store[k], setStorageSync: (k,v) => { store[k] = v },
  setNavigationBarColor: noop, setBackgroundColor: noop, setTabBarStyle: noop, setTabBarItem: noop,
  createCameraContext: () => ({ takePhoto: o => o.success({tempImagePath:'camera.jpg'}) }),
  getFileSystemManager: () => ({
    getFileInfo: o => o.success({size: 300}),
    readFile: o => o.success({data:'aQ=='})
  }),
  request(o) {
    const ok = data => o.success({statusCode: 200, data})
    if (o.url.includes('/predict?')) {
      requests++
      assert.equal(o.data.image,'aQ==')
      return ok({success:true, label:'八宝粥', confidence:score, category,
        top_predictions:[{label:'八宝粥',score},{label:'粥',score:10},{label:'饭',score:2}],
        guide:{tips:['沥干']}})
    }
    if (o.url.includes('/health?')) return ok({status:'ok',classifier_loaded:true})
    ok({total:1, categories:[{category,count:1}],category_info:{}, daily:[{day:'2026-01-01',count:1}],
      top_items:[{label:'八宝粥',count:1}],start_date:'2025-12-26',end_date:'2026-01-01'})
  }
}
const app = {}
global.getApp = () => app
let page
global.Page = p => {
  page = p
  p.setData = function(values, cb) { Object.assign(this.data,values); if (cb) cb() }
}
if (process.env.COMPILE) global.window = {}
const render = process.env.COMPILE ? new Function('global', require('miniprogram-compiler')
  .wxmlToJs(require('node:path').resolve(__dirname,'..')))({}) : null
function check(name, expected) {
  if (!render) return
  const view = render('pages/' + name + '/' + name + '.wxml')(page.data)
  assert(JSON.stringify(view).includes(expected),name)
  function verify(node) {
    if (!node.attr) return
    for (const k of Object.keys(node.attr)) {
      if (k.startsWith('bind')) assert.equal(typeof page[node.attr[k]],'function',node.attr[k])
    }
    node.children.forEach(verify)
  }
  verify(view)
}
async function test() {
  assert.equal(require('../utils/catalog').en.length,265)
  require('../pages/index/index')
  page.onShow()
  assert.equal(requests,0)
  await page.run('photo')
  assert.equal(page.data.result.choices.length,1)
  check('index','Drain excess')
  score = 49.9
  await page.run('photo')
  assert.equal(page.data.result.choices.length,3)
  assert.equal(page.data.history.length,1)
  score = 50
  for (let n=0;n<51;n++) await page.run('photo')
  assert.equal(page.data.history.length,50)
  page.start()
  page.initialized()
  const first = page.run()
  await page.run()
  await first
  assert.equal(requests,54)
  check('index','50.0%')
  page.toggle({detail:{value:true}})
  assert(page.timer)
  page.onHide()
  assert(!page.data.camera && !page.data.auto)
  await page.run('photo')
  assert.equal(requests,54)
  wx.chooseMedia = o => o.success({tempFiles:[{tempFilePath:'album.jpg'}]})
  await page.choose({currentTarget:{dataset:{source:'album'}}})
  page.onShow()
  await new Promise(resolve => setImmediate(resolve))
  assert.equal(requests,55)
  assert.equal(page.data.path,'album.jpg')
  page.onHide()
  require('../pages/mine/mine')
  page.onShow()
  assert.equal(page.data.history.length,50)
  check('mine','Eight-treasure')
  page.language()
  page.language()
  page.theme()
  app.guideCategory = 'Recyclables'
  require('../pages/guide/guide')
  page.onShow()
  assert(page.data.dark && page.data.en)
  assert.equal(page.data.selected,'Recyclables')
  page.filter('PORRIDGE','Food waste')
  assert.equal(page.data.list.length,1)
  page.expand({currentTarget:{dataset:{index:0}}})
  check('guide','Drain excess')
  require('../pages/stats/stats')
  page.draw = noop
  page.sync()
  for (const days of page.data.ranges) {
    page.setData({days})
    await page.load()
    assert.equal(page.data.daily.length,days)
    assert.equal(page.data.daily[days-1].count,1)
    check('stats','Category mix')
  }
  console.log('Frontend tests OK')
}
test().catch(e => { console.error(e); process.exitCode=1; clearInterval(page.poll) })
