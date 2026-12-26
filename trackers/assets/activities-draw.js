// Shared helpers for every drawing on the page
window.YF = (function () {
  const fams = ['Running', 'Hiking', 'Skiing', 'Climbing', 'Biking', 'Lifting', 'Other'];
  const color = (fam) => 'var(--c-' + String(fam || 'other').toLowerCase().split(' ')[0] + ')';
  const parseDay = (d) => new Date(d + 'T00:00:00Z');
  const years = ['2023', '2024', '2025', '2026'];
  const yearColor = (y) => (y === '2026' ? 'var(--ink)' : 'var(--y' + y + ')');
  function format(v, kind) {
    if (v === null || v === undefined || v === '' || Number.isNaN(v)) return '—';
    if (kind === 'date') return d3.utcFormat('%b %-d')(parseDay(v));
    if (kind === 'longdate') return d3.utcFormat('%A, %B %-d')(parseDay(v));
    if (kind === 'pct') return (v > 0 ? '+' : v < 0 ? '−' : '') + d3.format(',')(Math.abs(v)) + '%';
    if (kind === '1') return d3.format(',.1f')(v);
    return d3.format(',')(Math.round(v));
  }
  function findRow(el, rows) {
    if (el.dataset.row !== undefined) return rows[Number(el.dataset.row)];
    if (!el.dataset.where) return null;
    const conds = el.dataset.where.split('&').map((p) => p.split('=').map(decodeURIComponent));
    return rows.find((r) => conds.every(([k, v]) => String(r[k]) === v));
  }
  function tip(container) {
    const t = document.createElement('div');
    t.className = 'tip';
    t.hidden = true;
    container.appendChild(t);
    return {
      show(event, title, lines) {
        t.replaceChildren();
        const head = document.createElement('div');
        head.className = 't';
        head.textContent = title;
        t.appendChild(head);
        for (const line of lines) {
          const row = document.createElement('div');
          row.textContent = line;
          t.appendChild(row);
        }
        t.hidden = false;
        const box = container.getBoundingClientRect();
        let x = event.clientX - box.left + 14;
        const y = event.clientY - box.top + 14;
        if (x + t.offsetWidth > box.width) x = Math.max(0, event.clientX - box.left - t.offsetWidth - 14);
        t.style.left = x + 'px';
        t.style.top = y + 'px';
      },
      hide() { t.hidden = true; }
    };
  }
  // Returns true when the drawing should stop: not loaded yet or failed
  function waiting(el, d, what) {
    if (d.status === 'ok') return false;
    el.replaceChildren();
    if (d.status === 'error') {
      const p = document.createElement('p');
      p.className = 'err';
      p.textContent = 'This ' + (what || 'chart') + ' couldn’t load. Open Sources to see which data failed.';
      el.appendChild(p);
    }
    return true;
  }
  function svg(el, width, height, label) {
    return d3.select(el).append('svg').attr('viewBox', `0 0 ${width} ${height}`).attr('height', height)
      .attr('role', 'img').attr('aria-label', label || el.getAttribute('aria-label') || '');
  }
  return {fams, years, color, yearColor, parseDay, format, findRow, tip, waiting, svg};
})();

dash.onData(() => {
  document.querySelectorAll('.yf .blaze[data-fam]').forEach((b) => {
    b.style.background = YF.color(b.dataset.fam);
  });
});

dash.draw('num', (el) => {
  const d = dash.data(el.dataset.source);
  if (d.status !== 'ok' || !Array.isArray(d.data)) {
    el.textContent = '—';
    return;
  }
  const row = YF.findRow(el, d.data);
  const v = row ? row[el.dataset.field] : null;
  el.textContent = YF.format(v, el.dataset.fmt);
  const flag = /^y\d{4}$/.test(el.dataset.field || '') && row ? row['p' + el.dataset.field.slice(1)] : false;
  el.classList.toggle('partial', Boolean(flag));
  if (el.dataset.fmt === 'pct') {
    el.classList.toggle('up', v > 0);
    el.classList.toggle('down', v < 0);
  }
});

