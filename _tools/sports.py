#!/usr/bin/env python3
"""Adds the Skiing, Running, Hiking, Biking, Lifting, Books and Flights pages and the Activities / Content grouping to trackers/.

Run from anywhere, after trackers-drafts/_src/publish.py (which deletes and rewrites trackers/):
    python3 _tools/sports.py
Safe to run twice. Data: _tools/ski_2026.json, running_2026.json, hiking_2026.json and biking_2026.json (made from Strava recordings) plus the published
trackers/2026/activities/data.js (Slopes totals, ski dates and mountains since 2023).
"""
import datetime as dt, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, 'trackers')
HERE = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: open(os.path.join(*p), encoding='utf-8').read()
def wr(s, *p):
    os.makedirs(os.path.dirname(os.path.join(*p)), exist_ok=True)
    open(os.path.join(*p), 'w', encoding='utf-8').write(s)
def sub1(s, old, new):
    if new in s: return s
    assert s.count(old) == 1, (s.count(old), old[:80])
    return s.replace(old, new)

SKI = json.loads(rd(HERE, 'ski_2026.json'))
DAYS, ADD = SKI['days'], SKI['strava_added']
RUNS = json.loads(rd(HERE, 'running_2026.json'))
HIKES = json.loads(rd(HERE, 'hiking_2026.json'))
BIKE = json.loads(rd(HERE, 'biking_2026.json'))
RIDES = BIKE['rides']

# ---------- Activities page: add the four December days Slopes doesn't have yet ----------
src = rd(T, '2026/activities/data.js')
head, body = src.split('=', 1)
D = json.loads(body.strip().rstrip(';'))
cmp_ = {r['key']: r for r in D['compare']}
if cmp_['ski_runs']['p2026']:                       # still the Slopes-only totals
    for key, extra in (('ski_runs', ADD['runs']), ('ski_vert', ADD['vert']), ('ski_mi', ADD['miles']), ('ski_resorts', 0)):
        r = cmp_[key]
        r['y2026'] = round(r['y2026'] + extra, 1); r['p2026'] = False
        r['pct'] = round((r['y2026'] / r['y2025'] - 1) * 100)
    rec = next(r for r in D['recaps'] if r['year'] == '2026')
    t = rec['text']
    t = re.sub(r'- [\d,]+ Runs\*', '- %s Runs' % format(cmp_['ski_runs']['y2026'], ','), t)
    t = re.sub(r'- [\d.,]+ Miles\*', '- %s Miles' % cmp_['ski_mi']['y2026'], t)
    t = re.sub(r'- \d+k ft Vertical\*', '- %dk ft Vertical' % round(cmp_['ski_vert']['y2026'] / 1000), t)
    t = re.sub(r'\n+\* Leaves out December ski days[^\n]*', '', t)
    assert '*' not in t
    rec['text'] = t
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', T, '2026/activities/data.js')

# ---------- Activities page: add hikes recorded only on the Apple Watch ----------
for x in (h for h in HIKES if h.get('source') == 'Apple Watch'):
    day = next((c for c in D['calendar'] if c['date'] == x['date']), None)
    if day and 'Hiking' in day['what'].split(' · '): continue     # already counted
    assert day is None, 'that day has other sports: ' + x['date']
    D['calendar'].append(dict(date=x['date'], year='2026', family='Hiking', what='Hiking'))
    D['calendar'].sort(key=lambda c: c['date'])
    for key, n in (('activities', 1), ('active_days', 1), ('human_ft', x['ft']), ('hike_days', 1), ('hike_mi', x['miles']), ('hike_ft', x['ft'])):
        r = cmp_[key]
        r['y2026'] = round(r['y2026'] + n, 1) if key in ('hike_mi', 'hike_ft') else round(r['y2026'] + n)
        r['pct'] = round((r['y2026'] / r['y2025'] - 1) * 100)
    next(m for m in D['monthly'] if m['month'] == x['date'][5:7])['y2026'] += 1
    next(p for p in D['places'] if p['region'] == x['place'].split(', ')[-1])['days'] += 1
    at = dt.date.fromisoformat(x['date']).timetuple().tm_yday - 1
    D['sport']['Hiking'] = [round(v + x['seconds'] / 3600, 2) if i >= at else v for i, v in enumerate(D['sport']['Hiking'])]
    D['ridge'][at]['gain2026'] = round(D['ridge'][at]['gain2026'] + x['seconds'] / 3600, 1)
    for i in range(at, len(D['sport']['Hiking'])): D['ridge'][i]['y2026'] = round(sum(v[i] for v in D['sport'].values()), 1)
    h, c = D['headline'][0], cmp_['human_ft']
    h.update(human_2026=c['y2026'], human_pct=c['pct'], everests=round(c['y2026'] / 29032, 1), hours_2026=round(sum(v[-1] for v in D['sport'].values())))
    rec = next(r for r in D['recaps'] if r['year'] == '2026')
    t, n = re.subn(r'Total Activities: \d+', 'Total Activities: %d' % cmp_['activities']['y2026'], rec['text'])
    t, m = re.subn(r'- \d+ Hiking Days\n\t\t- [\d.,]+ miles\n\t\t- [\d,]+ ft', '- %d Hiking Days\n\t\t- %s miles\n\t\t- %s ft' % (
        cmp_['hike_days']['y2026'], cmp_['hike_mi']['y2026'], format(round(cmp_['hike_ft']['y2026']), ',')), t)
    assert n == m == 1
    rec['text'] = t
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', T, '2026/activities/data.js')
# ---------- Activities page: road and gravel as separate rows ----------
if 'gravel_days' not in cmp_:
    for unit, dec in (('days', 0), ('mi', 1)):
        both = cmp_['road_' + unit]
        g = dict(both, key='gravel_' + unit)
        for y in (2023, 2024, 2025, 2026):
            if y == 2026:
                L = [x for x in RIDES if x['kind'] == 'gravel']; R = [x for x in RIDES if x['kind'] == 'road']
                gv, rv = ((len({x['date'] for x in q}) if unit == 'days' else sum(x['miles'] for x in q)) for q in (L, R))
            else:
                gv, rv = (BIKE['past'].get(str(y), {}).get(k, {}).get('days' if unit == 'days' else 'miles', 0) for k in ('gravel', 'road'))
            if unit == 'mi': assert abs(gv + rv - both['y%d' % y]) < .11, (y, gv, rv, both)
            else: assert max(gv, rv) <= both['y%d' % y] <= gv + rv, (y, gv, rv, both)
            g['y%d' % y], both['y%d' % y] = (round(gv, 1), round(rv, 1)) if dec else (gv, rv)
        for q in (g, both): q['pct'] = round((q['y2026'] / q['y2025'] - 1) * 100)
        cmp_[g['key']] = g; D['compare'].insert(D['compare'].index(both), g)
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', T, '2026/activities/data.js')
TOTAL = '%d hours over %d activities' % (D['headline'][0]['hours_2026'], cmp_['activities']['y2026'])

p = rd(T, '2026/activities/index.html')
p = re.sub(r'\d+ hours over \d+ activities', TOTAL, p)
p = sub1(p, 'Running, hiking and biking come live from Strava for every year.', 'Running, hiking and biking come live from Strava for every year, plus one 2026 hike from my Apple Watch.')
p = sub1(p, '2026 leaves them out for the December days that only Strava recorded.',
         'Four December 2026 days are worked out from Strava instead.')
p = sub1(p, 'new days come from Strava instead, without ski runs or vertical.',
         'new days come from Strava instead. Ski runs and vertical for those days are worked out from its altitude recording.')
if 'row-gravel_days' not in p:
    rows = re.findall(r' *<div class="row" id="row-road_(?:days|mi)">.*\n', p)
    assert len(rows) == 2
    p = p.replace(''.join(rows), ''.join(q.replace('road_', 'gravel_').replace('Road and gravel', 'Gravel') for q in rows) + ''.join(q.replace('Road and gravel', 'Road') for q in rows))
p = sub1(p, 'whatever type Strava gave them.', 'whatever type Strava gave them. Rides with “gravel” in the name or Strava’s gravel type count as gravel, and the rest as road.')
wr(p, T, '2026/activities/index.html')

# ---------- Shared bar: two groups ----------
GROUPS = [[('activities', 'Activities'), ('climbing', 'Climbing'), ('skiing', 'Skiing'), ('running', 'Running'), ('hiking', 'Hiking'), ('biking', 'Biking'), ('lifting', 'Lifting')],
          [('#content', 'Content'), ('concerts', 'Concerts'), ('movies', 'Movies'), ('music', 'Music'), ('books', 'Books'), ('flights', 'Flights')]]
def bar(up, cur=None):
    out = ''
    for g in GROUPS:
        out += '<div class="tb__g">'
        for slug, name in g:
            href = up + 'trackers/' + (slug if slug[0] == '#' else '2026/%s/' % slug)
            out += '<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if slug == cur else '', name)
        out += '</div>'
    return out
def regroup(s, up, cur):
    return re.sub(r'(<div class="tb__r">).*?(<button type="button" id="theme")', lambda m: m[1] + bar(up, cur) + m[2], s, count=1, flags=re.S)
for slug in ('activities', 'climbing', 'concerts', 'movies', 'music'):
    f = '2026/%s/index.html' % slug
    wr(regroup(rd(T, f), '../../../', slug), T, f)

