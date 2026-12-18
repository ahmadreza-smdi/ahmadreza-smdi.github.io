(() => {
  'use strict'
  const fa = document.documentElement.lang === 'fa'
  const t = (en, persian) => fa ? persian : en
  const el = id => document.getElementById(id)
  const fields = ['attempts', 'unit', 'minutes', 'rate', 'accepted'].map(el)
  const names = fields.map(field => field.labels[0].textContent)
  const scale = 1000000000n
  const denominator = 60n * scale * scale
  const text = value => fa ? value.replace(/[0-9]/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]).replace('.', '٫') : value
  function read(input, i) {
    let raw = input.value.trim().replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) & 15)).replace(/٫/g, '.')
    if (i === 0 || i === 4) {
      if (!/^\d{1,6}$/.test(raw) || +raw > 100000 || (!i && +raw === 0)) return null
      return BigInt(raw)
    }
    if (i === 1 && raw.includes('/')) {
      const parts = raw.split('/')
      if (parts.length !== 2 || !/^\d{1,6}$/.test(parts[1]) || !+parts[1] || BigInt(parts[1]) !== read(fields[0], 0)) return null
      raw = parts[0]
    }
    if (!/^(?:\d{1,12}(?:\.\d{1,9})?|\.\d{1,9})$/.test(raw)) return null
    const [whole, fraction = ''] = raw.split('.')
    return BigInt(whole || 0) * scale + BigInt(fraction.padEnd(9, '0'))
  }
  function money(n, d = denominator) {
    // Do not display a positive recorded cost as zero after rounding.
    if (n > 0n && n * scale < d) return t('less than 0.000000001', 'کمتر از ۰٫۰۰۰۰۰۰۰۰۱')
    const v = (n * scale * 2n + d) / (2n * d)
    const fraction = String(v % scale).padStart(9, '0').replace(/0+$/, '').padEnd(2, '0')
    return text(String(v / scale) + '.' + fraction)
  }
  function recalc() {
    const [a, u, m, r, k] = fields.map(read)
    for (const id of ['total', 'unit-cost', 'review-cost', 'machine-cost']) el(id).textContent = '—'
    el('sensitivity').textContent = ''
    const invalid = fields.map((field, i) => {
      const error = read(field, i) === null || (i === 4 && a !== null && k > a)
      field.setAttribute('aria-invalid', String(error))
      return error
    }).findIndex(Boolean)
    if (invalid >= 0) {
      el('message').textContent = names[invalid] + ' — ' + (invalid === 0
        ? t('Use a whole number from 1 to 100000.', 'از ۱ تا ۱۰۰۰۰۰ یک عدد صحیح وارد کنید.')
        : invalid === 1 ? t('Enter a price or total/attempts with the same attempt count.', 'بها را وارد کنید یا جمع هزینه را با علامت / بر همان تعداد تلاش تقسیم کنید.')
        : invalid === 4 ? t('Use a whole number from zero to the number of attempts.', 'عدد صحیح از صفر تا تعداد تلاش‌ها وارد کنید.')
        : t('Enter a nonnegative amount with up to 12 digits and 9 decimal places, without separators.', 'عدد نامنفی با حداکثر ۱۲ رقم صحیح و ۹ رقم اعشار، بدون جداکنندهٔ هزارگان وارد کنید.'))
      return
    }
    const usage = (fields[1].value.includes('/') ? 1n : a) * u * scale * 60n
    const review = m * r
    const total = usage + review
    el('total').textContent = money(total)
    el('review-cost').textContent = money(review)
    el('machine-cost').textContent = money(usage)
    if (k === 0n) {
      el('message').textContent = t('No accepted results. Cost per accepted result is undefined. The total still counts.', 'هنوز نتیجه‌ای پذیرفته نشده است. هزینهٔ هر نتیجه تعریف نمی‌شود. هزینهٔ کل همچنان به حساب می‌آید.')
      return
    }
    el('message').textContent = ''
    const divisor = denominator * k
    el('unit-cost').textContent = money(total, divisor)
    // Compare equal increases, one at a time. These are rates across repeated batches.
    const changes = [usage * 11n, usage * 11n, review * 11n, review * 11n]
    // Even across repeated batches, accepted results cannot exceed attempts.
    // Compare the full 10% or omit it. A capped change is a different test.
    const canRaiseAccepted = 11n * k <= 10n * a
    if (canRaiseAccepted) changes.push(total * 10n)
    const peak = changes.reduce((a, b) => a > b ? a : b)
    const largest = names.filter((_, i) => changes[i] === peak).join(t(' and ', ' و '))
    el('sensitivity').textContent = total === 0n
      ? t('All recorded costs are zero. A percentage change has no effect.', 'تمام هزینه‌های ثبت‌شده صفر است. تغییر درصدی اثری ندارد.')
      : t('Largest absolute change at +10% per input', 'بیشترین تغییر با افزایش ۱۰ درصدی هر ورودی') + ' — ' + largest + '. ' +
        t('More attempts or a higher price adds ', 'افزایش تعداد تلاش یا بهای آن، هزینه را به اندازهٔ ') + money(usage, divisor * 10n) +
        t(' per result. More checking time or a higher hourly rate adds ', ' بیشتر می‌کند. افزایش زمان بررسی یا نرخ ساعتی، ') + money(review, divisor * 10n) +
        (canRaiseAccepted
          ? t('. More accepted results saves ', ' اضافه می‌کند. افزایش نتایج پذیرفته‌شده، ') + money(total, divisor * 11n) +
            t(' per result.', ' از هزینهٔ هر نتیجه کم می‌کند.')
          : t('. A 10% rise in accepted results would exceed the number of attempts, so it is excluded.',
              ' اضافه می‌کند. با افزایش ۱۰ درصدی، تعداد نتایج پذیرفته‌شده از تعداد تلاش‌ها بیشتر می‌شود. این گزینه از مقایسه کنار گذاشته شد.')) +
        t(' Each change is separate.', ' هر بار فقط یک ورودی تغییر می‌کند.')
  }
  fields.forEach(field => field.addEventListener('input', recalc))
  el('example').addEventListener('click', () => {
    fields.forEach(field => { field.value = field.defaultValue })
    recalc()
    fields[0].focus()
  })
  recalc()
})()
