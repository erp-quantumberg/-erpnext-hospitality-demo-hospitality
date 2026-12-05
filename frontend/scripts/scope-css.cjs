const fs = require('fs')
const path = require('path')
const postcss = require('postcss')
const { transform } = require('lightningcss')

const outputDir = path.resolve(__dirname, '../../demo_hospitality/public/frontend/assets')

function scopeSelector(selector, scope) {
  const trimmed = selector.trim()
  if (!trimmed) return trimmed
  if (trimmed.includes(scope)) return trimmed
  if (trimmed === ':root' || trimmed === ':host') return scope
  if (trimmed === '*') return scope + ', ' + scope + ' *'
  if (trimmed === '::backdrop') return scope + '::backdrop, ' + scope + ' *::backdrop'
  if (trimmed === '::before' || trimmed === ':before') return scope + '::before, ' + scope + ' *::before'
  if (trimmed === '::after' || trimmed === ':after') return scope + '::after, ' + scope + ' *::after'
  if (trimmed === 'html' || trimmed === 'body') return scope
  if (trimmed.startsWith('::') || trimmed.startsWith(':')) return scope + trimmed
  return scope + ' ' + trimmed
}

for (const [fileName, scope] of [['landing.css', '#demo-landing'], ['demo-login.css', '#demo-login']]) {
  const filePath = path.join(outputDir, fileName)
  if (!fs.existsSync(filePath)) continue
  const root = postcss.parse(fs.readFileSync(filePath, 'utf8'))
  root.walkRules(rule => {
    if (rule.parent && rule.parent.type === 'atrule' && /keyframes$/i.test(rule.parent.name)) return
    const selectors = []
    for (const selector of rule.selectors) {
      const scoped = scopeSelector(selector, scope)
      for (const part of scoped.split(/,(?![^(]*\))/)) selectors.push(part.trim())
    }
    rule.selectors = [...new Set(selectors)]
  })
  const result = transform({ filename: filePath, code: Buffer.from(root.toString()), minify: true })
  fs.writeFileSync(filePath, result.code)
}