BAR_CSS = """
/* Activities and Content groups (_tools/sports.py) */
.tb__r{gap:34px}.tb__g{display:flex;gap:20px}
.tb__g a:first-child{color:var(--s-text)}
.tb__g+.tb__g{padding-left:34px;background:linear-gradient(var(--s-line),var(--s-line)) left center/1px 16px no-repeat}
@media(max-width:1420px){
  .tb{position:static;height:auto;flex-wrap:wrap;gap:0 18px;padding-top:16px;padding-bottom:6px}
  .tb__r{width:100%;flex-wrap:wrap;gap:0 34px;overflow:visible;margin-top:8px}
  .tb__r a{padding:10px 0 8px;letter-spacing:.09em}
  .tb #theme{position:absolute;top:10px;right:clamp(16px,4vw,64px)}
}
@media(max-width:720px){                            /* group name on the left, its pages wrap beside it */
  .tb__g,.tb__g+.tb__g{position:relative;width:100%;flex-wrap:wrap;gap:0 18px;padding-left:96px;background:none}
  .tb__g a:first-child{position:absolute;left:0;top:0}
}
"""
css = rd(T, 'assets/tracker.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + BAR_CSS, T, 'assets/tracker.css')

# ---------- Books and flights data ----------
BOOKS = json.loads(rd(HERE, 'books_2026.json'))
AIR = json.loads(rd(HERE, 'flights.json'))
FL = [dict(date=d, year=int(d[:4]), a=a, b=b, line=l, miles=m, hours=h) for d, a, b, l, m, h in AIR['flights']]
country = lambda k: AIR['airports'][k][1]
stars = lambda n: '<span class="st" role="img" aria-label="%d out of 5 stars">%s<i>%s</i></span>' % (n, '★' * n, '★' * (5 - n))
FKIND = {True: ('Within the United States', '--pin3'), False: ('International', '--pin1')}
fkind = lambda x: FKIND[country(x['a']) == country(x['b']) == 'United States']

# ---------- Year page ----------
AREA = {'Eldora': 0, 'Keystone': 1, 'Arapahoe Basin': 1, 'Copper': 1, 'Breckenridge': 1,
        'Vail': 2, 'Winter Park': 2, 'Steamboat': 2, 'Banff Sunshine': 3, 'Lake Louise': 3}
AREAS = [('Eldora', '--pin3'), ('Summit County', '--pin1'), ('Elsewhere in Colorado', '--pin4'), ('Banff', '--pin2')]
yday = lambda d: dt.date.fromisoformat(d).timetuple().tm_yday - 1
week = lambda d: min(yday(d) // 7, 51)               # 52 columns; Dec 31 joins the last one
def weekly(items, size):
    """Stacks each week's outings. Sets base and part as a share of the biggest week."""
    tot = {}
    for x in items: tot[week(x['date'])] = tot.get(week(x['date']), 0) + x[size]
    top, at = max(tot.values()), {}
    for x in items:
        w = week(x['date']); x['base'] = at.get(w, 0) / top; x['part'] = x[size] / top; at[w] = at.get(w, 0) + x[size]
def blocks(L):                                       # year page: (week, base, part, color)
    return ''.join('<rect x="%.1f" y="%.1f" width="20.1" height="%.1f" fill="var(%s)"/>' % (w * 1200 / 52, 110 - (b + n) * 110, max(n * 110 - 1, .8), c) for w, b, n, c in L)
def buttons(items, color, label):                    # sport page
    return ''.join('<button type="button" data-i="%d" style="left:%.3f%%;bottom:%.2f%%;height:%.2f%%;--c:var(%s)" title="%s" aria-label="%s"></button>' % (
        i, week(x['date']) / 52 * 100, x['base'] * 100, x['part'] * 100, color(x), html.escape(label(x)), html.escape(label(x))) for i, x in enumerate(items))
def svgrow(items, color): return blocks([(week(x['date']), x['base'], x['part'], color(x)) for x in items])
weekly(DAYS, 'runs')
rects = svgrow(DAYS, lambda d: AREAS[AREA[d['mountain']]][1])
key = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in AREAS) + '</div>'
runs, vert, miles, days, mtns = (cmp_[k]['y2026'] for k in ('ski_runs', 'ski_vert', 'ski_mi', 'ski_days', 'ski_resorts'))
assert days == len(DAYS) and mtns == len({d['mountain'] for d in DAYS})

# Running
KIND = {True: ('Trail', '--pin1'), False: ('Road, track and treadmill', '--pin3')}
rmiles, rft, rdays = sum(x['miles'] for x in RUNS), sum(x['ft'] for x in RUNS), len({x['date'] for x in RUNS})
for t, pre in ((True, 'trail'), (False, 'roadrun')):
    L = [x for x in RUNS if x['trail'] == t]
    assert len({x['date'] for x in L}) == cmp_[pre + '_days']['y2026'] and abs(sum(x['miles'] for x in L) - cmp_[pre + '_mi']['y2026']) < .06, pre
weekly(RUNS, 'miles')
rrects = svgrow(RUNS, lambda x: KIND[x['trail']][1])
rkey = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in KIND.values()) + '</div>'

# Hiking: block height is feet climbed
HKIND = {False: ('Day hike', '--pin2'), True: ('Overnight trip', '--pin4')}
hmiles, hft, hdays = sum(x['miles'] for x in HIKES), sum(x['ft'] for x in HIKES), len({x['date'] for x in HIKES})
assert hdays == cmp_['hike_days']['y2026'] and abs(hmiles - cmp_['hike_mi']['y2026']) < .06 and abs(hft - cmp_['hike_ft']['y2026']) < 1
TRIPS = [t for t in D['overnight_trips'] if t['year'] == '2026']
nights = sum(int(t['nights']) for t in TRIPS)
for t in TRIPS:
    t['days'] = [x for x in HIKES if x['trip'] == t['trip']]
    assert t['days'] and t['days'][0]['date'] == t['start'], t['trip']
assert nights == cmp_['nights']['y2026'] and {x['trip'] for x in HIKES} - {None} == {t['trip'] for t in TRIPS}
weekly(HIKES, 'ft')
hrects = svgrow(HIKES, lambda x: HKIND[bool(x['trip'])][1])
hkey = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in HKIND.values()) + '</div>'

# Biking: e-bike rides are left out (Ben asked for road, gravel and mountain)
BKIND = {'mountain': ('Mountain', '--pin2'), 'gravel': ('Gravel', '--pin4'), 'road': ('Road', '--pin3')}
for k, pre in (('mountain', 'mtb'), ('gravel', 'gravel'), ('road', 'road')):
    L = [x for x in RIDES if x['kind'] == k]
    assert len({x['date'] for x in L}) == cmp_[pre + '_days']['y2026'] and abs(sum(x['miles'] for x in L) - cmp_[pre + '_mi']['y2026']) < .06, k
bmiles, bdays = sum(x['miles'] for x in RIDES), len({x['date'] for x in RIDES})
weekly(RIDES, 'miles')
brects = svgrow(RIDES, lambda x: BKIND[x['kind']][1])
bkey = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in BKIND.values()) + '</div>'

# Lifting: one session a day, minutes from the running total of hours in the Activities data
LKIND = {'only': ('Only lifting', '--pin6'), 'climb': ('Also climbed', '--pin5'), 'other': ('Another sport', '--pin4')}
LIFTS, was = [], 0
what = {c['date']: c['what'].split(' · ') for c in D['calendar'] if c['year'] == '2026'}
for i, h in enumerate(D['sport']['Lifting']):
    if h > was:
        d = str(dt.date(2026, 1, 1) + dt.timedelta(i)); rest = [w for w in what[d] if w != 'Lifting']
        LIFTS.append(dict(date=d, min=round((h - was) * 60), kind='climb' if 'Climbing' in rest else 'other' if rest else 'only',
                          also='Also ' + ' and '.join(rest).lower() if rest else 'Only lifting'))
    was = h
assert [x['date'] for x in LIFTS] == [d for d, w in what.items() if 'Lifting' in w] and len(LIFTS) == cmp_['lift_days']['y2026']
weekly(LIFTS, 'min')
lrects = svgrow(LIFTS, lambda x: LKIND[x['kind']][1])
lkey = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in LKIND.values()) + '</div>'