dash.draw('txt', (el) => {
  const d = dash.data(el.dataset.source);
  if (d.status !== 'ok' || !Array.isArray(d.data)) {
    el.textContent = '—';
    return;
  }
  const row = YF.findRow(el, d.data);
  const v = row ? row[el.dataset.field] : '';
  el.textContent = v === null || v === undefined || v === '' ? '—' : String(v);
});

// The year marks used across the page: 2026 filled, earlier years hollow and fading
dash.draw('key', (el) => {
  const ns = 'http://www.w3.org/2000/svg';
  const mark = (year) => {
    const span = document.createElement('span');
    const icon = document.createElementNS(ns, 'svg');
    icon.setAttribute('width', '14');
    icon.setAttribute('height', '14');
    icon.setAttribute('aria-hidden', 'true');
    const c = document.createElementNS(ns, 'circle');
    c.setAttribute('cx', '7');
    c.setAttribute('cy', '7');
    c.setAttribute('r', year === '2026' ? '6' : '5');
    c.style.fill = year === '2026' ? 'var(--ink)' : 'var(--paper)';
    c.style.stroke = year === '2026' ? 'none' : YF.yearColor(year);
    c.style.strokeWidth = '2';
    icon.appendChild(c);
    span.appendChild(icon);
    span.appendChild(document.createTextNode(year));
    span.style.color = year === '2026' ? 'var(--ink)' : YF.yearColor(year);
    return span;
  };
  el.replaceChildren(...YF.years.slice().reverse().map(mark));
});

dash.draw('legend', (el) => {
  el.replaceChildren(...YF.fams.map((f) => {
    const s = document.createElement('span');
    const i = document.createElement('i');
    i.style.background = YF.color(f);
    s.appendChild(i);
    const c = dash.data('calendar').data, n = c.filter((r) => r.all.includes(f)).length;
    s.appendChild(document.createTextNode(f + ' (' + n + ' of ' + (Date.UTC(2027, 0, 1) - Date.UTC(2023, 0, 1)) / 86400000 + ')'));
    return s;
  }));
});

// One strip per ledger row: a mark for each year, 2026 filled in the sport's color
dash.draw('dumbbell', (el) => {
  const d = dash.data('compare');
  el.replaceChildren();
  if (d.status !== 'ok') return;
  const r = d.data.find((row) => row.key === el.dataset.k);
  if (!r) return;
  const width = el.clientWidth || 160;
  const h = 22;
  const vals = YF.years.map((y) => ({year: y, v: r['y' + y]})).filter((p) => p.v !== null && p.v !== undefined);
  const max = d3.max(vals, (p) => p.v) || 1;
  const x = d3.scaleLinear().domain([0, max]).range([7, width - 7]);
  const s = YF.svg(el, width, h, 'Marks comparing each year');
  s.append('line').attr('x1', x(0)).attr('x2', width - 7).attr('y1', h / 2).attr('y2', h / 2)
    .style('stroke', 'var(--rule)').style('stroke-width', 1);
  const p25 = vals.find((p) => p.year === '2025');
  const p26 = vals.find((p) => p.year === '2026');
  if (p25 && p26) {
    s.append('line').attr('x1', x(p25.v)).attr('x2', x(p26.v)).attr('y1', h / 2).attr('y2', h / 2)
      .style('stroke', YF.color(el.dataset.fam)).style('stroke-width', 3).style('opacity', 0.55);
  }
  for (const p of vals.filter((q) => q.year !== '2026')) {
    s.append('circle').attr('cx', x(p.v)).attr('cy', h / 2).attr('r', p.year === '2025' ? 5 : 4)
      .style('fill', 'var(--paper)').style('stroke', YF.yearColor(p.year)).style('stroke-width', 2);
  }
  if (p26) {
    s.append('circle').attr('cx', x(p26.v)).attr('cy', h / 2).attr('r', 6.5).style('fill', YF.color(el.dataset.fam));
  }
});

