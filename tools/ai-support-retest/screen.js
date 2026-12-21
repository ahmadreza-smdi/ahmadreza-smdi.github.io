'use strict';

// Count all ordered choices of two screening runs among four.
// A decision is flagged when either of the remaining checks fails.
function retest(counts) {
  const [zero, one, two, three, four] = counts;
  const first = 3 * one + 6 * two + 9 * three + 12 * four;
  const both = 2 * two + 6 * three + 12 * four;
  const failedFirst = 3 * one + 6 * two + 6 * three;
  const failedBoth = 2 * two + 6 * three;
  return {
    tasks: zero + one + two + three + four,
    first, both, failedFirst, failedBoth,
    removed: failedFirst - failedBoth,
    held: 3 * three
  };
}

function readCount(raw) {
  const digits = raw.trim().replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) & 15));
  return /^[0-9]{1,6}$/.test(digits) ? Number(digits) : null;
}

function start() {
  const el = id => document.getElementById(id);
  const fields = [0, 1, 2, 3, 4].map(i => el('n' + i));
  const select = el('example');
  const error = el('error');
  const locale = {en: 'en', fa: 'fa-IR', ar: 'ar-EG'}[document.documentElement.lang];
  const separator = {en: ' of ', fa: ' از ', ar: ' من '}[document.documentElement.lang];
  const count = new Intl.NumberFormat(locale, {useGrouping: false});
  const fixed = new Intl.NumberFormat(locale, {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const pct = new Intl.NumberFormat(locale, {style: 'percent', minimumFractionDigits: 2, maximumFractionDigits: 2});
  const show = (key, value) => { el(key).textContent = value; };

  function update() {
    const values = fields.map(field => readCount(field.value));
    fields.forEach((field, i) => field.setAttribute('aria-invalid', String(values[i] === null)));
    const message = values.includes(null) ? error.dataset.invalid :
      values.every(v => v === 0) ? error.dataset.empty : '';
    if (error.textContent !== message) error.textContent = message;
    el('figures').hidden = Boolean(message);
    if (message) return;
    const r = retest(values);
    function rate(id, flags, total) {
      show(id, total ? pct.format(flags / total) : '—');
      show(id + '-fraction', count.format(flags) + separator + count.format(total));
      el(id + '-bar').value = total ? flags / total : 0;
      el(id + '-bar').hidden = !total;
    }
    rate('a', r.failedFirst, r.first);
    rate('b', r.failedBoth, r.both);
    for (const key of ['tasks', 'first', 'removed', 'held']) show(key, count.format(r[key]));
    show('ratio', r.removed ? fixed.format(r.first / r.removed) : '—');
  }

  select.addEventListener('change', () => {
    if (select.value) {
      select.value.split(',').forEach((value, i) => { fields[i].value = count.format(Number(value)); });
      update();
    }
  });
  fields.forEach(field => field.addEventListener('input', () => {
    select.value = '';
    update();
  }));
  update();
  el('interactive').hidden = false;
}

if (typeof document !== 'undefined') start();