# The climbing row comes from publish.py as thin daily bars; redraw it by week
def thicken(m):
    got = {}
    for x, h, c in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="5" height="([\d.]+)" fill="var\((--pin\d)\)"/>', m[0]):
        w = min(round(float(x) / 1200 * 365) // 7, 51); d = got.setdefault(w, {}); d[c] = d.get(c, 0) + float(h)
    top, L = max(sum(d.values()) for d in got.values()), []
    for w, d in got.items():
        b = 0
        for c in ('--pin2', '--pin3', '--pin1'):     # onsight, redpoint, fell or took
            if c in d: L.append((w, b / top, d[c] / top, c)); b += d[c]
        assert set(d) <= {'--pin1', '--pin2', '--pin3'}
    return blocks(L)

# Hours by sport, stacked, one point every three days (same drawing as publish.py)
SPORTS = [('Climbing', '--pin5'), ('Hiking', '--pin2'), ('Running', '--pin1'), ('Skiing', '--pin3'), ('Biking', '--pin4'), ('Lifting', '--pin6'), ('Other', '--s-faint')]

# Every day of the year, one cell each, Monday at the top (the Activities page's calendar, full width)
def calendar():
    got = {c['date']: c for c in D['calendar'] if c['year'] == '2026'}; pin = dict(SPORTS); out = ''
    first = dt.date(2026, 1, 1)
    for n in range(365):
        d = first + dt.timedelta(n); c = got.get(str(d))
        out += '<i%s%s></i>' % (' style="grid-row:%d%s"' % (first.weekday() + 1, ';--c:var(%s)' % pin[c['family']] if c else '') if n == 0 else
                                ' style="--c:var(%s)"' % pin[c['family']] if c else '', ' data-w="%s"' % c['what'].replace(' · ', ', ') if c else '')
    return len(got), out
CAL_JS = '''<script>(function(){var c=document.querySelector('.cal'),p=c.parentNode.querySelector('p'),was=p.textContent,k=[].slice.call(c.children);
c.addEventListener('pointerover',function(e){var i=k.indexOf(e.target);if(i<0)return;var d=new Date(2026,0,1+i);
p.textContent=d.toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'})+': '+(e.target.dataset.w||(i<LAST?'Rest day':'not added yet'))});
c.addEventListener('pointerleave',function(){p.textContent=was})})()</script>'''

YEAR_CSS = """
/* Activities and Content groups (_tools/sports.py) */
.cat{font:300 clamp(48px,7.5vw,92px)/1 var(--font-display);letter-spacing:-.01em;margin-top:clamp(64px,9vw,112px);scroll-margin-top:80px}
.cat+.mo{margin-top:28px}
.row{padding:22px 0 40px}.row header{margin-bottom:22px}
.row h3{font:300 clamp(28px,3.4vw,40px)/1 var(--font-display)}.row:hover h3{font-style:italic}
.cal{display:grid;grid-template-columns:repeat(53,1fr);grid-template-rows:repeat(7,auto);grid-auto-flow:column;gap:clamp(1px,.25vw,3px)}
.bk{display:grid;grid-template-columns:repeat(3,1fr);gap:28px 36px}.bk div{display:flex;gap:18px;align-items:flex-end}.bk img{flex:none;width:clamp(84px,9.5vw,120px);height:auto;display:block}
.bk b{display:block;font:300 clamp(21px,2.2vw,26px)/1.12 var(--font-display);color:var(--s-text);margin-bottom:4px}.bk span{font-size:13px;color:var(--s-dim)}.bk .st{display:block;margin-top:6px;font-size:14px;letter-spacing:.12em;color:var(--s-text)}.bk .st i{font-style:normal;color:var(--s-line)}
@media(max-width:640px){.bk{grid-template-columns:1fr}}
.cal i{aspect-ratio:1;background:var(--c,var(--s-soft))}.cal i:hover{background:var(--s-text)}
"""
css = rd(T, 'assets/year.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + YEAR_CSS, T, 'assets/year.css')

for f, up in (('index.html', '../'), ('2026/index.html', '../../')):
    s = regroup(rd(T, f), up, None)
    base = re.search(r'<a class="row" href="([^"]*)climbing/">', s)[1]
    s = re.sub(r'A year of [^"]*?, on one page', 'A year of climbing, skiing, running, hiking, biking, lifting, concerts, movies, music, books and flights, on one page', s)
    s = re.sub(r'content="Activities, climbing,[^"]*? across 2026"', 'content="Activities, climbing, skiing, running, hiking, biking, lifting, concerts, movies, music, books and flights across 2026"', s)
    s = re.sub(r'\w+ trackers, January to December\.', 'Twelve trackers, January to December.', s)
    if 'class="cat"' not in s:
        mo = re.search(r'<div class="mo".*?</div>\n', s, re.S)[0]
        s = s.replace(mo, '<h2 class="cat" id="activities">Activities</h2>\n' + mo, 1)
        s = re.sub(r'(<a class="row".*?<header>)<h2>(.*?)</h2>', r'\1<h3>\2</h3>', s)
        i = s.index('<a class="row" href="%sconcerts/">' % base)
        s = s[:i] + '<h2 class="cat" id="content">Content</h2>\n' + mo + s[i:]
    s = re.sub(r'<a class="row" href="[^"]*activities/">.*?</a>\n(?:<script>.*?</script>\n)?', '', s, flags=re.S)      # publish.py's all-sports graph, which Ben removed, and our calendar
    s = re.sub(r'<a class="row" href="[^"]*(?:skiing|running|hiking|biking|lifting|books|flights)/">.*?</a>\n', '', s, flags=re.S)
    n, cells = calendar()
    cal = ('<a class="row" href="%sactivities/"><header><h3>Every day out</h3><p>%d days with at least one activity</p></header>'
           '<div class="cal" role="img" aria-label="Every day of 2026, colored by the sport that took the most of it">%s</div><div class="key">%s</div></a>\n%s\n'
           % (base, n, cells, ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, k) for k, c in SPORTS), CAL_JS.replace('LAST', str(yday(D['headline'][0]['through']) + 1))))
    i = s.index('<a class="row" href="%sclimbing/">' % base); s = s[:i] + cal + s[i:]
    row = ('<a class="row" href="%sskiing/"><header><h3>Skiing</h3><p>%s runs over %s days at %s mountains</p></header>'
           '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg>%s</a>\n'
           % (base, runs, days, mtns, rects, key))
    row += ('<a class="row" href="%srunning/"><header><h3>Running</h3><p>%d miles, %d runs over %d days</p></header>'
            '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg>%s</a>\n'
            % (base, round(rmiles), len(RUNS), rdays, rrects, rkey))
    row += ('<a class="row" href="%shiking/"><header><h3>Hiking</h3><p>%s ft climbed, %d hikes over %d days, %d nights out</p></header>'
            '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg>%s</a>\n'
            % (base, format(round(hft), ','), len(HIKES), hdays, nights, hrects, hkey))
    row += ('<a class="row" href="%sbiking/"><header><h3>Biking</h3><p>%d miles, %d rides over %d days</p></header>'
            '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg>%s</a>\n'
            % (base, round(bmiles), len(RIDES), bdays, brects, bkey))
    row += ('<a class="row" href="%slifting/"><header><h3>Lifting</h3><p>%d hours over %d days</p></header>'
            '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg>%s</a>\n'
            % (base, round(D['sport']['Lifting'][-1]), len(LIFTS), lrects, lkey))
    climb = re.search(r'<a class="row" href="[^"]*climbing/">.*?</a>', s, re.S)[0]
    s = s.replace(climb, re.sub(r'(?:<rect x="[^"]*" y="[^"]*" width="5"[^>]*/>)+', thicken, climb))
    i = s.index('<h2 class="cat" id="content">')
    s = s[:i] + row + s[i:]
    F26 = [x for x in FL if x['year'] == 2026]; weekly(F26, 'miles')
    end = ('<a class="row" href="%sbooks/"><header><h3>Books</h3><p>%d books</p></header><div class="bk">%s</div></a>\n'
           % (base, len(BOOKS), ''.join('<div><img src="%s%s" alt="" width="480" height="725" loading="lazy"><p><b>%s</b><span>%s</span>%s</p></div>' % (up, x['cover'], html.escape(x['title']), html.escape(x['author']), stars(x['stars'])) for x in BOOKS)))
    end += ('<a class="row" href="%sflights/"><header><h3>Flights</h3><p>%d flights, %s miles</p></header>'
            '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg><div class="key">%s</div></a>\n'
            % (base, len(F26), format(sum(x['miles'] for x in F26), ','), svgrow(F26, lambda x: fkind(x)[1]), ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in FKIND.values())))
    i = s.index('</main>')
    wr(s[:i] + end + s[i:], T, f)

# ---------- Skiing page ----------
def page(slug, name, what, desc, body, data=None, js=None):
    code = '' if js is None else '<script>const DAYS=%s;</script>\n<script src="../../../trackers/assets/%s.js"></script>\n' % (data, js)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ben Sauberman — {name}, 2026</title>
  <meta name="description" content="{desc}" />
  <meta property="og:title" content="{name}, 2026 — Ben’s Trackers" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:image" content="https://bensauberman.com/images/og-trackers-{slug}.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="800" />
  <meta property="og:image:alt" content="Totals from my 2026 {what} log" />
  <meta property="og:url" content="https://bensauberman.com/trackers/2026/{slug}" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary_large_image" />
  <script>try{{document.documentElement.dataset.theme=localStorage.getItem('theme')==='dark'?'dark':'light'}}catch(e){{}}</script>
  <link rel="stylesheet" href="../../../trackers/assets/tracker.css" />
  <link rel="stylesheet" href="../../../trackers/assets/log.css" />