// Hero: running total of feet climbed, 2026 as a filled ridge over earlier years' lines
dash.draw('ridge', (el) => {
  const d = dash.data('ridge');
  if (YF.waiting(el, d)) return;
  el.replaceChildren();
  const away = dash.data('away');
  const trips = away.status === 'ok' ? away.data : [];
  const rows = d.data;
  const width = el.clientWidth || 800;
  const narrow = width < 560;
  const height = narrow ? 250 : 320;
  const m = {t: narrow ? 46 : 64, r: narrow ? 8 : 92, b: 26, l: 2};
  const x = d3.scaleLinear().domain([1, 365]).range([m.l, width - m.r]);
  const last = rows.filter((r) => r.y2026 !== null).pop() || rows[0];
  const end = rows[rows.length - 1];
  const yMax = Math.max(end.y2023, end.y2024, end.y2025, last.y2026 || 0) * 1.04 || 1;
  const y = d3.scaleLinear().domain([0, yMax]).range([height - m.b, m.t]);
  const s = YF.svg(el, width, height);

  // Contour lines double as the y axis
  const ticks = y.ticks(narrow ? 3 : 4).filter((t) => t > 0);
  const g = s.append('g');
  g.selectAll('line').data(ticks).join('line')
    .attr('x1', m.l).attr('x2', width - m.r).attr('y1', (t) => y(t)).attr('y2', (t) => y(t))
    .style('stroke', 'var(--topo)').style('stroke-width', 0.75).style('opacity', 0.45);
  g.selectAll('text').data(ticks).join('text')
    .attr('x', m.l).attr('y', (t) => y(t) - 4)
    .style('fill', 'var(--topo)')
    .text((t) => d3.format(',')(t) + ' h');

  // Month ticks along the base
  const months = d3.range(12).map((i) => ({i: i, day: Math.floor((Date.UTC(2026, i, 1) - Date.UTC(2026, 0, 1)) / 86400000) + 1}));
  s.append('g').selectAll('text').data(months).join('text')
    .attr('x', (mo) => x(mo.day)).attr('y', height - 6)
    .text((mo) => (narrow && mo.i % 2 ? '' : d3.utcFormat('%b')(new Date(Date.UTC(2026, mo.i, 1)))));
  s.append('line').attr('x1', m.l).attr('x2', width - m.r).attr('y1', y(0)).attr('y2', y(0))
    .style('stroke', 'var(--ink)').style('stroke-width', 1.5);

  const r26 = rows.filter((r) => r.y2026 !== null);
  const area = d3.area().x((r) => x(r.day)).y0(y(0)).y1((r) => y(r.y2026)).curve(d3.curveStepAfter);
  const STACK = ['Lifting', 'Biking', 'Skiing', 'Running', 'Hiking', 'Climbing', 'Other'], by = dash.data('sport').data, under = r26.map(() => 0);
  for (const f of STACK) {
    const p = r26.map((r, i) => ({day: r.day, a: under[i], b: (under[i] += by[f][i] || 0)}));
    s.append('path').attr('d', d3.area().x((q) => x(q.day)).y0((q) => y(q.a)).y1((q) => y(q.b)).curve(d3.curveStepAfter)(p)).style('fill', YF.color(f));
  }
  for (const yr of ['2023', '2024', '2025']) {
    const line = d3.line().x((r) => x(r.day)).y((r) => y(r['y' + yr])).curve(d3.curveStepAfter);
    s.append('path').attr('d', line(rows)).style('fill', 'none').style('stroke', YF.yearColor(yr))
      .style('stroke-width', yr === '2025' ? 2 : 1.5).style('stroke-dasharray', yr === '2025' ? '5 4' : '2 3');
  }

  // End labels, nudged apart when two years finish close together
  if (!narrow) {
    const ends = ['2023', '2024', '2025', '2026'].map((yr) => ({yr: yr, x: x(365) + 8, y: y(yr === '2026' ? last.y2026 : end['y' + yr]) + 5}));
    ends.sort((a, b) => a.y - b.y);
    for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;
    for (const e of ends) {
      s.append('text').attr('x', e.x).attr('y', e.y).style('fill', e.yr === '2026' ? 'var(--ink)' : YF.yearColor(e.yr)).style('font-weight', 600).text(e.yr);
    }
  }

  // Trip flags: placed right to left, so an earlier flag rises above a later one instead of crossing it
  const flagH = narrow ? 15 : 19;
  const fg = s.append('g');
  const rowStart = [];
  const placed = [];
  for (const t of trips.slice().reverse()) {
    const doy = Math.floor((Date.parse(t.start + 'T00:00:00Z') - Date.UTC(2026, 0, 1)) / 86400000) + 1;
    const r = rows[doy - 1];
    if (!r || r.y2026 === null) continue;
    const fx = x(doy);
    const label = fg.append('text').text(t.region).style('fill', 'var(--ink)').style('font-weight', 600);
    const w = label.node().getComputedTextLength() + 8;
    let row = 0;
    while (rowStart[row] !== undefined && fx + 4 + w > rowStart[row]) row++;
    rowStart[row] = fx;
    const ly = m.t - 12 - row * flagH;
    label.attr('x', fx + 4).attr('y', ly);
    placed.push({fx: fx, ly: ly, base: y(r.y2026)});
  }
  for (const f of placed) {
    fg.append('line').attr('x1', f.fx).attr('x2', f.fx).attr('y1', f.ly - 10).attr('y2', f.base)
      .style('stroke', 'var(--ink)').style('stroke-width', 1);
  }

  // Pointer readout
  const tip = YF.tip(el);
  const cursor = s.append('line').attr('y1', m.t).attr('y2', y(0)).style('stroke', 'var(--c-running)').style('stroke-width', 1.5).style('display', 'none');
  s.append('rect').attr('x', m.l).attr('y', 0).attr('width', width - m.l - m.r).attr('height', height).style('fill', 'transparent')
    .on('pointermove', (event) => {
      const [px] = d3.pointer(event);
      const day = Math.max(1, Math.min(365, Math.round(x.invert(px))));
      const r = rows[day - 1];
      cursor.attr('x1', x(day)).attr('x2', x(day)).style('display', null);
      const lines = [];
      if (r.y2026 !== null) lines.push('2026: ' + d3.format(',.0f')(r.y2026) + ' hours so far' + (r.gain2026 ? ', ' + r.gain2026 + ' that day' : ''));
      for (const yr of ['2025', '2024', '2023']) lines.push(yr + ': ' + d3.format(',.0f')(r['y' + yr]) + ' hours by this date');
      tip.show(event, d3.utcFormat('%B %-d')(YF.parseDay(r.date)), lines);
    })
    .on('pointerleave', () => { tip.hide(); cursor.style('display', 'none'); });
});

