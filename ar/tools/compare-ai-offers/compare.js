// Both options use the same currency and the same acceptance rule.
// Keep 9 decimal places on input, then compare rational costs before rounding.
(() => {
  'use strict'
  const byId = id => document.getElementById(id)
  const ids = ['attempts', 'price', 'minutes', 'rate', 'accepted']
  const rows = ['current', 'offer'].map(prefix => ids.map(id => byId(prefix + '-' + id)))
  const scale = 1000000000n
  const base = 60n * scale * scale
  const digits = s => String(s).replace(/[0-9]/g, c => '٠١٢٣٤٥٦٧٨٩'[c]).replace('.', '٫')
  const raw = el => el.value.trim().replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) & 15)).replace(/٫/g, '.')
  function amount(value) {
    if (!/^(?:\d{1,12}(?:\.\d{1,9})?|\.\d{1,9})$/.test(value)) return null
    const [whole, fraction = ''] = value.split('.')
    return BigInt(whole || '0') * scale + BigInt(fraction.padEnd(9, '0'))
  }
  function count(s, minimum) {
    return /^\d{1,6}$/.test(s) && +s >= minimum && +s <= 100000 ? BigInt(s) : null
  }
  function display(top, bottom = base) {
    if (top > 0n && top * scale < bottom) return 'أقل من ٠٫٠٠٠٠٠٠٠٠١'
    const rounded = (top * scale * 2n + bottom) / (bottom * 2n)
    const frac = String(rounded % scale).padStart(9, '0').replace(/0+$/, '').padEnd(2, '0')
    return digits(String(rounded / scale) + '.' + frac)
  }
  function read(fields, prefix) {
    const values = fields.map(raw)
    const n = count(values[0], 1)
    const parts = values[1].split('/')
    const unit = parts.length === 1 || (parts.length === 2 && n !== null && count(parts[1], 1) === n)
      ? amount(parts[0]) : null
    const minutes = amount(values[2])
    const rate = amount(values[3])
    const got = count(values[4], 0)
    const bad = [n === null, unit === null, minutes === null, rate === null, got === null || (n !== null && got > n)]
    fields.forEach((field, i) => field.setAttribute('aria-invalid', String(bad[i])))
    const first = bad.indexOf(true)
    const box = byId(prefix + '-error')
    box.textContent = ''
    for (const part of ['cost', 'machine', 'review', 'sum']) byId(prefix + '-' + part).textContent = '—'
    if (first >= 0) {
      const why = first === 0 ? 'أدخل عدداً صحيحاً من ١ إلى ١٠٠٠٠٠.'
        : first === 4 ? 'أدخل عدداً صحيحاً من صفر إلى عدد المحاولات.'
        : first === 1 ? 'أدخل سعراً غير سالب أو اقسم إجمالي تكلفة المحاولات على عددها نفسه باستخدام /.'
        : 'أدخل قيمة غير سالبة، بحد أقصى ١٢ رقماً قبل الفاصلة و٩ بعدها، دون فواصل للآلاف.'
      box.textContent = fields[first].labels[0].textContent + ' — ' + why
      return null
    }
    const machine = (parts.length === 1 ? n : 1n) * unit * 60n * scale
    const review = minutes * rate
    const total = machine + review
    byId(prefix + '-sum').textContent = display(total)
    byId(prefix + '-machine').textContent = display(machine)
    byId(prefix + '-review').textContent = display(review)
    byId(prefix + '-cost').textContent = got ? display(total, base * got) : 'غير معرّفة'
    return {n, got, total}
  }
  function update() {
    const current = read(rows[0], 'current')
    const offer = read(rows[1], 'offer')
    const result = byId('verdict')
    const detail = byId('threshold')
    detail.textContent = ''
    if (!current || !offer) {
      result.textContent = 'صحّح القيم المبيّنة أسفل الحقول لإكمال المقارنة.'
      return
    }
    if (!current.got || !offer.got) {
      result.textContent = 'لا يمكن حساب تكلفة النتيجة من دون نتيجة مقبولة. تبقى التكلفة الإجمالية محسوبة.'
      if (!current.got) return
    } else {
      const diff = offer.total * current.got - current.total * offer.got
      const gap = display(diff < 0n ? -diff : diff, base * current.got * offer.got)
      result.textContent = !diff ? 'تتساوى تكلفة النتيجة المقبولة في العرضين.'
        : (diff > 0n ? 'العرض الجديد أغلى' : 'العرض الجديد أوفر') + ' بفارق ' + gap + ' لكل نتيجة مقبولة.'
    }
    if (!current.total && offer.total) {
      detail.textContent = 'التكلفة الحالية صفر. لن يعادلها العرض الجديد ما دامت له تكلفة.'
      return
    }
    const target = current.total ? (offer.total * current.got + current.total - 1n) / current.total : 1n
    const needed = target || 1n
    detail.textContent = needed > offer.n
      ? 'يتطلب التعادل أو التحسّن قبول ' + digits(needed) + ' نتيجة، وهو أكثر من عدد المحاولات المتاحة.'
      : needed === 1n ? 'مع ثبات التكاليف تكفي نتيجة مقبولة واحدة حتى لا تزيد تكلفة النتيجة عن التكلفة الحالية.'
      : 'مع ثبات التكاليف، يجب قبول ' + digits(needed) + ' من أصل ' + digits(offer.n) + ' على الأقل في العرض الجديد حتى لا تزيد تكلفة النتيجة.'
  }
  for (const field of rows.flat()) field.addEventListener('input', update)
  byId('reset').addEventListener('click', () => {
    for (const field of rows.flat()) field.value = field.defaultValue
    update()
    rows[0][0].focus()
  })
  update()
})()