</head>
<body>
<nav class="tb" aria-label="Trackers"><div class="tb__l"><a class="tb__name" href="../../../">Ben Sauberman</a><a href="../../../trackers/">Trackers</a></div><div class="tb__r">{bar('../../../', slug)}<button type="button" id="theme" aria-label="Switch between light and dark"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></div></nav>
<main>
{body}
</main>
<script src="../../../trackers/assets/theme.js"></script>
{code}</body>
</html>
'''

fmt = lambda n: format(int(n + .5), ',')
# Maps come from _tools/maps.py. An outing's map is named sport-date-n, n counting the outings of that sport that day.
MAPS = json.loads(rd(HERE, 'maps_2026.json'))
MAP = ('<div id="map"><img><svg viewBox="0 0 1080 540" preserveAspectRatio="xMidYMid slice" aria-hidden="true"></svg><p></p>'
       '<small><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a></small></div>')
CREDIT = ' Maps are drawn from OpenStreetMap roads and trails, by way of Overture Maps, and from <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Terrain Tiles</a>. '
def mapped(sport, log, color):                       # per outing: what map.js needs, plus lowest and highest feet
    seen, out = {}, []
    for x in log:
        n = seen[x['date']] = seen.get(x['date'], 0) + 1
        k = '%s-%s-%d' % (sport, x['date'], n); m = MAPS.get(k); r = {}
        if m:
            assert os.path.exists(os.path.join(ROOT, 'images/trackers/maps', k + '.webp')), k
            r = dict(k=k, g=m['d'], c1=color(x)); r.update(dict(u=m['up']) if m.get('up') else {})
        elif x.get('place') == 'Indoors': r = dict(w='Indoors, so no map')
        elif x.get('place') == 'New Jersey': r = dict(w='No map for New Jersey')
        e = sum(x['ft'], []) if sport == 'ski' else x['elev']
        if e: r['e'] = [min(e), max(e)]
        out.append(r)
    unused = [k for k in MAPS if k.startswith(sport) and k not in {r.get('k') for r in out}]
    assert not unused, unused
    return out
nice = lambda d: '{0:%B} {0.day}'.format(dt.date.fromisoformat(d))
fast, cold, most = max(DAYS, key=lambda d: d['mph']), min(DAYS, key=lambda d: d['feels']), max(DAYS, key=lambda d: d['runs'])
big = next(b for b in D['best'] if b['what'] == 'Biggest ski day')
hours = D['sport']['Skiing'][-1]                        # same figure as the year page

seasons = {}
for c in D['calendar']:
    if 'Skiing' in c['what'].split(' · '):
        d = dt.date.fromisoformat(c['date']); y = d.year if d.month >= 9 else d.year - 1
        seasons.setdefault(y, []).append(d)
SPAN = 273                                          # Oct 1 to Jun 30
def season(y):
    ds = sorted(seasons[y])
    assert ds[0] >= dt.date(y, 10, 1) and (ds[-1] - dt.date(y, 10, 1)).days < SPAN, ds
    ticks = ''.join('<i style="left:%.2f%%" title="%s"></i>' % ((d - dt.date(y, 10, 1)).days / SPAN * 100, '{0:%B} {0.day}, {0.year}'.format(d)) for d in ds)
    note = ' so far' if y == max(seasons) else ' from January' if y == min(seasons) else ''
    return '<div class="sn"><span>%d–%02d</span><div>%s</div><b>%d<small>%s</small></b></div>' % (y, (y + 1) % 100, ticks, len(ds), note)

rs = sorted(D['resorts'], key=lambda r: (-r['y2026'], -r['total']))
mx = max(r['total'] for r in rs)
mountains = ''.join('<div class="mt"><span>%s</span><div><i style="width:%.2f%%"></i><i class="was" style="width:%.2f%%"></i></div><b>%s</b><em>%d</em></div>' % (
    html.escape(r['resort']), r['y2026'] / mx * 100, (r['total'] - r['y2026']) / mx * 100, r['y2026'] or '–', r['total']) for r in rs)

def yr(label, key, f=fmt):
    r = cmp_[key]
    return '<tr><th scope="row">%s</th>%s</tr>' % (label, ''.join('<td%s>%s%s</td>' % (' class="on"' if y == 2026 else '', f(r['y%d' % y]), '*' if r['p%d' % y] else '') for y in (2026, 2025, 2024, 2023)))
table = ''.join([yr('Days', 'ski_days'), yr('Runs', 'ski_runs'), yr('Vertical feet', 'ski_vert'), yr('Miles', 'ski_mi'), yr('Mountains', 'ski_resorts')])

best = ''.join('<div><p>%s</p><b>%s<small>%s</small></b><span>%s<br>%s</span></div>' % x for x in [
    ('Most runs', most['runs'], '', most['mountain'], nice(most['date'])),
    ('Most vertical', fmt(big['value']), ' ft', big['name'], nice(big['date'])),
    ('Fastest', '%.1f' % fast['mph'], ' mph', fast['mountain'], nice(fast['date'])),
    ('Coldest', '−%d' % round(-cold['feels']), '°F', cold['mountain'] + ', with wind', nice(cold['date']))])
bars = buttons(DAYS, lambda d: AREAS[AREA[d['mountain']]][1], lambda d: '%s, %s, %d runs' % (d['mountain'], nice(d['date']), d['runs']))
months = ''.join('<span>%s</span>' % m for m in 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())
smonths = ''.join('<span style="left:%.2f%%">%s</span>' % (o / SPAN * 100, m) for o, m in ((0, 'Oct'), (31, 'Nov'), (61, 'Dec'), (92, 'Jan'), (123, 'Feb'), (151, 'Mar'), (182, 'Apr'), (212, 'May'), (243, 'Jun')))
js = json.dumps([dict(d=x['date'], m=x['mountain'], r=x['runs'], s=x['seconds'], v=x['mph'], **g) for x, g in zip(DAYS, mapped('ski', DAYS, lambda d: AREAS[AREA[d['mountain']]][1]))], separators=(',', ':'))
counted = sum(d['runs'] for d in DAYS)
desc = '%s runs over %s days at %s mountains in 2026, day by day.' % (runs, days, mtns)

body = f'''<h1>Snow log</h1>
<div class="tot">
  <div><p>Runs</p><b>{runs}</b><span>{days} days on snow</span></div>
  <div><p>Vertical feet</p><b>{fmt(vert)}</b><span>≈ {vert / 29032:.1f} Everests, all downhill</span></div>
  <div><p>Miles</p><b>{fmt(miles)}</b><span>{fmt(hours)} hours out, lifts included</span></div>
  <div><p>Mountains</p><b>{mtns}</b><span>8 in Colorado, 2 in Banff</span></div>
</div>

<section id="day" aria-label="One ski day at a time">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  {MAP}
  <div class="ax"><span id="dHi"></span><span><i></i>Run<i class="lift"></i>Lift</span></div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous ski day">‹</button><input type="range" id="range" min="0" max="{len(DAYS) - 1}" value="{len(DAYS) - 1}" aria-label="Ski day"><button type="button" id="next" aria-label="Next ski day">›</button><span id="pos"></span></div>
</section>

<section>
  <h2>Days on snow</h2>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {key}
  <p class="note">Each column is a week and each block is a day. The taller the block, the more runs. Select one to see it above.</p>
</section>

<section>
  <h2>Biggest days</h2>
  <div class="best">{best}</div>
</section>

<section>
  <h2>Mountains</h2>
  <div class="mt hd"><span></span><div></div><b>2026</b><em>Since 2023</em></div>
  {mountains}
  <p class="note">Days at each mountain. Each bar starts with its 2026 days. Early 2023 days have no mountain recorded, so they’re left out.</p>
</section>

<section>
  <h2>Season by season</h2>
  <div class="snm" aria-hidden="true">{smonths}</div>
  {''.join(season(y) for y in sorted(seasons, reverse=True))}
</section>

<section>
  <h2>Year by year</h2>
  <div class="tw"><table><thead><tr><td></td><th scope="col">2026</th><th scope="col">2025</th><th scope="col">2024</th><th scope="col">2023</th></tr></thead><tbody>{table}</tbody></table></div>
  <p class="note">* 2023 counts only from March 5, when I started using Slopes.</p>
</section>