// Year-long calendars, one strip per year, newest on top
dash.draw('calendar', (el) => {
  const d = dash.data('calendar');
  if (YF.waiting(el, d)) return;
  el.replaceChildren();
  const byDate = new Map(d.data.map((r) => [r.date, r]));
  const width = el.clientWidth || 800;
  const left = 44;
  const cell = Math.max(5, Math.min(17, Math.floor((width - left) / 53)));
  const gap = cell > 9 ? 2 : 1;
  const block = cell * 7 + 26;
  const height = block * YF.years.length;
  const s = YF.svg(el, width, height);
  const tip = YF.tip(el);
  const defs = s.append('defs'), made = new Map();
  const paint = (all) => {                            // one color, or a diagonal stripe for each sport
    if (all.length === 1) return YF.color(all[0]);
    const key = all.join();
    if (!made.has(key)) {
      const g = defs.append('linearGradient').attr('id', 'mix' + made.size).attr('x1', 0).attr('y1', 0).attr('x2', 1).attr('y2', 1);
      all.forEach((f, i) => [i, i + 1].forEach((k) => g.append('stop').attr('offset', k / all.length).style('stop-color', YF.color(f))));
      made.set(key, 'url(#mix' + made.size + ')');
    }
    return made.get(key);
  };
  YF.years.slice().reverse().forEach((year, yi) => {
    const top = yi * block + 18;
    const start = Date.UTC(Number(year), 0, 1);
    const startDow = (new Date(start).getUTCDay() + 6) % 7;
    const days = [];
    for (let i = 0; i < (Number(year) % 4 ? 365 : 366); i++) {
      const iso = new Date(start + i * 86400000).toISOString().slice(0, 10);
      const idx = i + startDow;
      days.push({iso: iso, week: Math.floor(idx / 7), dow: idx % 7});
    }
    s.append('text').attr('x', 0).attr('y', top + cell * 3.7).style('font-weight', 600)
      .style('font-size', '17px').style('fill', YF.yearColor(year)).text(year);
    const months = d3.utcMonths(new Date(start), new Date(Date.UTC(Number(year) + 1, 0, 1)));
    s.append('g').selectAll('text').data(months).join('text')
      .attr('x', (mo) => left + Math.floor(((mo - start) / 86400000 + startDow) / 7) * cell)
      .attr('y', top - 5)
      .text((mo, i) => (width < 520 && i % 2 ? '' : d3.utcFormat(width < 700 ? '%b' : '%B')(mo)));
    s.append('g').selectAll('rect').data(days).join('rect')
      .attr('x', (p) => left + p.week * cell).attr('y', (p) => top + p.dow * cell)
      .attr('width', cell - gap).attr('height', cell - gap).attr('rx', 1)
      .style('fill', (p) => (byDate.has(p.iso) ? paint(byDate.get(p.iso).all) : 'var(--cell)'))
      .on('pointermove', (event, p) => {
        const r = byDate.get(p.iso);
        tip.show(event, d3.utcFormat('%a %b %-d, %Y')(YF.parseDay(p.iso)), r ? r.say : ['Rest day']);
      })
      .on('pointerleave', () => tip.hide());
  });
});

