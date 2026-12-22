const catalog = require('./catalog')

// Older device history saved display names without model labels.
function lookup(item, en) {
  const target = en ? catalog.en : catalog.zh
  let index = target.findIndex(row => row.label === item.label)
  if (index < 0) {
    index = catalog.zh.findIndex((row,i) => {
      const name = item.name || item.label
      return (row.display_name === name || catalog.en[i].display_name === name) &&
        (!item.icon || row.icon === item.icon)
    })
  }
  return target[index]
}

module.exports = function localize(item, en) {
  if (!item) return null
  const guide = lookup(item, en)
  if (!guide) return item
  const choices = (item.choices || []).map(c => {
    const match = lookup(c, en)
    return match ? {...c,name:match.display_name} : c
  })
  return {...item, icon:guide.icon, name:guide.display_name, category:guide.category, choices, tips:guide.tips}
}