<p class="note src">Totals come from Slopes, plus four December days worked out from Strava. The daily maps, run counts and speeds come from Strava’s GPS, so the days add up to {counted} runs instead of {runs}.{CREDIT}</p>'''
wr(page('skiing', 'Skiing', 'ski', desc, body, js, 'skiing'), T, '2026/skiing/index.html')
wr(rd(HERE, 'log.css'), T, 'assets/log.css')
wr(rd(HERE, 'room.js') + rd(HERE, 'map.js') + rd(HERE, 'skiing.js'), T, 'assets/skiing.js')
wr(rd(HERE, 'lifting.js'), T, 'assets/lifting.js')
print('skiing: %s runs, %s ft, %s mi, %s days; daily bars add up to %s runs' % (runs, fmt(vert), miles, days, counted))

# ---------- Running page ----------
hrs = sum(x['seconds'] for x in RUNS) / 3600
pace = lambda x: '%d:%02d' % divmod(round(x['seconds'] / x['miles']), 60)
where = lambda x: '%s<br>%s' % (html.escape(x['name']), nice(x['date']))
trail = [x for x in RUNS if x['trail']]
longest, steep = max(RUNS, key=lambda x: x['miles']), max(RUNS, key=lambda x: x['ft'])
mile, quick = min(RUNS, key=lambda x: x['seconds'] / x['miles']), min(trail, key=lambda x: x['seconds'] / x['miles'])
best = ''.join('<div><p>%s</p><b>%s<small>%s</small></b><span>%s</span></div>' % x for x in [
    ('Longest', '%.1f' % longest['miles'], ' mi', where(longest)),
    ('Most climbing', fmt(steep['ft']), ' ft', where(steep)),
    ('Fastest mile', pace(mile), ' /mi', where(mile)),
    ('Fastest trail run', pace(quick), ' /mi', where(quick))])
bars = buttons(RUNS, lambda x: KIND[x['trail']][1], lambda x: '%s, %s, %.1f miles' % (x['name'], nice(x['date']), x['miles']))
MX, MY = 21, 4500
dots = ''.join('<i data-i="%d" style="left:%.2f%%;bottom:%.2f%%;--c:var(%s)" title="%s, %s: %.1f mi, %s ft"></i>' % (
    i, x['miles'] / MX * 100, x['ft'] / MY * 100, KIND[x['trail']][1], html.escape(x['name']), nice(x['date']), x['miles'], fmt(x['ft'])) for i, x in enumerate(RUNS))
grid = ''.join('<span class="gy" style="bottom:%.2f%%">%s</span>' % (y / MY * 100, fmt(y) + (' ft' if y == 4000 else '')) for y in range(1000, MY, 1000)) \
     + ''.join('<span class="gx" style="left:%.2f%%">%d%s</span>' % (m / MX * 100, m, ' mi' if m == 20 else '') for m in (0, 5, 10, 15, 20))
bym = [[sum(x['miles'] for x in RUNS if int(x['date'][5:7]) == m and x['trail'] == t) for t in (True, False)] for m in range(1, 13)]
mtop = max(map(sum, bym))
mcols = ''.join('<div><b>%d</b><i style="height:%.1f%%;background:var(--pin3)"></i><i style="height:%.1f%%;background:var(--pin1)"></i></div>' % (
    round(a + b), b / mtop * 100, a / mtop * 100) for a, b in bym)
TRAILS = [('Mesa Trail', r'(?<!Marshall )Mesa'), ('Boulder Valley Ranch', 'Boulder Valley Ranch'), ('North Sky', 'North Sky'), ('Boulder Creek and Canyon', r'(?<!South )Boulder (?:Creek|Canyon)'),
          ('Chapman', 'Chapman'), ('Eagle', 'Eagle'), ('Left Hand', 'Left Hand'), ('Bluestem', 'Bluestem'), ('Lions Lair', 'Lions Lair'), ('Tenderfoot', 'Tenderfoot'),
          ('Sage', 'Sage'), ('Doudy Draw', 'Doudy Draw'), ('Switzerland Trail', 'Switzerland')]
cnt = sorted(((sum(bool(re.search(p, x['name'])) for x in RUNS), -i, n) for i, (n, p) in enumerate(TRAILS)), reverse=True)
cnt = [(c, n) for c, _, n in cnt if c >= 3]
trails = ''.join('<div class="mt one"><span>%s</span><div><i style="width:%.2f%%"></i></div><b>%d</b></div>' % (n, c / cnt[0][0] * 100, c) for c, n in cnt)
one = lambda n: '%.1f' % n
table = ''.join([yr('Trail days', 'trail_days'), yr('Trail miles', 'trail_mi', one), yr('Trail climbing, ft', 'trail_ft'), yr('Road days', 'roadrun_days'), yr('Road miles', 'roadrun_mi', one)])
regions = {x['place'].split(', ')[-1] for x in RUNS} - {'Indoors'}
countries = regions & {'South Korea', 'Argentina'}
desc = '%d miles over %d runs in 2026, run by run.' % (round(rmiles), len(RUNS))
body = f'''<h1>Run log</h1>
<div class="tot">
  <div><p>Miles</p><b>{fmt(rmiles)}</b><span>{fmt(sum(x['miles'] for x in trail))} of them on trails</span></div>
  <div><p>Runs</p><b>{len(RUNS)}</b><span>{rdays} days, {len(regions - countries)} states, {len(countries) + 1} countries</span></div>
  <div><p>Feet climbed</p><b>{fmt(rft)}</b><span>≈ {rft / 29032:.1f} Everests</span></div>
  <div><p>Hours</p><b>{fmt(hrs)}</b><span>{pace(dict(seconds=hrs * 3600, miles=rmiles))} a mile on average</span></div>
</div>

<section id="day" aria-label="One run at a time">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  {MAP}
  <div class="ax"><span id="dHi"></span><span id="dPl"></span></div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous run">‹</button><input type="range" id="range" min="0" max="{len(RUNS) - 1}" value="{len(RUNS) - 1}" aria-label="Run"><button type="button" id="next" aria-label="Next run">›</button><span id="pos"></span></div>
</section>

<section>
  <h2>Every run</h2>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {rkey}
  <p class="note">Each column is a week and each block is a run. The taller the block, the more miles. Select one to see it above.</p>
</section>

<section>
  <h2>Biggest runs</h2>
  <div class="best">{best}</div>
</section>

<section>
  <h2>Distance and climbing</h2>
  <div class="sc" role="img" aria-label="Every run by miles and feet climbed. Most are 4 to 8 miles with under 1,500 feet of climbing.">{grid}{dots}</div>
  {rkey}
</section>

<section>
  <h2>Miles each month</h2>
  <div class="cols">{mcols}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {rkey}
</section>

<section>
  <h2>Most-run trails</h2>
  {trails}
  <p class="note">Counted from the name I gave each run, so a run over several trails counts for each one it names.</p>
</section>

<section>
  <h2>Year by year</h2>
  <div class="tw"><table><thead><tr><td></td><th scope="col">2026</th><th scope="col">2025</th><th scope="col">2024</th><th scope="col">2023</th></tr></thead><tbody>{table}</tbody></table></div>
  <p class="note">2023 starts in April, when I started using Strava.</p>
</section>

<p class="note src">Everything here comes from Strava. Paces use moving time.{CREDIT}Runs that start or end near home are cut short on the map.</p>'''
rjs = json.dumps([dict(d=x['date'], n=x['name'], p=x['place'], m=x['miles'], f=round(x['ft']), t=pace(x) + ' /mi', **g) for x, g in zip(RUNS, mapped('run', RUNS, lambda x: KIND[x['trail']][1]))], ensure_ascii=False, separators=(',', ':'))
wr(page('running', 'Running', 'running', desc, body, rjs, 'route'), T, '2026/running/index.html')
wr(rd(HERE, 'room.js') + rd(HERE, 'map.js') + rd(HERE, 'route.js'), T, 'assets/route.js')
print('running: %d runs, %.1f mi, %s ft, %.1f h' % (len(RUNS), rmiles, fmt(rft), hrs))

# ---------- Hiking page ----------
hrs = sum(x['seconds'] for x in HIKES) / 3600
for x in HIKES: x['hi'] = max(x['elev'] or [0])
flat = [x['name'] for x in HIKES if not x['elev']]
longest, steep, high = (max(HIKES, key=lambda x: x[k]) for k in ('miles', 'ft', 'hi'))
grade = max((x for x in HIKES if x['miles'] >= 3), key=lambda x: x['ft'] / x['miles'])
best = ''.join('<div><p>%s</p><b>%s<small>%s</small></b><span>%s</span></div>' % x for x in [
    ('Highest', fmt(high['hi']), ' ft', where(high)),
    ('Most climbing', fmt(steep['ft']), ' ft', where(steep)),
    ('Longest', '%.1f' % longest['miles'], ' mi', where(longest)),
    ('Steepest', fmt(grade['ft'] / grade['miles']), ' ft/mi', where(grade))])
bars = buttons(HIKES, lambda x: HKIND[bool(x['trip'])][1], lambda x: '%s, %s, %s feet climbed' % (x['name'], nice(x['date']), fmt(x['ft'])))

# Overnight trips, every day joined end to end, all at one scale
long_, tall = max(sum(x['miles'] for x in t['days']) for t in TRIPS), 0
for t in TRIPS:
    e = [f for x in t['days'] for f in x['elev']]; t['lo'], t['hi'] = min(e), max(e); tall = max(tall, t['hi'] - t['lo'])
def trip(t):
    at, svg, cut = 0, '', ''
    H = round((t['hi'] - t['lo']) / tall * 150 + 6)
    total = sum(x['miles'] for x in t['days'])
    for n, x in enumerate(t['days']):
        pts = 'L'.join('%.1f %.1f' % ((at + x['miles'] * j / (len(x['elev']) - 1)) / total * 1000, H - 2 - (f - t['lo']) / tall * 150) for j, f in enumerate(x['elev']))
        x0, x1 = at / total * 1000, (at + x['miles']) / total * 1000
        svg += '<path class="fill%s" d="M%.1f %dL%sL%.1f %dZ"/><path d="M%s"/>' % (' alt' if n % 2 else '', x0, H, pts, x1, H, pts)
        at += x['miles']
    links = list(dict.fromkeys(x['photos'] for x in t['days'] if x['photos']))
    a, b = (dt.date.fromisoformat(t['days'][k]['date']) for k in (0, -1))
    when = '{0:%B} {0.day} to {1}'.format(a, b.day if a.month == b.month else '{0:%B} {0.day}'.format(b))
    pics = ''.join('<a href="../../../%s/"><img src="../../../%s" alt="Photos from %s" width="400" height="600" loading="lazy"></a>' % (c, COVER[c][1], html.escape(COVER[c][0])) for c in links)
    return ('<div class="trip"><div class="ti"><h3>%s</h3><p>%s · %s · %s night%s</p>'
            '<svg viewBox="0 0 1000 %d" preserveAspectRatio="none" style="width:%.1f%%;height:%dpx" role="img" aria-label="Elevation over %d days, %s to %s feet">%s</svg>'
            '<p>%.1f miles, %s ft climbed, high point %s ft</p></div><div class="pics">%s</div></div>') % (
        html.escape(t['trip']), html.escape(t['where']), when, t['nights'], '' if t['nights'] == '1' else 's', H, total / long_ * 100, H,
        len(t['days']), fmt(t['lo']), fmt(t['hi']), svg, total, fmt(sum(x['ft'] for x in t['days'])), fmt(t['hi']), pics)
COVER = {}
for l in rd(ROOT, 'site-config.js').splitlines():
    f = {k: a or b for k, a, b in re.findall(r"""(\w+):\s*(?:'([^']*)'|"([^"]*)")""", l)}
    if 'cover' in f: COVER[f['id']] = (f['shortLabel'], f['cover'])
assert all(x['photos'] in COVER for x in HIKES if x['photos'])
trips = ''.join(map(trip, TRIPS))

MX, MY = 15, 6000
dots = ''.join('<i data-i="%d" style="left:%.2f%%;bottom:%.2f%%;--c:var(%s)" title="%s, %s: %.1f mi, %s ft"></i>' % (
    i, x['miles'] / MX * 100, x['ft'] / MY * 100, HKIND[bool(x['trip'])][1], html.escape(x['name']), nice(x['date']), x['miles'], fmt(x['ft'])) for i, x in enumerate(HIKES))
grid = ''.join('<span class="gy" style="bottom:%.2f%%">%s</span>' % (y / MY * 100, fmt(y) + (' ft' if y == 5000 else '')) for y in range(1000, MY, 1000)) \
     + ''.join('<span class="gx" style="left:%.2f%%">%d%s</span>' % (m / MX * 100, m, ' mi' if m == 12 else '') for m in (0, 3, 6, 9, 12))
bym = [[sum(x['miles'] for x in HIKES if int(x['date'][5:7]) == m and bool(x['trip']) == t) for t in (False, True)] for m in range(1, 13)]
mtop = max(map(sum, bym))
mcols = ''.join('<div><b>%s</b><i style="height:%.1f%%;background:var(--pin4)"></i><i style="height:%.1f%%;background:var(--pin2)"></i></div>' % (
    round(a + b) or '–', b / mtop * 100, a / mtop * 100) for a, b in bym)
peaks = list({x['trip'] or x['name']: x for x in sorted(HIKES, key=lambda x: x['hi'])}.items())   # one per trip
peaks = sorted(peaks, key=lambda p: -p[1]['hi'])[:10]
highs = ''.join('<div class="mt one wide"><span>%s</span><div><i style="width:%.2f%%"></i></div><b>%s</b></div>' % (html.escape(n), x['hi'] / peaks[0][1]['hi'] * 100, fmt(x['hi'])) for n, x in peaks)
table = ''.join([yr('Days', 'hike_days'), yr('Miles', 'hike_mi', one), yr('Feet climbed', 'hike_ft'), yr('Nights out', 'nights')])
regions = {x['place'].split(', ')[-1] for x in HIKES}
abroad = regions & {'Canada', 'Slovenia', 'South Korea', 'Argentina'}
desc = '%d hikes, %s feet climbed and %d nights out in 2026, hike by hike.' % (len(HIKES), fmt(hft), nights)
body = f'''<h1>Hike log</h1>
<div class="tot">
  <div><p>Feet climbed</p><b>{fmt(hft)}</b><span>≈ {hft / 29032:.1f} Everests</span></div>
  <div><p>Miles</p><b>{fmt(hmiles)}</b><span>{fmt(hrs)} hours moving</span></div>
  <div><p>Hikes</p><b>{len(HIKES)}</b><span>{hdays} days, {len(regions - abroad)} states, {len(abroad) + 1} countries</span></div>
  <div><p>Nights out</p><b>{nights}</b><span>{len(TRIPS)} backpacking and hut trips</span></div>