// Active days per month, one line per year
dash.draw('monthly', (el) => {
  const d = dash.data('monthly');
  if (YF.waiting(el, d)) return;
  el.replaceChildren();
  const width = el.clientWidth || 800;
  const height = 280;
  const m = {t: 18, r: width < 560 ? 10 : 46, b: 26, l: 30};
  const x = d3.scalePoint().domain(d.data.map((r) => r.month)).range([m.l + (width < 560 ? 14 : 30), width - m.r - (width < 560 ? 6 : 24)]);
  const y = d3.scaleLinear().domain([0, 31]).range([height - m.b, m.t]);
  const s = YF.svg(el, width, height);
  s.append('g').selectAll('line').data([10, 20, 30]).join('line')
    .attr('x1', m.l).attr('x2', width - m.r).attr('y1', (t) => y(t)).attr('y2', (t) => y(t))
    .style('stroke', 'var(--topo)').style('stroke-width', 0.75).style('opacity', 0.4);
  s.append('g').selectAll('text').data([10, 20, 30]).join('text')
    .attr('x', 0).attr('y', (t) => y(t) + 4).style('fill', 'var(--topo)').text((t) => t);
  const order = ['2023', '2024', '2025', '2026'], main = {}, bw = Math.min(46, (width - m.l - m.r) / 12 * 0.62);
  for (const c of dash.data('calendar').data) if (c.year === '2026') { const o = main[c.date.slice(5, 7)] = main[c.date.slice(5, 7)] || {}; o[c.family] = (o[c.family] || 0) + 1; }
  for (const r of d.data) {
    let at = 0;
    for (const f of YF.fams) { const n = (main[r.month] || {})[f] || 0; if (n) s.append('rect').attr('x', x(r.month) - bw / 2).attr('width', bw).attr('y', y(at + n)).attr('height', y(at) - y(at + n)).style('fill', YF.color(f)); at += n; }
  }
  for (const yr of order.slice(0, 3)) {
    const line = d3.line().x((r) => x(r.month)).y((r) => y(r['y' + yr]));
    s.append('path').attr('d', line(d.data)).style('fill', 'none').style('stroke', YF.yearColor(yr))
      .style('stroke-width', yr === '2026' ? 3 : yr === '2025' ? 2 : 1.5)
      .style('stroke-dasharray', yr === '2026' ? null : yr === '2025' ? '5 4' : '2 3');
    if (yr === '2026') {
      s.append('g').selectAll('circle').data(d.data).join('circle')
        .attr('cx', (r) => x(r.month)).attr('cy', (r) => y(r.y2026)).attr('r', 3.5).style('fill', 'var(--ink)');
    }
  }
  if (width >= 560) {
    const lastRow = d.data[d.data.length - 1];
    const ends = order.slice(0, 3).map((yr) => ({yr: yr, y: y(lastRow['y' + yr]) + 4})).sort((a, b) => a.y - b.y);
    for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
    for (const e of ends) {
      s.append('text').attr('x', width - m.r + 8).attr('y', e.y).style('fill', e.yr === '2026' ? 'var(--ink)' : YF.yearColor(e.yr)).style('font-weight', 600).text(e.yr);
    }
  }
  s.append('g').selectAll('text.mo').data(d.data).join('text').attr('class', 'mo')
    .attr('x', (r) => x(r.month)).attr('y', height - 6).attr('text-anchor', 'middle')
    .text((r) => d3.utcFormat('%b')(new Date(Date.UTC(2026, Number(r.month) - 1, 1))).slice(0, width < 420 ? 1 : 3));
  s.append('line').attr('x1', m.l).attr('x2', width - m.r).attr('y1', y(0)).attr('y2', y(0)).style('stroke', 'var(--ink)').style('stroke-width', 1.5);
  const tip = YF.tip(el);
  const cursor = s.append('line').attr('y1', m.t).attr('y2', y(0)).style('stroke', 'var(--c-running)').style('display', 'none');
  s.append('rect').attr('x', m.l).attr('y', 0).attr('width', width - m.l - m.r + 8).attr('height', height).style('fill', 'transparent')
    .on('pointermove', (event) => {
      const [px] = d3.pointer(event);
      const r = d.data.reduce((best, row) => (Math.abs(x(row.month) - px) < Math.abs(x(best.month) - px) ? row : best), d.data[0]);
      cursor.attr('x1', x(r.month)).attr('x2', x(r.month)).style('display', null);
      tip.show(event, d3.utcFormat('%B')(new Date(Date.UTC(2026, Number(r.month) - 1, 1))), order.slice().reverse().map((yr) => yr + ': ' + r['y' + yr] + ' days').concat(YF.fams.filter((f) => (main[r.month] || {})[f]).map((f) => f + ' first on ' + main[r.month][f])));
    })
    .on('pointerleave', () => { tip.hide(); cursor.style('display', 'none'); });
});

