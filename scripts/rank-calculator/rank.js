/* Evaluate paired ranks for one fixed target per query. No network or storage. */
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const el = byId('interactive');
  const {labels, examples, digits} = JSON.parse(el.dataset.config);
  const source = byId('ranks');
  const depth = byId('cutoff');
  const picker = byId('example');
  const ascii = s => s.replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) & 15));
  const local = n => String(n).replace(/[0-9]/g, c => digits[Number(c)]);
  const put = (id, value) => { byId(id).textContent = value; };
  const enabled = id => { byId(id).hidden = false; };
  let report = null;

  function parse(raw) {
    const seen = new Set();
    const out = [];
    if (raw.length > 96000) throw new Error(labels.size);
    for (const [i, line] of ascii(raw).replace(/\r\n?/g, '\n').split('\n').entries()) {
      if (!line.trim()) continue;
      const clean = line.trim().replace(/،/g, ',');
      const fields = clean.includes(',') ? clean.split(',').map(x => x.trim()) : clean.split(/\s+/);
      if (i === 0 && fields.join(',').toLowerCase() === 'query,before,after') continue;
      const [id, before, after] = fields;
      const rank = /^(0|[1-9][0-9]{0,5})$/;
      if (fields.length !== 3 || !/^[A-Za-z0-9][A-Za-z0-9_.-]{0,47}$/.test(id)
          || !rank.test(before) || !rank.test(after)) {
        throw new Error(labels.format.replace('#', local(i + 1)));
      }
      if (seen.has(id)) throw new Error(labels.duplicate.replace('#', local(i + 1)));
      if (out.length === 1000) throw new Error(labels.size);
      seen.add(id);
      out.push([id, Number(before), Number(after)]);
    }
    if (!out.length) throw new Error(labels.empty);
    return out;
  }

  function evaluate(rows, k) {
    // All fractional contributions are integers in units of 1 / k!.
    let scale = 1n;
    for (let j = 2n; j <= BigInt(k); j++) scale *= j;
    const visible = rank => rank > 0 && rank <= k;
    const scores = [0n, 0n];
    const hits = [0n, 0n];
    const lost = [], gained = [];
    const csv = ['query,before,after,cutoff,visibility'];
    for (const [id, a, b] of rows) {
      [a, b].forEach((value, i) => {
        if (visible(value)) {
          scores[i] += scale / BigInt(value);
          hits[i]++;
        }
      });
      const change = visible(a) === visible(b) ? (visible(a) ? 'kept' : 'outside')
        : (visible(a) ? 'lost' : 'gained');
      if (change === 'lost') lost.push(id);
      if (change === 'gained') gained.push(id);
      csv.push([id, a, b, k, change].join(','));
    }
    return {lost, gained, hits, scores, scale, csv};
  }

  function score(key, values, denominator) {
    const [a, b] = values;
    function decimal(v) {
      const t = String((20000n * v + denominator) / (2n * denominator)).padStart(5, '0');
      return local(t.slice(0, -4) + (digits[0] === '0' ? '.' : '٫') + t.slice(-4));
    }
    put(key + '-old', decimal(a));
    put(key + '-new', decimal(b));
    put(key + '-change', a === b ? labels.same : b > a ? labels.up : labels.down);
  }

  function reset() {
    report = null;
    byId('results').hidden = true;
    byId('export').disabled = true;
    for (const box of [source, depth]) box.removeAttribute('aria-invalid');
    put('error', '');
    put('status', labels.waiting);
    for (const field of byId('results').querySelectorAll('[data-value]')) field.textContent = '';
  }

  function run() {
    reset();
    const value = ascii(depth.value.trim());
    const k = Number(value);
    const valid = /^[1-9][0-9]{0,2}$/.test(value) && k <= 100;
    let rows;
    try {
      if (!valid) throw new Error(labels.cutoff);
      rows = parse(source.value);
    } catch (e) {
      const box = valid ? source : depth;
      box.setAttribute('aria-invalid', 'true');
      put('error', e.message);
      put('status', labels.invalid);
      box.focus();
      return;
    }
    const {lost, gained, hits, scores, scale, csv} = evaluate(rows, k);
    const n = BigInt(rows.length);
    score('mrr', scores, n * scale);
    score('recall', hits, n);
    for (const [name, ids] of [['lost', lost], ['gained', gained]]) {
      put(name + '-count', local(ids.length));
      put(name + '-ids', ids.length ? ids.join(' · ') : '—');
    }
    put('prior', local(hits[0]));
    put('next', local(hits[1]));
    put('status', labels.result.replace('{n}',local(n)).replace('{k}',local(k))
      .replace('{a}',local(lost.length)).replace('{b}',local(gained.length)));
    report = csv.join('\r\n') + '\r\n';
    byId('export').disabled = false;
    enabled('results');
  }

  function load() {
    const key = picker.value;
    if (!key) return;
    source.value = examples[key];
    depth.value = local(3);
    run();
  }
  picker.addEventListener('change', load);
  source.addEventListener('input', () => { picker.value = ''; reset(); });
  depth.addEventListener('input', reset);
  byId('compare').addEventListener('click', run);
  byId('clear').addEventListener('click', () => {
    source.value = '';
    picker.value = '';
    depth.value = local(3);
    reset();
    source.focus();
  });
  byId('export').addEventListener('click', () => {
    if (!report) return;
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([report], {type:'text/csv;charset=utf-8'}));
    link.download = 'search-rank-changes.csv';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  });
  window.addEventListener('pageshow', event => { if (event.persisted) reset(); });
  picker.value = '2442';
  load();
  enabled('interactive');
})();
