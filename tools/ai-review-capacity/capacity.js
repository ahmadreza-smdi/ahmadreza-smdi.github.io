(() => {
  'use strict';
  const by = id => document.getElementById(id);
  const app = by('capacity');
  const menu = by('model');
  const counts = [1, 2, 3, 4].map(i => by('volume' + i));
  const fields = [...counts, by('seconds'), by('minutes'), by('rate')];
  const alphabet = app.dataset.digits;
  const local = n => String(n).replace(/[0-9]/g, c => alphabet[Number(c)]);
  const clock = seconds => local(Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0'));
  function parse(field) {
    const raw = field.value.trim().replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) % 16));
    const valid = /^[0-9]{1,5}$/.test(raw) &&
      Number(raw) >= Number(field.dataset.min) && Number(raw) <= Number(field.dataset.max);
    field.setAttribute('aria-invalid', String(!valid));
    return valid ? Number(raw) : null;
  }
  function update() {
    const values = fields.map(parse);
    const invalid = values.indexOf(null);
    by('error').hidden = invalid < 0;
    by('calculation').hidden = invalid >= 0;
    if (invalid >= 0) {
      by('error-field').textContent = fields[invalid].labels[0].textContent.trim();
      return;
    }
    const [seconds, minutes, rate] = values.slice(4);
    const limit = minutes * 60;
    const loads = values.slice(0, 4).map(n => n * seconds);
    const peak = Math.max(...loads);
    const total = loads.reduce((a, b) => a + b, 0);
    const cost = Math.floor((total * rate * 100 + 1800) / 3600);
    let extra = 0, spare = 0, over = 0;
    loads.forEach((value, i) => {
      const diff = value - limit;
      extra += Math.max(0, diff);
      spare += Math.max(0, -diff);
      if (diff > 0) over++;
      const line = by('load' + i);
      line.dataset.over = String(diff > 0);
      const chart = line.querySelector('meter');
      // All four bars share a scale. The text always gives the exact difference.
      chart.max = Math.max(peak, limit, 1);
      chart.value = value;
      line.querySelector('bdi').textContent = clock(value);
      const label = diff > 0 ? 'excess' : diff < 0 ? 'left' : 'exact';
      line.querySelector('small').textContent = app.dataset[label] + (diff ? ' ' + clock(Math.abs(diff)) : '');
    });
    by('over').textContent = local(over);
    by('extra').textContent = clock(extra);
    by('spare').textContent = clock(spare);
    by('total').textContent = clock(total);
    by('peak').textContent = clock(peak);
    by('pooled').textContent = clock(Math.max(extra - spare, 0));
    by('cost').textContent = local(Math.floor(cost / 100) + (alphabet[0] === '0' ? '.' : '٫') +
      String(cost % 100).padStart(2, '0'));
  }
  function load() {
    const choice = menu.options[menu.selectedIndex];
    if (choice.value !== 'custom') {
      choice.dataset.counts.split(',').forEach((value, i) => { counts[i].value = local(value); });
    }
    update();
  }
  menu.addEventListener('change', load);
  fields.forEach(field => field.addEventListener('input', () => {
    if (counts.includes(field)) menu.value = 'custom';
    update();
  }));
  by('reset').addEventListener('click', () => {
    menu.selectedIndex = 0;
    fields.slice(4).forEach(field => { field.value = field.defaultValue; });
    load();
  });
  load();
  app.hidden = false;
})();
