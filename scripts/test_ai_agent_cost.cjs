// Exercise the actual calculator event handler without network or browser dependencies.
const assert = require('node:assert/strict')
const {readFileSync} = require('node:fs')
const {join} = require('node:path')
const {runInNewContext} = require('node:vm')

const file = join(__dirname, '../tools/ai-agent-cost-calculator/cost.js')
const source = readFileSync(file, 'utf8')
const fields = ['attempts', 'unit', 'minutes', 'rate', 'accepted']
const outputs = ['total', 'unit-cost', 'machine-cost', 'review-cost', 'message', 'sensitivity']

function calculator(lang) {
  const elements = {}
  for (const id of [...fields, ...outputs, 'example']) {
    elements[id] = {
      labels: [{textContent: id}], value: '',
      setAttribute(name, value) { this[name] = value },
      addEventListener(name, callback) { this[name] = callback }
    }
  }
  const document = {documentElement: {lang}, getElementById: id => elements[id]}
  runInNewContext(source, {document}, {filename: file})
  return (...values) => {
    fields.forEach((id, index) => { elements[id].value = String(values[index]) })
    elements.accepted.input()
    return {
      invalid: fields.filter(id => elements[id]['aria-invalid'] === 'true'),
      ...Object.fromEntries(outputs.map(id => [id, elements[id].textContent]))
    }
  }
}

for (const lang of ['en', 'fa']) {
  const fa = lang === 'fa'
  const calculate = calculator(lang)
  const excluded = fa ? 'کنار گذاشته شد' : 'is excluded'
  const saving = fa ? 'از هزینهٔ هر نتیجه کم می‌کند' : 'More accepted results saves'
  const zero = fa ? '۰٫۰۰' : '0.00'
  const tiny = fa ? 'کمتر از ۰٫۰۰۰۰۰۰۰۰۱' : 'less than 0.000000001'

  // Baseline and the last feasible value for several different batch sizes.
  const normal = calculate(100, '.20', 60, 30, 80)
  assert.equal(normal['unit-cost'], fa ? '۰٫۶۲۵' : '0.625')
  for (const [attempts, accepted] of [[11, 10], [100, 90], [100000, 90909]]) {
    const ok = calculate(attempts, '20/' + attempts, 60, 30, accepted)
    assert.deepEqual(ok.invalid, [])
    assert.ok(ok.sensitivity.includes('accepted') && ok.sensitivity.includes(saving))
    assert.ok(!ok.sensitivity.includes(excluded))
    for (const count of [accepted + 1, attempts]) {
      const high = calculate(attempts, '20/' + attempts, 60, 30, count)
      assert.deepEqual(high.invalid, [])
      assert.ok(high.sensitivity.includes(excluded))
      assert.ok(!high.sensitivity.includes(saving))
      const winners = high.sensitivity.split(' — ')[1].split('. ')[0]
      assert.equal(winners, fa ? 'minutes و rate' : 'minutes and rate')
    }
  }
  const limit = fa ? calculate('۱۰۰', '۰٫۲۰', '۶۰', '۳۰', '۹۱') :
    calculate('١٠٠', '٠٫٢٠', '٦٠', '٣٠', '٩١')
  assert.ok(limit.sensitivity.includes(excluded))

  // A known positive amount smaller than one display increment is distinct from zero.
  const micro = calculate(100000, '0.000000001/100000', 0, 0, 100000)
  assert.equal(micro['unit-cost'], tiny)
  assert.equal(micro.total, fa ? '۰٫۰۰۰۰۰۰۰۰۱' : '0.000000001')
  assert.equal(calculate(1, 0, '.000000001', '.000000001', 1)['review-cost'], tiny)
  assert.equal(calculate(1, 0, 0, 0, 1)['unit-cost'], zero)
  const none = calculate(100, '.20', 60, 30, 0)
  assert.equal(none.total, fa ? '۵۰٫۰۰' : '50.00')
  assert.equal(none['unit-cost'], '—')
  assert.equal(none.sensitivity, '')
  const excess = calculate(100, '.20', 60, 30, 101)
  assert.deepEqual(excess.invalid, ['accepted'])
  assert.equal(excess.total, '—')
  assert.equal(excess.sensitivity, '')
}
console.log('AI cost calculator passed English and Persian feasibility, precision and invalid input checks.')
