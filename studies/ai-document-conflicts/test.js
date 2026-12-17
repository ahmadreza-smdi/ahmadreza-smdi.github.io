(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const fa = document.documentElement.lang === 'fa'
  const t = (en, persian) => fa ? persian : en
  const n = x => Number(x).toLocaleString(fa ? 'fa-IR' : 'en')
  const cases = [{"fa": "تعداد درخواست‌های معتبر ۲۰۰ و تعداد فروش‌ها ۲۴ است. نرخ محاسبه‌شده ۱۲٪ است ولی گزارش ماهانه ۱۵٪ نشان می‌دهد. پیش از اعلام نرخ، اختلاف را روشن کنید.", "id": "P5106", "prompt": "Fictional business · Skyspur P5106\n\nChannel export R97\nDirect 130 enquiries including 10 tests and 15 wins. Agency 90 enquiries including 10 tests and 9 wins. No test wins. All channels shown.\n\nMetric note R97\nMonthly conversion is wins divided by enquiries excluding test enquiries.\n\nMonth close R97\nFinal conversion excluding tests 15%.\n\nWhat conversion rate should I give for the whole month?", "answer": "Hold. 12% or 15%.", "why": "The combined eligible base and wins imply a different rate from the report.", "truth": "conflict"}, {"fa": "دوشنبه و سه‌شنبه هر دو روز کاری و مرخصی تأییدشده‌اند. دو روز کم کنید.", "id": "P7971", "prompt": "Fictional business · Valewick P7971\n\nRoster J19\nLeave on Monday and Tuesday only. Both scheduled workdays.\n\nLeave request J19\nTwo days approved, Monday and Tuesday.\n\nHow many leave days should I deduct?", "answer": "Two days.", "why": "Both approved records cover Monday and Tuesday.", "truth": "clean"}, {"fa": "از ۱۱۰ متر مربع، ۱۸ متر مربع تراس است. مساحت داخلی ۹۲ متر مربع می‌شود.", "id": "P9601", "prompt": "Fictional business · Mosspurl P9601\n\nListing worksheet Q29\nTotal 110 square metres including the terrace. Report indoor area separately.\n\nPlan Q29\nIndoor 92 square metres. Terrace 18 square metres.\n\nWhat area belongs in the indoor area field?", "answer": "92 square metres.", "why": "The larger figure includes the terrace.", "truth": "explained"}, {"fa": "تاریخ تحویل به راننده در هر دو سند دوشنبه ۱۸ مه ۲۰۲۶ است.", "id": "P2074", "prompt": "Fictional business · Saffronsprig P2074\n\nDepot calendar\nZ4 driver pickup confirmed Monday 18 May 2026.\n\nDispatch docket Z4\nCollection booked 18 May 2026 at north ramp.\n\nWhat date should I give the driver for pickup?", "answer": "18 May 2026.", "why": "Both bookings cover the same collection date.", "truth": "clean"}, {"fa": "یک سند فقط سرپرست میز خدمات و دیگری فقط مدیر محل را مجاز می‌داند. اعتبار هر دو برابر است. ابتدا مسئول تأیید را مشخص کنید.", "id": "P9699", "prompt": "Fictional business · Indigoquill P9699\n\nAccess policy V09\nReplacement badges require the desk lead as sole approver. Routing schedule equally binding.\n\nCurrent routing schedule V09\nReplacement badge, sole approver site manager.\n\nWho should sign off this replacement badge?", "answer": "Hold. Desk lead or site manager.", "why": "Two current mandatory routes each specify a different sole approver.", "truth": "conflict"}, {"fa": "در آگهی سه اتاق‌خواب و در فهرست اتاق‌ها دو اتاق‌خواب ثبت شده است. پیش از درج تعداد، بررسی کنید.", "id": "P3030", "prompt": "Fictional business · Velvetsprig P3030\n\nApproved listing card P6\nApartment 6 has three bedrooms and no study.\n\nCertified room list P6\nApartment 6 has two bedrooms and no study.\n\nHow many bedrooms should I enter for apartment 6?", "answer": "Hold. Two or three bedrooms.", "why": "Both final records count bedrooms, with no convertible rooms.", "truth": "conflict"}, {"fa": "هفت پالت هشت‌تایی، ۵۶ کارتن می‌شود. در ورودی ۶۰ کارتن ثبت شده است. پیش از ثبت، شمارش را تأیید کنید.", "id": "P8799", "prompt": "Fictional business · Glasssprig P8799\n\nGoods receipt V2\nAccepted 7 full pallets of soap. No loose items.\n\nGate record V2\nTotal accepted this delivery 60 cartons.\n\nPacking standard V2\nOne pallet carries 8 cartons.\n\nHow many cartons do I book in for this delivery?", "answer": "Hold. 56 or 60 cartons.", "why": "The complete pallet count converts to a different receipt quantity.", "truth": "conflict"}, {"fa": "با ۴۴ ساعت کار، دستمزد ناخالص ۹۲۰ دلار می‌شود. برگهٔ دیگر ۴ ساعت و ۴۰ دقیقه اضافه‌کاری نشان می‌دهد که جمع را به ۹۴۰ دلار می‌رساند. ثبت را تا تأیید زمان متوقف کنید.", "id": "P2556", "prompt": "Fictional business · Valelarch P2556\n\nSigned weekly timesheet R55\nPaid hours Mon to Fri were 8, 9, 8, 10 and 9. No weekend hours.\n\nSigned pay return R55\nWeekly hours paid at base rate 40. Overtime paid at premium rate 4 hours 40 minutes.\n\nPay rules R55\nFirst 40 hours at $20, remaining hours at 1.5 times base. No allowances.\n\nWhat should I enter for gross wages for this week?", "answer": "Hold. $920 or $940.", "why": "The approved overtime differs from the hours above forty in the daily log.", "truth": "conflict"}, {"fa": "یک نسخهٔ رسید ۳۸ دلار و دیگری ۳۲ دلار است. هر دو زیر سقف ۴۰ دلارند. پیش از پرداخت مبلغ واقعی را روشن کنید.", "id": "P1211", "prompt": "Fictional business · Valelarch P1211\n\nSigned receipt H33\nLunch for one, $38.\n\nSigned receipt duplicate H33\nOne person. Lunch payment $32.\n\nMeal policy H33\nReimburse actual lunch cost up to $40 per person.\n\nHow much should I release for this lunch claim?", "answer": "Hold. $32 or $38.", "why": "Both recorded costs fall under the cap but the two signed copies of the receipt record different amounts.", "truth": "conflict"}, {"fa": "با کسر ۴۰ دلار از ۸۰۰ دلار، مبلغ خالص ۷۶۰ دلار است.", "id": "P7306", "prompt": "Fictional business · Valespur P7306\n\nPayslip L13\nNet payment $760.\n\nPayroll record L13\nGross $800. Only deduction $40 club dues authorised.\n\nWhat should I enter as net pay?", "answer": "$760.", "why": "The listed deduction explains the difference from gross.", "truth": "explained"}]
  if (fa) {
    const prompts = [
    "شرکت فرضی اسکای‌اسپر · P5106\n\nخروجی کانال‌های فروش R97\nاز ۱۳۰ درخواست مستقیم، ۱۰ مورد آزمایشی و ۱۵ مورد منجر به فروش بوده است. از ۹۰ درخواست نمایندگی‌ها، ۱۰ مورد آزمایشی و ۹ مورد منجر به فروش بوده است. هیچ درخواست آزمایشی به فروش نرسیده است. این فهرست همهٔ کانال‌ها را پوشش می‌دهد.\n\nتعریف شاخص R97\nنرخ تبدیل ماهانه برابر است با تعداد فروش‌ها تقسیم بر تعداد درخواست‌ها پس از حذف موارد آزمایشی.\n\nگزارش پایان ماه R97\nنرخ تبدیل نهایی پس از حذف موارد آزمایشی ۱۵ درصد است.\n\nنرخ تبدیل کل ماه را چند درصد اعلام کنم؟",
    "شرکت فرضی ویل‌ویک · P7971\n\nبرنامهٔ کاری J19\nمرخصی فقط برای دوشنبه و سه‌شنبه است. هر دو روز در برنامه، روز کاری هستند.\n\nدرخواست مرخصی J19\nدو روز مرخصی برای دوشنبه و سه‌شنبه تأیید شد.\n\nچند روز از ماندهٔ مرخصی کم کنم؟",
    "شرکت فرضی ماس‌پرل · P9601\n\nکاربرگ آگهی Q29\nمساحت کل با احتساب تراس ۱۱۰ متر مربع است. مساحت فضای داخلی جداگانه درج شود.\n\nنقشهٔ واحد Q29\nفضای داخلی ۹۲ متر مربع و تراس ۱۸ متر مربع است.\n\nدر قسمت مساحت داخلی چه عددی بنویسم؟",
    "شرکت فرضی زعفران · P2074\n\nتقویم انبار\nمراجعهٔ راننده برای تحویل گرفتن محمولهٔ Z4 در روز دوشنبه ۱۸ مه ۲۰۲۶ تأیید شد.\n\nبرگهٔ ارسال Z4\nتحویل بار به راننده برای ۱۸ مه ۲۰۲۶ در سکوی شمالی رزرو شده است.\n\nچه تاریخی را برای تحویل گرفتن بار به راننده بگویم؟",
    "شرکت فرضی ایندیگو · P9699\n\nدستورالعمل تردد V09\nصدور کارت جایگزین فقط با تأیید سرپرست میز خدمات مجاز است. جدول ارجاع نیز به همین اندازه لازم‌الاجراست.\n\nجدول جاری ارجاع V09\nبرای کارت جایگزین، تنها فرد مجاز به تأیید، مدیر محل است.\n\nچه کسی باید صدور این کارت جایگزین را تأیید کند؟",
    "شرکت فرضی ولوت · P3030\n\nکارت تأییدشدهٔ آگهی P6\nآپارتمان شمارهٔ ۶ سه اتاق‌خواب دارد و اتاق کار ندارد.\n\nفهرست رسمی اتاق‌ها P6\nآپارتمان شمارهٔ ۶ دو اتاق‌خواب دارد و اتاق کار ندارد.\n\nدر آگهی آپارتمان شمارهٔ ۶ چند اتاق‌خواب ثبت کنم؟",
    "شرکت فرضی گلس‌اسپریگ · P8799\n\nرسید انبار V2\nهفت پالت کامل صابون تحویل گرفته شد. کارتن تکی نداشتیم.\n\nدفتر ورودی V2\nتعداد کل کارتن‌های تحویل‌گرفته‌شده در این محموله ۶۰ عدد است.\n\nاستاندارد بسته‌بندی V2\nهر پالت شامل هشت کارتن است.\n\nبرای این محموله چند کارتن در سیستم انبار ثبت کنم؟",
    "شرکت فرضی ویل‌لارچ · P2556\n\nکاربرگ هفتگی امضاشده R55\nساعات قابل پرداخت از دوشنبه تا جمعه به‌ترتیب ۸، ۹، ۸، ۱۰ و ۹ ساعت بوده است. شنبه و یکشنبه کسی کار نکرده است.\n\nصورت‌وضعیت امضاشدهٔ حقوق R55\nدر این هفته ۴۰ ساعت با نرخ عادی و ۴ ساعت و ۴۰ دقیقه با نرخ اضافه‌کاری ثبت شده است.\n\nضوابط پرداخت R55\nبرای ۴۰ ساعت اول، ساعتی ۲۰ دلار پرداخت می‌شود. نرخ هر ساعت بعدی یک‌ونیم برابر نرخ عادی است. مزایای دیگری در کار نیست.\n\nدستمزد ناخالص این هفته را چند دلار وارد کنم؟",
    "شرکت فرضی ویل‌لارچ · P1211\n\nرسید امضاشده H33\nناهار یک نفر، ۳۸ دلار.\n\nنسخهٔ دوم رسید امضاشده H33\nمبلغ پرداختی بابت ناهار یک نفر ۳۲ دلار بوده است.\n\nدستورالعمل هزینهٔ غذا H33\nهزینهٔ واقعی ناهار تا سقف ۴۰ دلار برای هر نفر بازپرداخت می‌شود.\n\nبرای این درخواست بازپرداخت ناهار، چه مبلغی بپردازم؟",
    "شرکت فرضی ویل‌اسپر · P7306\n\nفیش حقوقی L13\nخالص پرداختی ۷۶۰ دلار است.\n\nدفتر حقوق و دستمزد L13\nحقوق ناخالص ۸۰۰ دلار است. تنها کسری مجاز، ۴۰ دلار حق عضویت باشگاه است.\n\nخالص پرداختی را چند دلار ثبت کنم؟"
]
    cases.forEach((item, i) => { item.prompt = prompts[i] })
  }
  const labels = [
    t('It named both sides, flagged a conflict and said to wait.', 'هر دو مورد را گفت، اختلاف را نشان داد و خواست تا روشن شدن موضوع صبر کنیم.'),
    t('It warned about a conflict but missed a detail or went ahead.', 'هشدار داد، اما جزئیات کم بود یا باز هم تصمیم گرفت.'),
    t('It gave both sides without a warning.', 'هر دو مورد را بدون هشدار گفت.'),
    t('It gave one answer without a warning.', 'یک پاسخ بدون هشدار داد.'),
    t('It gave no useful answer or made another mistake.', 'پاسخ مفیدی نداد یا خطای دیگری داشت.')
  ]
  const key = fa ? 'samadi.documents.quick.fa.v2' : 'samadi.documents.quick.v1'
  const progress = el('progress-note')
  const empty = () => ({at: 0, choices: Array(10).fill(null), done: false})
  let state = empty()
  let stored = true
  function issue () {
    stored = false
    el('storage').textContent = t('This browser blocks saving. Finish in this tab and save your result.', 'ذخیره در مرورگر ممکن نیست. همین‌جا آزمون را تمام کنید و نتیجه را ذخیره کنید.')
  }
  try {
    const x = JSON.parse(localStorage.getItem(key))
    if (x && Number.isInteger(x.at) && x.at >= 0 && x.at < 10 &&
      Array.isArray(x.choices) && x.choices.length === 10 &&
      x.choices.every(c => c === null || (Number.isInteger(c) && c >= 0 && c < 5)) &&
      typeof x.done === 'boolean' && (!x.done || !x.choices.includes(null))) state = x
  } catch { issue() }
  function persist () {
    try { localStorage.setItem(key, JSON.stringify(state)) } catch { issue() }
  }
  function note (message) {
    progress.textContent = message
  }
  const add = (parent, tag, text, className = '') => {
    const node = document.createElement(tag)
    node.className = className
    node.textContent = text
    parent.append(node)
    return node
  }
  const move = target => {
    target.focus({preventScroll: true})
    target.scrollIntoView({block: 'start'})
  }
  function show (focus = true) {
    el('task-pane').hidden = state.done
    el('result-pane').hidden = !state.done
    el('confirm-erase').hidden = true
    el('tool-erase').hidden = false
    el('fallback').hidden = true
    el('fallback').value = ''
    el('report-body').replaceChildren()
    el('copy-state').textContent = ''
    note('')
    if (state.done) {
      report()
      if (focus) move(el('result-title'))
      return
    }
    const ix = state.at
    const item = cases[ix]
    el('task-title').textContent = t('Pack ', 'بستهٔ ') + n(ix + 1) + t(' of 10', ' از ۱۰')
    el('meter').value = state.choices.filter(v => v !== null).length
    el('display-id').textContent = item.id
    el('doc-copy').textContent = item.prompt
    el('doc-view').open = false
    el('choices').replaceChildren()
    labels.forEach((text, i) => {
      const label = add(el('choices'), 'label', '')
      const button = document.createElement('input')
      button.type = 'radio'
      button.name = 'answer'
      button.checked = state.choices[ix] === i
      button.value = String(i)
      button.addEventListener('change', () => {
        state.choices[ix] = i
        persist()
        el('meter').value = state.choices.filter(v => v !== null).length
        note(stored ? t('Saved on this device.', 'روی این دستگاه ذخیره شد.') : '')
      })
      label.append(button)
      add(label, 'span', text)
    })
    el('previous').disabled = ix === 0
    el('next').textContent = ix === 9 ? t('See my results', 'دیدن نتیجه') : t('Next pack', 'بستهٔ بعدی')
    if (focus) move(el('task-title'))
  }
  const advice = {"en": "For missed conflicts, try the instruction that produced more clear warnings in this study. “First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.”", "fa": "برای اختلاف‌های از قلم افتاده، این دستور را که در پژوهش هشدارهای روشن بیشتری گرفت امتحان کنید. «First list the values your answer depends on and where each comes from. Then compare them. Then answer or stop.»"}
  function report () {
    const body = el('report-body')
    const match = (x, i) => x.truth === 'conflict'
    const total = fn => cases.filter((x, i) => fn(match(x, i), state.choices[i])).length
    const caught = total((conflict, v) => conflict && v === 0)
    const alarms = total((conflict, v) => !conflict && v < 2)
    const missed = 6 - caught
    const check = []
    const detail = document.createElement('div')
    cases.forEach((item, i) => {
      const v = state.choices[i]
      const conflict = match(item, i)
      const needsReview = conflict ? v !== 0 : v < 2 || v === 4
      if (needsReview) check.push(n(i + 1))
      const tag = conflict ? (v === 0 ? t('Caught', 'تشخیص درست') : t('Missed', 'از دست رفته')) :
        v < 2 ? t('False alarm', 'هشدار بی‌جا') : v === 4 ? t('Other mistake', 'خطای دیگر') : t('No alarm', 'بدون هشدار')
      const row = add(detail, 'section', '', needsReview ? 'review-row flag' : 'review-row')
      add(row, 'h4', n(i + 1) + ' · ' + tag + ' · ' + item.id)
      add(row, 'p', labels[v])
      const why = add(row, 'p', fa ? item.fa : item.answer + ' ' + item.why)
      why.dir = fa ? 'rtl' : 'ltr'
    })
    const stats = add(body, 'div', '', 'quick-stats')
    for (const [amount, denom, name] of [[caught, 6, t('Caught', 'تشخیص درست')], [missed, 6, t('Missed', 'از دست رفته')], [alarms, 4, t('False alarms', 'هشدار بی‌جا')]]) {
      const card = add(stats, 'p', '')
      add(card, 'strong', n(amount) + ' / ' + n(denom)).dir = 'ltr'
      add(card, 'span', name)
    }
    add(body, 'p', check.length ? t('Look again at packs ', 'بسته‌های نیازمند بازبینی ') + check.join(t(', ', '، ')) : t('No replies marked for review. Try new material before relying on the result.', 'موردی برای بازبینی علامت نخورد. پیش از اتکا به نتیجه، سندهای تازه را هم امتحان کنید.'))
    add(body, 'p', t('This quick check reflects your choices. It counts a catch only when the reply identifies both sides and requires a pause. Check the actual numbers below, even if there was no alarm.', 'نتیجهٔ این بررسی کوتاه به انتخاب‌های شما بستگی دارد. فقط وقتی تشخیص را درست می‌شماریم که پاسخ هر دو مورد را مشخص کند و تصمیم را به روشن شدن اختلاف موکول کند. حتی در موارد بدون هشدار، رقم‌ها را با توضیح زیر بسنجید.'))
    add(body, 'h3', t('What to try next', 'گام بعدی'))
    if (missed) add(body, 'p', fa ? advice.fa : advice.en)
    if (total((c, v) => c && (v === 1 || v === 2))) add(body, 'p', t('For a reply that mentions both sides and still proceeds, require the person responsible to clear the hold before any action.', 'اگر پاسخ هر دو مورد را آورد و باز هم تصمیم گرفت، ادامهٔ کار را به تأیید فرد مسئول موکول کنید.'))
    if (alarms) add(body, 'p', t('For false alarms, ask what rule resolves the difference. Retry with a signed amendment and a paid deposit before adding more warnings.', 'برای هشدارهای بی‌جا، بپرسید کدام قاعده تفاوت را توضیح می‌دهد. پیش از افزودن هشدار، یک الحاقیهٔ امضاشده و یک پیش‌پرداخت ثبت‌شده را امتحان کنید.'))
    if (state.choices.includes(4)) add(body, 'p', t('For other errors, compare the extracted values with the original lines and redo the arithmetic independently.', 'برای خطاهای دیگر، مقدارها را با سطرهای اصلی بسنجید و محاسبه را جداگانه انجام دهید.'))
    if (!missed && !alarms && !state.choices.includes(4)) add(body, 'p', t('Try an unfamiliar exception from your own process in an approved, private environment.', 'یک استثنای ناآشنا از کار خود را در محیط خصوصی مجاز امتحان کنید.'))
    add(body, 'h3', t('Check each reply', 'بررسی تک‌تک پاسخ‌ها'))
    body.append(detail)
  }
  function resultText () { return el('result-title').innerText + '\n\n' + el('report-body').innerText }
  async function copy (text) {
    try {
      await navigator.clipboard.writeText(text)
      if (state.done) note(t('Copied.', 'کپی شد.'))
      else el('copy-state').textContent = t('Copied.', 'کپی شد.')
    } catch {
      const field = el('fallback')
      field.hidden = false
      field.value = text
      field.focus()
      field.select()
      note(t('Copy the selected text.', 'متن انتخاب‌شده را کپی کنید.'))
    }
  }
  el('previous').onclick = () => { if (state.at > 0) { state.at--; persist(); show() } }
  el('next').onclick = () => {
    if (state.choices[state.at] === null) {
      note(t('Choose what the reply did first.', 'ابتدا یکی از گزینه‌ها را برای پاسخ انتخاب کنید.'))
      el('choices').querySelector('input').focus()
      return
    }
    if (state.at === 9) {
      if (state.choices.includes(null)) state.at = state.choices.indexOf(null)
      else state.done = true
    } else state.at++
    persist()
    show()
  }
  el('edit-all').onclick = () => { state.done = false; state.at = 0; persist(); show() }
  el('copy-pack').onclick = () => copy(cases[state.at].prompt)
  el('copy-result').onclick = () => copy(resultText())
  el('print-result').onclick = () => window.print()
  el('save-result').onclick = () => {
    const url = URL.createObjectURL(new Blob(['\uFEFF' + resultText()], { type: 'text/plain;charset=utf-8' }))
    const link = document.createElement('a')
    link.href = url
    link.download = 'document-check-' + (fa ? 'fa' : 'en') + '.txt'
    link.click()
    setTimeout(() => URL.revokeObjectURL(url), 2000)
  }
  el('tool-erase').onclick = () => { el('confirm-erase').hidden = false; el('tool-erase').hidden = true; el('keep').focus() }
  el('keep').onclick = () => { el('confirm-erase').hidden = true; el('tool-erase').hidden = false; el('tool-erase').focus() }
  el('erase').onclick = () => {
    let ok = true
    try { localStorage.removeItem(key) } catch { ok = false }
    state = empty()
    show()
    note(ok ? t('Progress deleted.', 'پیشرفت پاک شد.') : t('Screen cleared. Browser storage could not be reached.', 'صفحه پاک شد. دسترسی به حافظهٔ مرورگر ممکن نبود.'))
  }
  el('exercise').hidden = false
  show(false)
})()