</div>

<section id="day" aria-label="One hike at a time">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  {MAP}
  <div class="ax"><span id="dHi"></span><span id="dPl"></span></div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous hike">‹</button><input type="range" id="range" min="0" max="{len(HIKES) - 1}" value="{len(HIKES) - 1}" aria-label="Hike"><button type="button" id="next" aria-label="Next hike">›</button><span id="pos"></span></div>
  <p class="ph"><a id="dPh" href="../../../">See the photos</a></p>
</section>

<section>
  <h2>Every hike</h2>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {hkey}
  <p class="note">Each column is a week and each block is a hike. The taller the block, the more climbing. Select one to see it above.</p>
</section>

<section>
  <h2>Nights out</h2>
  {trips}
  <p class="note">Shading changes with each day. All six trips are drawn to the same scale. Select a photo to see the collection.</p>
</section>

<section>
  <h2>Biggest hikes</h2>
  <div class="best">{best}</div>
</section>

<section>
  <h2>Highest points</h2>
  {highs}
  <p class="note">Feet above sea level, from the GPS recording. Overnight trips count once. {' and '.join(flat)} has no elevation profile, so it isn’t ranked.</p>
</section>

<section>
  <h2>Distance and climbing</h2>
  <div class="sc" role="img" aria-label="Every hike by miles and feet climbed.">{grid}{dots}</div>
  {hkey}
</section>

<section>
  <h2>Miles each month</h2>
  <div class="cols">{mcols}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {hkey}
</section>

<section>
  <h2>Year by year</h2>
  <div class="tw"><table><thead><tr><td></td><th scope="col">2026</th><th scope="col">2025</th><th scope="col">2024</th><th scope="col">2023</th></tr></thead><tbody>{table}</tbody></table></div>
  <p class="note">2023 starts in April, when I started using Strava.</p>
</section>

<p class="note src">Hikes come from Strava, except Chihuahua Lake, which comes from my Apple Watch. Nights out come from my own trip list. Steepest only counts hikes of 3 miles or more.{CREDIT}</p>'''
def dur(s):
    h, m = divmod(round(s / 60), 60)
    return ('%d h %d min' % (h, m) if h else '%d min' % m) + ' moving'
hjs = json.dumps([dict(d=x['date'], n=x['name'], p=x['place'], c=x['photos'], m=x['miles'], f=round(x['ft']), t=dur(x['seconds']), **g) for x, g in zip(HIKES, mapped('hike', HIKES, lambda x: HKIND[bool(x['trip'])][1]))], ensure_ascii=False, separators=(',', ':'))
wr(page('hiking', 'Hiking', 'hiking', desc, body, hjs, 'route'), T, '2026/hiking/index.html')
print('hiking: %d hikes, %.1f mi, %s ft, %.1f h, %d nights' % (len(HIKES), hmiles, fmt(hft), hrs, nights))

# ---------- Biking page ----------
hrs, bft = sum(x['seconds'] for x in RIDES) / 3600, sum(x['ft'] for x in RIDES)
for x in RIDES: x['hi'] = max(x['elev'])
longest, steep, high, fast = (max(RIDES, key=lambda x: x[k]) for k in ('miles', 'ft', 'hi', 'mph'))
best = ''.join('<div><p>%s</p><b>%s<small>%s</small></b><span>%s</span></div>' % x for x in [
    ('Longest', '%.1f' % longest['miles'], ' mi', where(longest)),
    ('Most climbing', fmt(steep['ft']), ' ft', where(steep)),
    ('Highest', fmt(high['hi']), ' ft', where(high)),
    ('Top speed', '%.1f' % fast['mph'], ' mph', where(fast))])
bars = buttons(RIDES, lambda x: BKIND[x['kind']][1], lambda x: '%s, %s, %.1f miles' % (x['name'], nice(x['date']), x['miles']))
def kindcol(k):
    L = [x for x in RIDES if x['kind'] == k]; m, h = sum(x['miles'] for x in L), sum(x['seconds'] for x in L) / 3600
    far = max(L, key=lambda x: x['miles'])
    rows = [('Rides', len(L)), ('Feet climbed', fmt(sum(x['ft'] for x in L))), ('Hours', '%.1f' % h), ('Average speed', '%.1f mph' % (m / h)), ('Longest', '%.1f mi' % far['miles'])]
    return '<div><p><i style="background:var(%s)"></i>%s</p><b>%.0f<small> mi</small></b><dl>%s</dl></div>' % (BKIND[k][1], BKIND[k][0], m, ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % r for r in rows))
kinds = ''.join(map(kindcol, BKIND))
MX, MY = 26, 1600
dots = ''.join('<i data-i="%d" style="left:%.2f%%;bottom:%.2f%%;--c:var(%s)" title="%s, %s: %.1f mi, %s ft"></i>' % (
    i, x['miles'] / MX * 100, x['ft'] / MY * 100, BKIND[x['kind']][1], html.escape(x['name']), nice(x['date']), x['miles'], fmt(x['ft'])) for i, x in enumerate(RIDES))
grid = ''.join('<span class="gy" style="bottom:%.2f%%">%s</span>' % (y / MY * 100, fmt(y) + (' ft' if y == 1500 else '')) for y in (500, 1000, 1500)) \
     + ''.join('<span class="gx" style="left:%.2f%%">%d%s</span>' % (m / MX * 100, m, ' mi' if m == 25 else '') for m in (0, 5, 10, 15, 20, 25))
table = ''.join(yr(n + ' ' + w, pre + u, *f) for n, pre in (('Mountain', 'mtb'), ('Gravel', 'gravel'), ('Road', 'road'), ('E-bike', 'ebike')) for w, u, f in (('days', '_days', ()), ('miles', '_mi', (one,))))
regions = {x['place'].split(', ')[-1] for x in RIDES}
assert regions == {'Colorado', 'Utah', 'Argentina'}
desc = '%d miles of road, gravel and mountain biking over %d rides in 2026.' % (round(bmiles), len(RIDES))
eb, em = cmp_['ebike_days']['y2026'], cmp_['ebike_mi']['y2026']
body = f'''<h1>Ride log</h1>
<div class="tot">
  <div><p>Miles</p><b>{fmt(bmiles)}</b><span>Road, gravel and mountain</span></div>
  <div><p>Rides</p><b>{len(RIDES)}</b><span>{bdays} days, 2 states, 2 countries</span></div>
  <div><p>Feet climbed</p><b>{fmt(bft)}</b><span>Chairlifts not counted</span></div>
  <div><p>Hours</p><b>{fmt(hrs)}</b><span>{bmiles / hrs:.1f} mph on average</span></div>
</div>

<section id="day" aria-label="One ride at a time">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  {MAP}
  <div class="ax"><span id="dHi"></span><span id="dPl"></span></div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous ride">‹</button><input type="range" id="range" min="0" max="{len(RIDES) - 1}" value="{len(RIDES) - 1}" aria-label="Ride"><button type="button" id="next" aria-label="Next ride">›</button><span id="pos"></span></div>
  <p class="ph"><a id="dPh" href="../../../">See the photos</a></p>