// Grade pyramid: hardest at the top, 2025 to the left, 2026 to the right
dash.draw('pyramid', (el) => {
  const d = dash.data('grades');
  if (YF.waiting(el, d)) return;
  el.replaceChildren();
  const rows = d.data.slice().reverse();
  const width = el.clientWidth || 500;
  const row = 28;
  const top = 26;
  const height = top + rows.length * row;
  const mid = 96;
  const half = (width - mid) / 2;
  const max = d3.max(rows, (r) => Math.max(r.y2025, r.y2026)) || 1;
  const x = d3.scaleLinear().domain([0, max]).range([0, half - 30]);
  const s = YF.svg(el, width, height);
  s.append('text').attr('x', half - 4).attr('y', 14).attr('text-anchor', 'end').style('fill', 'var(--topo)').style('font-weight', 600).text('2025');
  s.append('text').attr('x', half + mid + 4).attr('y', 14).style('fill', 'var(--c-climbing)').style('font-weight', 600).text('2026');
  const tip = YF.tip(el);
  const g = s.append('g').selectAll('g').data(rows).join('g').attr('transform', (r, i) => `translate(0,${top + i * row})`);
  g.append('text').attr('x', half + mid / 2).attr('y', row * 0.62).attr('text-anchor', 'middle')
    .style('fill', 'var(--ink)').style('font-weight', 600).style('font-size', '15px').text((r) => r.grade);
  g.append('rect').attr('x', (r) => half - x(r.y2025)).attr('y', 3).attr('height', row - 6).attr('width', (r) => x(r.y2025))
    .style('fill', 'var(--topo)').style('opacity', 0.6);
  g.append('rect').attr('x', half + mid).attr('y', 3).attr('height', row - 6).attr('width', (r) => x(r.y2026))
    .style('fill', 'var(--c-climbing)');
  g.append('text').attr('x', (r) => half - x(r.y2025) - 6).attr('y', row * 0.62).attr('text-anchor', 'end').text((r) => (r.y2025 ? r.y2025 : ''));
  g.append('text').attr('x', (r) => half + mid + x(r.y2026) + 6).attr('y', row * 0.62).style('fill', 'var(--ink)').text((r) => (r.y2026 ? r.y2026 : ''));
  g.append('rect').attr('x', 0).attr('y', 0).attr('width', width).attr('height', row).style('fill', 'transparent')
    .on('pointermove', (event, r) => tip.show(event, r.grade, ['2026: ' + r.y2026 + ' pitches', '2025: ' + r.y2025 + ' pitches']))
    .on('pointerleave', () => tip.hide());
});

// Ski days per mountain: one column per year, circle area shows days
dash.draw('resorts', (el) => {
  const d = dash.data('resorts');
  if (YF.waiting(el, d)) return;
  el.replaceChildren();
  const rows = d.data;
  const width = el.clientWidth || 700;
  const row = 32;
  const top = 26;
  const height = top + rows.length * row;
  const s = YF.svg(el, width, height);
  const labels = s.append('g').selectAll('text').data(rows).join('text')
    .attr('x', 0).attr('y', (r, i) => top + i * row + row * 0.6).style('fill', 'var(--ink)').style('font-size', '16px').text((r) => r.resort);
  let lw = 0;
  labels.each(function () { lw = Math.max(lw, this.getComputedTextLength()); });
  lw = Math.min(lw + 18, width * 0.45);
  const x = d3.scalePoint().domain(YF.years).range([lw + 22, Math.min(width - 22, lw + 22 + 360)]);
  const max = d3.max(rows, (r) => d3.max(YF.years, (y) => r['y' + y])) || 1;
  const rad = d3.scaleSqrt().domain([0, max]).range([0, Math.min(15, row / 2 - 1)]);
  s.append('g').selectAll('text').data(YF.years).join('text')
    .attr('x', (y) => x(y)).attr('y', 14).attr('text-anchor', 'middle').style('font-weight', 600)
    .style('fill', (y) => YF.yearColor(y)).text((y) => y);
  const tip = YF.tip(el);
  const g = s.append('g').selectAll('g').data(rows).join('g').attr('transform', (r, i) => `translate(0,${top + i * row})`);
  for (const yr of YF.years) {
    g.append('circle').attr('cx', x(yr)).attr('cy', row / 2).attr('r', (r) => rad(r['y' + yr]))
      .style('fill', yr === '2026' ? 'var(--c-skiing)' : YF.yearColor(yr)).style('opacity', yr === '2026' ? 1 : 0.75);
    g.append('text').attr('x', x(yr)).attr('y', row / 2 + 4).attr('text-anchor', 'middle')
      .style('font-size', '12px').style('font-weight', 600)
      .style('fill', (r) => (rad(r['y' + yr]) > 8 ? 'var(--paper)' : 'var(--ink)'))
      .attr('dx', (r) => (rad(r['y' + yr]) > 8 ? 0 : rad(r['y' + yr]) + 8))
      .text((r) => (r['y' + yr] ? r['y' + yr] : ''));
  }
  g.append('rect').attr('x', 0).attr('width', width).attr('height', row).style('fill', 'transparent')
    .on('pointermove', (event, r) => tip.show(event, r.resort, YF.years.slice().reverse().map((yr) => yr + ': ' + r['y' + yr] + ' days')))
    .on('pointerleave', () => tip.hide());
});