</section>

<section>
  <h2>Mountain, gravel, road</h2>
  <div class="kinds">{kinds}</div>
</section>

<section>
  <h2>Every ride</h2>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {bkey}
  <p class="note">Each column is a week and each block is a ride. The taller the block, the more miles. Select one to see it above.</p>
</section>

<section>
  <h2>Biggest rides</h2>
  <div class="best">{best}</div>
</section>

<section>
  <h2>Distance and climbing</h2>
  <div class="sc" role="img" aria-label="Every ride by miles and feet climbed.">{grid}{dots}</div>
  {bkey}
</section>

<section>
  <h2>Year by year</h2>
  <div class="tw"><table><thead><tr><td></td><th scope="col">2026</th><th scope="col">2025</th><th scope="col">2024</th><th scope="col">2023</th></tr></thead><tbody>{table}</tbody></table></div>
  <p class="note">2023 starts in April, when I started using Strava.</p>
</section>

<p class="note src">Rides come from Strava. My {eb} e-bike days and {fmt(em)} e-bike miles in 2026 are only in the year-by-year table.{CREDIT}Rides that start or end near home are cut short on the map.</p>'''
bjs = json.dumps([dict(d=x['date'], n=x['name'], p=x['place'], c=x['photos'], m=x['miles'], f=round(x['ft']), t='%.1f mph' % (x['miles'] / x['seconds'] * 3600) + '  ·  ' + BKIND[x['kind']][0], **g) for x, g in zip(RIDES, mapped('ride', RIDES, lambda x: BKIND[x['kind']][1]))], ensure_ascii=False, separators=(',', ':'))
wr(page('biking', 'Biking', 'biking', desc, body, bjs, 'route'), T, '2026/biking/index.html')
print('biking: %d rides, %.1f mi, %s ft, %.1f h' % (len(RIDES), bmiles, fmt(bft), hrs))

# ---------- Lifting page ----------
lmin, lh = sum(x['min'] for x in LIFTS), D['sport']['Lifting'][-1]
def liftcol(k):
    L = [x for x in LIFTS if x['kind'] == k]; m = sum(x['min'] for x in L)
    rows = [('Hours', '%.1f' % (m / 60)), ('Average session', '%d min' % round(m / len(L))), ('Longest', '%d min' % max(x['min'] for x in L))]
    return '<div><p><i style="background:var(%s)"></i>%s</p><b>%d<small> days</small></b><dl>%s</dl></div>' % (LKIND[k][1], LKIND[k][0], len(L), ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % r for r in rows))
kinds = ''.join(map(liftcol, LKIND))
bars = buttons(LIFTS, lambda x: LKIND[x['kind']][1], lambda x: '%s, %d minutes' % (nice(x['date']), x['min']))
long_ = max(LIFTS, key=lambda x: x['min'])
MON = 'January February March April May June July August September October November December'.split()
permon = [sum(int(x['date'][5:7]) == m + 1 for x in LIFTS) for m in range(12)]
gaps = [(dt.date.fromisoformat(b['date']) - dt.date.fromisoformat(a['date'])).days - 1 for a, b in zip(LIFTS, LIFTS[1:])]
gi = gaps.index(max(gaps))
perweek = {}
for x in LIFTS: k = str(dt.date(2026, 1, 1) + dt.timedelta(week(x['date']) * 7)); perweek[k] = perweek.get(k, 0) + 1
wk = max(perweek, key=perweek.get)
tie = lambda L: ', '.join(L[:-1]) + (' and ' if len(L) > 1 else '') + L[-1]
best = ''.join('<div><p>%s</p><b>%s<small>%s</small></b><span>%s</span></div>' % x for x in [
    ('Longest session', long_['min'], ' min', nice(long_['date'])),
    ('Most in a month', max(permon), ' days', tie([m for m, n in zip(MON, permon) if n == max(permon)])),
    ('Most in a week', perweek[wk], ' days', 'Week of ' + nice(wk)),
    ('Longest break', max(gaps), ' days', '%s to %s' % (nice(LIFTS[gi]['date']), nice(LIFTS[gi + 1]['date'])))])
years = ''
for y in (2026, 2025, 2024, 2023):
    ds = [c['date'] for c in D['calendar'] if c['year'] == str(y) and 'Lifting' in c['what'].split(' · ')]
    assert len(ds) == cmp_['lift_days']['y%d' % y], y
    n = {}
    for d in ds: n[week(d)] = n.get(week(d), 0) + 1
    years += '<b>%d</b><div role="img" aria-label="%d lifting days in %d">%s</div><span>%d<span class="long"> days</span></span>' % (y, len(ds), y, ''.join(
        '<i style="left:%.3f%%;height:%.1f%%"></i>' % (w / 52 * 100, c / 7 * 84) for w, c in sorted(n.items())), len(ds))
years += '<b></b><div class="mo" aria-hidden="true">%s</div><span></span>' % months
wd = [sum(dt.date.fromisoformat(x['date']).weekday() == i for x in LIFTS) for i in range(7)]
wcols = ''.join('<div><b>%d</b><i style="height:%.1f%%;background:var(--pin6)"></i></div>' % (n, n / max(wd) * 100) for n in wd)
desc = '%d lifting days and %d hours in 2026, session by session.' % (len(LIFTS), round(lh))
body = f"""<h1>Lift log</h1>
<div class="tot">
  <div><p>Days</p><b>{len(LIFTS)}</b><span>{cmp_['lift_days']['y2025']} in 2025</span></div>
  <div><p>Hours</p><b>{fmt(lh)}</b><span>Rests included</span></div>
  <div><p>Average session</p><b>{round(lh * 60 / len(LIFTS))}<small class="u"> min</small></b><span>{sum(x['min'] >= 45 for x in LIFTS)} were 45 minutes or longer</span></div>
  <div><p>Weeks with a lift</p><b>{len({week(x['date']) for x in LIFTS})}</b><span>Out of 52</span></div>
</div>

<section id="day" class="one" aria-label="Every session">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous session">‹</button><input type="range" id="range" min="0" max="{len(LIFTS) - 1}" value="{len(LIFTS) - 1}" aria-label="Session"><button type="button" id="next" aria-label="Next session">›</button><span id="pos"></span></div>
  {lkey}
  <p class="note">Each column is a week and each block is a session. The taller the block, the longer it was. Select one to read it above.</p>
</section>

<section>
  <h2>What else I did that day</h2>
  <div class="kinds">{kinds}</div>
</section>

<section>
  <h2>Four years</h2>
  <div class="yrs">{years}</div>
  <p class="note">Each column is a week. The taller it is, the more days I lifted, up to seven.</p>
</section>

<section>
  <h2>Records</h2>
  <div class="best">{best}</div>
</section>

<section>
  <h2>Day of the week</h2>
  <div class="cols wk">{wcols}</div>
  <div class="mo" aria-hidden="true">{''.join('<span>%s</span>' % d for d in 'Mon Tue Wed Thu Fri Sat Sun'.split())}</div>
</section>

<p class="note src">Sessions come from Apple Health, then from Strava once that export ends. They record time only, so there are no exercises or weights. Session lengths are good to about a minute.</p>"""
ljs = json.dumps([dict(d=x['date'], m=x['min'], w=x['also']) for x in LIFTS], ensure_ascii=False, separators=(',', ':'))
wr(page('lifting', 'Lifting', 'lifting', desc, body, ljs, 'lifting'), T, '2026/lifting/index.html')
print('lifting: %d days, %.1f h' % (len(LIFTS), lh))

# ---------- Books page ----------
avg = sum(x['stars'] for x in BOOKS) / len(BOOKS)
when = lambda d: nice(d) if len(d) == 10 else '{0:%B}'.format(dt.date(int(d[:4]), int(d[5:7]), 1))
WORDS = 'No One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve'.split()
word = lambda n: WORDS[n] if n < len(WORDS) else str(n)
desc = '%s books I read in 2026, with my rating for each.' % word(len(BOOKS))
body = f"""<h1>Book log</h1>
<div class="tot three">
  <div><p>Books</p><b>{len(BOOKS)}</b><span>Finished in 2026</span></div>
  <div><p>Average rating</p><b>{avg:.1f}</b><span>Out of 5 stars</span></div>
  <div><p>Five stars</p><b>{sum(x['stars'] == 5 for x in BOOKS)}</b><span>{html.escape(', '.join(x['title'] for x in BOOKS if x['stars'] == 5))}</span></div>
</div>
{''.join('<section class="book"><img src="../../../%s" alt="Cover of %s" width="480" height="725"><div><p class="lab">%s</p><h2>%s</h2><p>%s</p>%s</div></section>' % (x['cover'], html.escape(x['title']), when(x['date']), html.escape(x['title']), html.escape(x['author']), stars(x['stars'])) for x in sorted(BOOKS, key=lambda x: x['date'], reverse=True))}
<p class="note src">Dates and ratings come from my Goodreads. Covers come from Google Books.</p>"""
wr(page('books', 'Books', 'book', desc, body), T, '2026/books/index.html')
print('books: %d' % len(BOOKS))

# ---------- Flights page ----------
import math
def sky(lat, lon):                                   # Natural Earth projection centered on 70 W, same numbers as the land path
    l, p = math.radians((lon + 70 + 180) % 360 - 180), math.radians(lat); q = p * p; r = q * q; k = 540 / (math.pi * .8707)
    return 540 + k * l * (.8707 - .131979 * q + r * (-.013791 + r * (.003971 * q - .001529 * r))), 290 - k * p * (1.007226 + q * (.015085 + r * (-.044475 + .028874 * q - .005916 * r)))
def arc(a, b):                                       # great circle between two airports
    v = [(math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)) for la, lo in ((math.radians(AIR['airports'][k][2]), math.radians(AIR['airports'][k][3])) for k in (a, b))]
    w = math.acos(min(1, sum(i * j for i, j in zip(*v)))); n = max(2, int(w * 40)); out, was = '', None
    for t in range(n + 1):
        x, y, z = ((math.sin((1 - t / n) * w) * i + math.sin(t / n * w) * j) / math.sin(w) for i, j in zip(*v))
        X, Y = sky(math.degrees(math.asin(z)), math.degrees(math.atan2(y, x)))
        out += '%s%.1f %.1f' % ('M' if was is None or abs(X - was) > 500 else 'L', X, Y); was = X
    return out
def tally(vals):
    c = {}
    for v in vals: c[v] = c.get(v, 0) + 1
    return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
city = lambda k: AIR['airports'][k][0]
Y = [x for x in FL if x['year'] == 2026]
route = lambda x: tuple(sorted((x['a'], x['b'])))
pairs = tally(route(x) for x in Y); ports = tally(k for x in Y for k in (x['a'], x['b'])); lines = tally(x['line'] for x in Y)
fm, fh = sum(x['miles'] for x in Y), sum(x['hours'] for x in Y)
lands = {country(k) for k, _ in ports}; before = {country(k) for x in FL if x['year'] < 2026 for k in (x['a'], x['b'])}; new = sorted(lands - before)
at = {k: i for i, (k, _) in enumerate(pairs)}
curve = {k: arc(*k) for k, _ in pairs}
arcs = ''.join('<path class="rt" data-r="%d" d="%s"/>' % (at[k], curve[k]) for k, _ in reversed(pairs))
hits = ''.join('<path class="hit" data-r="%d" d="%s"><title>%s – %s</title></path>' % (at[k], curve[k], city(k[0]), city(k[1])) for k, _ in reversed(pairs))
dots = ''.join('<circle data-k="%s" cx="%.1f" cy="%.1f" r="2.2"><title>%s</title></circle>' % (k, *sky(*AIR['airports'][k][2:]), city(k)) for k, _ in ports)
bars = buttons(Y, lambda x: fkind(x)[1], lambda x: '%s to %s, %s, %s miles' % (city(x['a']), city(x['b']), nice(x['date']), fmt(x['miles'])))
fkey = '<div class="key">%s</div>' % ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in FKIND.values())
def bars_(L, name): return ''.join('<div class="mt one"><span>%s</span><div><i style="width:%.2f%%"></i></div><b>%d</b></div>' % (html.escape(name(k)), n / L[0][1] * 100, n) for k, n in L)
far, near = max(Y, key=lambda x: x['miles']), min(Y, key=lambda x: x['miles'])
mm = {}
for x in Y: mm.setdefault(x['date'][:7], []).append(x)
bigm, bigl = max(mm.items(), key=lambda kv: sum(x['miles'] for x in kv[1]))
fbest = ''.join('<div><p>%s</p><b>%s<small>%s</small></b><span>%s<br>%s</span></div>' % q for q in [
    ('Longest', fmt(far['miles']), ' mi', '%s to %s, %.0f hours' % (city(far['a']), city(far['b']), far['hours']), nice(far['date'])),
    ('Shortest', fmt(near['miles']), ' mi', '%s to %s' % (city(near['a']), city(near['b'])), nice(near['date'])),
    ('Biggest month', fmt(sum(x['miles'] for x in bigl)), ' mi', '%d flights' % len(bigl), '{0:%B}'.format(dt.date.fromisoformat(bigm + '-01'))),
    ('New countries', len(new), '', ', '.join(new[:2]), ', '.join(new[2:]) or '&nbsp;')])
ys = [(y, sum(x['year'] == y for x in FL)) for y in range(FL[0]['year'], 2027)]; ytop = max(n for _, n in ys)
ycols = ''.join('<div><b>%d</b><i style="height:%.1f%%;background:var(%s)"></i></div>' % (n, n / ytop * 100, '--pin1' if y == 2026 else '--s-faint') for y, n in ys)
def frow(label, f):
    return '<tr><th scope="row">%s</th>%s</tr>' % (label, ''.join('<td%s>%s</td>' % (' class="on"' if y == 2026 else '', fmt(f([x for x in FL if x['year'] == y]))) for y in (2026, 2025, 2024, 2023)))
ftable = ''.join([frow('Flights', len), frow('Miles', lambda L: sum(x['miles'] for x in L)), frow('Hours', lambda L: sum(x['hours'] for x in L)), frow('Airports', lambda L: len({k for x in L for k in (x['a'], x['b'])}))])
views = [('World', '0 0 1080 500'), ('North America', '330 60 360 166.7'), ('Europe', '640 54 240 111.1')]
fjs = json.dumps([dict(d=x['date'], n='%s to %s' % (city(x['a']), city(x['b'])), t=x['line'], m=x['miles'], h=x['hours'], r=at[route(x)], a=x['a'], b=x['b'], c=fkind(x)[1], k=fkind(x)[0]) for x in Y], ensure_ascii=False, separators=(',', ':'))
desc = '%d flights and %s miles in 2026, one by one on a map.' % (len(Y), fmt(fm))
body = f"""<h1>Flight log</h1>
<div class="tot">
  <div><p>Miles</p><b>{fmt(fm)}</b><span>{fm / 24901:.1f} times around the Earth</span></div>
  <div><p>Flights</p><b>{len(Y)}</b><span>On {len(lines)} airlines</span></div>
  <div><p>Hours</p><b>{fmt(fh)}</b><span>{fh / 24:.0f} full days, gate to gate</span></div>
  <div><p>Airports</p><b>{len(ports)}</b><span>In {len(lands)} countries</span></div>
</div>

<section id="day" aria-label="One flight at a time">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  <svg id="sky" viewBox="0 0 1080 500" role="img" aria-label="Map of every route I flew in 2026"><path class="land" d="{AIR['land']}"/>{arcs}<path id="now" pathLength="1"/>{hits}{dots}</svg>
  <div class="ax"><span id="dHi"></span><div class="tabs">{''.join('<button type="button" data-view="%s" aria-pressed="%s">%s</button>' % (v, 'true' if i == 0 else 'false', n) for i, (n, v) in enumerate(views))}</div></div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous flight">‹</button><input type="range" id="range" min="0" max="{len(Y) - 1}" value="{len(Y) - 1}" aria-label="Flight"><button type="button" id="next" aria-label="Next flight">›</button><span id="pos"></span></div>
</section>

<section>
  <h2>Every flight</h2>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {fkey}
  <p class="note">Each column is a week and each block is a flight. The taller the block, the more miles. Select one to see it above.</p>
</section>

<section>
  <h2>Records</h2>
  <div class="best">{fbest}</div>
</section>

<section>
  <h2>Airlines</h2>
  {bars_(lines, str)}
</section>

<section>
  <h2>Airports</h2>
  {bars_(ports[:8], city)}
  <p class="note">Takeoffs plus landings, for the {word(min(8, len(ports))).lower()} I used most.</p>
</section>

<section>
  <h2>Year by year</h2>
  <div class="cols" style="grid-template-columns:repeat({len(ys)},1fr)">{ycols}</div>
  <div class="mo all" aria-hidden="true" style="grid-template-columns:repeat({len(ys)},1fr)">{''.join('<span>%d</span>' % y for y, _ in ys)}</div>
  <p class="note">Flights per year, from June 2017. That’s {len(FL)} flights and {fmt(sum(x['miles'] for x in FL))} miles in all.</p>
  <div class="tw" style="margin-top:40px"><table><thead><tr><td></td><th scope="col">2026</th><th scope="col">2025</th><th scope="col">2024</th><th scope="col">2023</th></tr></thead><tbody>{ftable}</tbody></table></div>
</section>

<p class="note src">Put together from airline and booking emails, so a few flights may be missing. Counted through {nice(AIR['through'])}. Miles are the shortest path between airports. Hours are scheduled gate to gate, and estimated from distance for a handful of flights before 2026.</p>"""
wr(page('flights', 'Flights', 'flight', desc, body, fjs, 'flights'), T, '2026/flights/index.html')
wr(rd(HERE, 'room.js') + rd(HERE, 'flights.js'), T, 'assets/flights.js')
print('flights: %d, %s mi, %.1f h, %d airports, %d countries, %d airlines, new: %s; all years %d' % (len(Y), fmt(fm), fh, len(ports), len(lands), len(lines), new, len(FL)))

# ---------- Every page: tag each stylesheet and script with its contents, so a browser never mixes a new page with an old file ----------
import glob, hashlib
for f in glob.glob(os.path.join(T, '**', 'index.html'), recursive=True):
    def tag(m):
        own = os.path.normpath(os.path.join(os.path.dirname(f), m[2]))
        if not os.path.exists(own): own = os.path.join(T, 'assets', os.path.basename(m[2]))
        return '%s"%s?v=%s"' % (m[1], m[2], hashlib.md5(open(own, 'rb').read()).hexdigest()[:8])
    s = open(f, encoding='utf-8').read()
    wr(re.sub(r'(href=|src=)"((?!https?:)[^"?]+\.(?:css|js))(?:\?v=\w+)?"', tag, s), f)