dash.draw('places', (el) => {
  const d = dash.data('places');
  if (YF.waiting(el, d)) return;
  el.replaceChildren();
  const rows = d.data;
  const width = el.clientWidth || 400;
  const row = 28;
  const height = rows.length * row;
  const s = YF.svg(el, width, height);
  const labels = s.append('g').selectAll('text').data(rows).join('text')
    .attr('x', 0).attr('y', (r, i) => i * row + row * 0.62).style('fill', 'var(--ink)').style('font-size', '16px').text((r) => r.region);
  let lw = 0;
  labels.each(function () { lw = Math.max(lw, this.getComputedTextLength()); });
  lw = Math.min(lw + 12, width * 0.45);
  const max = d3.max(rows, (r) => r.days) || 1;
  const x = d3.scaleLinear().domain([0, max]).range([0, Math.max(20, width - lw - 36)]);
  s.append('g').selectAll('rect').data(rows).join('rect')
    .attr('x', lw).attr('y', (r, i) => i * row + 6).attr('height', row - 12).attr('width', (r) => Math.max(2, x(r.days)))
    .style('fill', 'var(--ink)');
  s.append('g').selectAll('text').data(rows).join('text')
    .attr('x', (r) => lw + x(r.days) + 6).attr('y', (r, i) => i * row + row * 0.62).style('fill', 'var(--ink)').text((r) => r.days);
  const tip = YF.tip(el);
  s.append('g').selectAll('rect').data(rows).join('rect').attr('x', 0).attr('y', (r, i) => i * row).attr('width', width).attr('height', row).style('fill', 'transparent')
    .on('pointermove', (event, r) => tip.show(event, r.region, [r.days + (r.days === 1 ? ' day' : ' days')].concat(r.say || [])))
    .on('pointerleave', () => tip.hide());
});

dash.draw('trips', (tbody) => {
  const d = dash.data('overnight_trips');
  tbody.replaceChildren();
  if (d.status !== 'ok') return;
  const rows = d.data.slice().sort((a, b) => (a.start < b.start ? 1 : -1));
  for (const r of rows) {
    const tr = tbody.insertRow();
    tr.dataset.key = r.start;
    const cells = [[r.year, 'yr'], [r.trip, ''], [r.where, ''], [r.nights, 'n num']];
    for (const [text, cls] of cells) {
      const td = tr.insertCell();
      td.textContent = text;
      if (cls) td.className = cls;
    }
  }
});

dash.draw('posted', (tbody) => {
  const d = dash.data('posted');
  tbody.replaceChildren();
  if (d.status !== 'ok') return;
  for (const r of d.data) {
    const tr = tbody.insertRow();
    tr.dataset.key = r.key;
    const a = tr.insertCell();
    a.textContent = r.label;
    const b = tr.insertCell();
    b.textContent = YF.format(r.posted, Number.isInteger(r.posted) ? 'int' : '1');
    b.className = 'n';
    const c = tr.insertCell();
    c.textContent = YF.format(r.recount, Number.isInteger(r.recount) ? 'int' : '1');
    c.className = 'n';
  }
});

dash.draw('recap', (el) => {
  const d = dash.data('recaps');
  const row = d.status === 'ok' && Array.isArray(d.data) ? YF.findRow(el, d.data) : null;
  el.textContent = row ? row.text : '';
});

document.querySelectorAll('.yf .copy-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    const d = dash.data('recaps');
    const row = d.status === 'ok' && Array.isArray(d.data) ? d.data.find((r) => r.year === btn.dataset.year) : null;
    if (!row) return;
    navigator.clipboard.writeText(row.text).then(() => {
      btn.querySelectorAll('.copy-idle').forEach((x) => { x.hidden = true; });
      btn.querySelectorAll('.copy-done').forEach((x) => { x.hidden = false; });
      setTimeout(() => {
        btn.querySelectorAll('.copy-idle').forEach((x) => { x.hidden = false; });
        btn.querySelectorAll('.copy-done').forEach((x) => { x.hidden = true; });
      }, 1800);
    }).catch(() => {});
  });
});
