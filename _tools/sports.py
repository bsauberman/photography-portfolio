#!/usr/bin/env python3
"""Adds the Skiing, Running, Hiking, Biking, Lifting, Games, Books and Flights pages and the Activities / Entertainment grouping to trackers/.

Run from anywhere, after trackers-drafts/_src/publish.py (which deletes and rewrites trackers/):
    python3 _tools/sports.py
Safe to run twice. Data: _tools/ski_2026.json, running_2026.json, hiking_2026.json and biking_2026.json (made from Strava recordings) plus the published
trackers/2026/activities/data.js (Slopes totals, ski dates and mountains since 2023).
"""
import shutil, datetime as dt, html, json, math, os, re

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
EARLY = json.loads(rd(HERE, 'early.json'))              # before Strava: Garmin runs, Apple Watch hikes and lifts, and ski days in late 2022
SLOPES = {(x['date'], x['mountain']): x for x in json.loads(rd(HERE, 'slopes.json'))}      # what Slopes says about each ski day
for x in DAYS: x.update({k: v for k, v in SLOPES.get((x['date'], x['mountain']), {}).items() if k in ('runs', 'vert', 'mph')})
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
# ---------- Activities page: add ski days that came straight from a Slopes file, after publish.py's data ends ----------
for x in (x for x in DAYS if 'moving' in x):
    day = next((c for c in D['calendar'] if c['date'] == x['date']), None)
    if day and 'Skiing' in day['what'].split(' · '): continue     # already counted
    assert day is None, 'that day has other sports: ' + x['date']
    D['calendar'].append(dict(date=x['date'], year='2026', family='Skiing', what='Skiing')); D['calendar'].sort(key=lambda c: c['date'])
    hill_ = next(r for r in D['resorts'] if r['resort'] == x['mountain']); fresh = not hill_['y2026']; hill_['y2026'] += 1; hill_['total'] += 1
    for key, n in (('activities', 1), ('active_days', 1), ('ski_days', 1), ('ski_runs', x['runs']), ('ski_vert', x['vert']), ('ski_mi', x['miles']), ('ski_resorts', int(fresh))):
        r = cmp_[key]; r['y2026'] = round(r['y2026'] + n, 1); r['pct'] = round((r['y2026'] / r['y2025'] - 1) * 100)
    next(m for m in D['monthly'] if m['month'] == x['date'][5:7])['y2026'] += 1
    next(p for p in D['places'] if p['region'] == 'Colorado')['days'] += 1      # a ski day elsewhere needs its own region
    at = dt.date.fromisoformat(x['date']).timetuple().tm_yday - 1
    for v in D['sport'].values(): v.extend([v[-1]] * (at + 1 - len(v)))
    D['sport']['Skiing'] = [round(v + x['moving'] / 3600, 2) if i >= at else v for i, v in enumerate(D['sport']['Skiing'])]
    for i in range(at + 1):
        q = D['ridge'][i]; q['y2026'] = round(sum(v[i] for v in D['sport'].values()), 1); q['gain2026'] = q['gain2026'] or 0
    D['ridge'][at]['gain2026'] = round(x['moving'] / 3600, 1)
    h = D['headline'][0]; h.update(hours_2026=round(sum(v[-1] for v in D['sport'].values())), through=max(h['through'], x['date']))
    rec = next(r for r in D['recaps'] if r['year'] == '2026')
    t, n = re.subn(r'Total Activities: \d+', 'Total Activities: %d' % cmp_['activities']['y2026'], rec['text'])
    t, m = re.subn(r'- \d+ Skiing Days\n\t\t- \d+ Runs\n\t\t- [\d.,]+ Miles\n\t\t- \d+k ft', '- %d Skiing Days\n\t\t- %d Runs\n\t\t- %s Miles\n\t\t- %dk ft' % (
        cmp_['ski_days']['y2026'], cmp_['ski_runs']['y2026'], cmp_['ski_mi']['y2026'], round(cmp_['ski_vert']['y2026'] / 1000)), t)
    assert n == m == 1; rec['text'] = t
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', T, '2026/activities/data.js')
# ---------- ...and lifts from Strava after it ends: date and seconds ----------
for d_, sec in json.loads(rd(HERE, 'ski_2026.json')).get('lifts_after', []):
    if any(c['date'] == d_ and 'Lifting' in c['what'].split(' · ') for c in D['calendar']): continue
    assert not any(c['date'] == d_ for c in D['calendar']), 'that day has other sports: ' + d_
    D['calendar'].append(dict(date=d_, year='2026', family='Lifting', what='Lifting')); D['calendar'].sort(key=lambda c: c['date'])
    for key in ('activities', 'active_days', 'lift_days'):
        r = cmp_[key]; r['y2026'] += 1; r['pct'] = round((r['y2026'] / r['y2025'] - 1) * 100)
    next(m for m in D['monthly'] if m['month'] == d_[5:7])['y2026'] += 1
    at = dt.date.fromisoformat(d_).timetuple().tm_yday - 1; assert at < len(D['sport']['Lifting'])
    D['sport']['Lifting'] = [round(v + sec / 3600, 2) if i >= at else v for i, v in enumerate(D['sport']['Lifting'])]
    for i in range(at, len(D['sport']['Lifting'])): D['ridge'][i]['y2026'] = round(sum(v[i] for v in D['sport'].values()), 1)
    D['ridge'][at]['gain2026'] = round(sec / 3600, 1); D['headline'][0]['hours_2026'] = round(sum(v[-1] for v in D['sport'].values()))
    rec = next(r for r in D['recaps'] if r['year'] == '2026')
    rec['text'] = re.sub(r'Total Activities: \d+', 'Total Activities: %d' % cmp_['activities']['y2026'], rec['text'])
    rec['text'] = re.sub(r'- \d+ (Lifting|Lift|Weight Training) Days', lambda m: '- %d %s Days' % (cmp_['lift_days']['y2026'], m[1]), rec['text'])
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
# Ben asked for a short page: hours by year and by sport, every day out, days out each month, where the year happened.
# Everything else publish.py writes here now has its own page, or was cut.
if 'id="ledger"' in p:
    for k in ('ledger', 'feet-sec', 'climbing-sec', 'skiing-sec', 'bests-sec', 'recap-sec'):
        p, n = re.subn(r'\n<section class="sec" id="%s".*?\n</section>\n' % k, '\n', p, flags=re.S); assert n == 1, k
    where = re.search(r'<h2 class="sec-h">Where 2026 happened</h2>.*?(?=\n    </div>\n)', p, re.S)[0]
    p, n = re.subn(r'<section class="sec" id="trips-sec">.*?\n</section>', lambda m: '<section class="sec" id="places">\n  ' + where + '\n</section>', p, flags=re.S); assert n == 1
    p, n = re.subn(r'<details id="notes">.*?</details>', '<p class="grp-note src">Hours are moving time for runs, hikes and rides, and whole sessions for climbing and lifting. Biking includes e-bikes here. One climbing day in June 2025 has no recorded time. '
                   'Sources are Strava, Slopes, Apple Health and my climbing log.</p>', p, flags=re.S); assert n == 1
    p, n = re.subn(r'  <p class="grp-note">Runs, hikes and rides count moving time only.*?</p>\n', '', p); assert n == 1
    p = p.replace('<section class="sec" id="calendar-sec"', '<!--hours--><!--/hours-->\n<section class="sec" id="calendar-sec"', 1)
hours = sorted(((v[-1], k) for k, v in D['sport'].items() if k != 'Other'), reverse=True) + [(D['sport']['Other'][-1], 'Other')]
assert abs(sum(h for h, _ in hours) - D['headline'][0]['hours_2026']) < 1, hours
HC = dict(Climbing='--climb', Hiking='--pin2', Running='--pin1', Skiing='--pin3', Biking='--pin4', Lifting='--pin6', Other='--s-faint')
p, n = re.subn(r'<!--hours-->.*?<!--/hours-->', lambda m: '<!--hours--><section class="sec" id="hours">\n  <h2 class="sec-h">2026 hours by sport</h2>\n  <div class="hrs">\n%s  </div>\n</section>\n<!--/hours-->' % ''.join(
    '    <{0}><span>{1}</span><div><i style="width:{2:.2f}%;background:var({3})"></i></div><b>{4:.0f}</b></{5}>\n'.format(
        'a href="../%s/"' % k.lower() if k != 'Other' else 'div', k, h / hours[0][0] * 100, HC[k], h, 'a' if k != 'Other' else 'div') for h, k in hours), p, flags=re.S); assert n == 1
css = rd(T, 'assets/activities.css').split('\n/* Hours by sport')[0].rstrip('\n')
wr(css + '''
/* Hours by sport (_tools/sports.py) */
.yf .hrs{margin-top:28px}.yf .hrs>*{display:grid;grid-template-columns:140px 1fr 44px;gap:16px;align-items:center;padding:9px 0;font-size:15px;color:inherit;text-decoration:none}
.yf .hrs i{display:block;height:14px}.yf .hrs b{font-weight:300;text-align:right}.yf .hrs a:hover span{text-decoration:underline;text-underline-offset:4px}
.yf .src{margin-top:clamp(48px,6vw,80px);border-top:1px solid var(--rule);padding-top:20px;max-width:none}
@media(max-width:720px){.yf .hrs>*{grid-template-columns:76px 1fr 34px;gap:12px}}
''', T, 'assets/activities.css')
wr(p, T, '2026/activities/index.html')

# ---------- Shared bar: two groups ----------
GROUPS = [[('activities', 'Activities'), ('climbing', 'Climbing'), ('skiing', 'Skiing'), ('running', 'Running'), ('hiking', 'Hiking'), ('biking', 'Biking'), ('lifting', 'Lifting')],
          [('#content', 'Entertainment'), ('concerts', 'Concerts'), ('movies', 'Movies'), ('music', 'Music'), ('books', 'Books'), ('flights', 'Flights'), ('games', 'Games')]]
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

# One color per ski resort (Ben asked): light page, dark page
RESORTS = {'Eldora': ('#4f7f9e', '#7fb0d0'), 'Winter Park': ('#c9982e', '#e0b750'), 'Copper': ('#bb5a33', '#dd7a4f'), 'Breckenridge': ('#5f7f35', '#8fb25a'),
           'Keystone': ('#84496f', '#b8759f'), 'Arapahoe Basin': ('#23504b', '#3f8a80'), 'Beaver Creek': ('#5f3d29', '#94694b'), 'Steamboat': ('#d08e93', '#e6b0b4'),
           'Jackson Hole': ('#8e2730', '#b8434c'), 'Lake Louise': ('#55b0b0', '#7fd6d3'), 'Vail': ('#2c3a66', '#5c70b5'), 'Crested Butte': ('#a9ba62', '#cfdd93'),
           'Palisades': ('#8a80bd', '#b3aae0'), 'Banff Sunshine': ('#e3c88f', '#f3e2b8'), 'Taos Ski Valley': ('#9f8468', '#b9a184'), 'Alpine Meadows': ('#8c8c8c', '#9a9a9a')}
NOT_COLORADO = {'Jackson Hole', 'Lake Louise', 'Banff Sunshine', 'Palisades', 'Alpine Meadows', 'Taos Ski Valley'}
hill = lambda name: '--r%d' % list(RESORTS).index(name)
resorts = lambda v: [(r['resort'], r[k], str(r[k])) for k in ['total' if v == 'all' else 'y' + v] for r in sorted(D['resorts'], key=lambda r: (-r[k], r['resort'])) if r[k]]
RESORT_CSS = ''.join(sel + '{' + ';'.join('--r%d:%s' % (i, c[n]) for i, c in enumerate(RESORTS.values())) + '}\n' for n, sel in enumerate((':root', ':root[data-theme="dark"]')))
# Climbing grades, easy to hard
RESORT_CSS += ':root{--k0:#e3c88f;--k1:#d0962f;--k2:#bb5a33;--k3:#8e2730;--k4:#3d141c}\n:root[data-theme="dark"]{--k0:#f3e2b8;--k1:#e0b04a;--k2:#dd7a4f;--k3:#b8434c;--k4:#7a3550}\n'
RESORT_CSS += ':root{--climb:#84466c}\n:root[data-theme="dark"]{--climb:#ba7ba4}\n'      # climbing's own color; the teal was too close to skiing's blue (Ben)
BAR_CSS = """
/* Activities and Content groups (_tools/sports.py) */
.tb__r{gap:34px}.tb__g{display:flex;gap:20px}
.tb__g a:first-child{color:var(--s-text)}
.tb__g+.tb__g{padding-left:34px;background:linear-gradient(var(--s-line),var(--s-line)) left center/1px 16px no-repeat}
@media(max-width:1500px){
  .tb{position:static;height:auto;flex-wrap:wrap;gap:0 18px;padding-top:16px;padding-bottom:6px}
  .tb__r{width:100%;flex-wrap:wrap;gap:0 34px;overflow:visible;margin-top:8px}
  .tb__r a{padding:10px 0 8px;letter-spacing:.09em}
  .tb #theme{position:absolute;top:10px;right:clamp(16px,4vw,64px)}
}
@media(max-width:720px){                            /* group name on the left, its pages wrap beside it */
  .tb__g,.tb__g+.tb__g{position:relative;width:100%;flex-wrap:wrap;gap:0 18px;padding-left:118px;background:none}
  .tb__g a:first-child{position:absolute;left:0;top:0}
}
"""
css = rd(T, 'assets/tracker.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + BAR_CSS + RESORT_CSS, T, 'assets/tracker.css')

# ---------- Books and flights data ----------
fmt = lambda n: format(int(n + .5), ',')
nice = lambda d: '{0:%B} {0.day}'.format(dt.date.fromisoformat(d))
def count_(vals):
    c = {}
    for v in vals: c[v] = c.get(v, 0) + 1
    return sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
GAMES, TEAMC = (lambda g: (g['games'], g['colors']))(json.loads(rd(HERE, 'games.json')))      # from Ben's Momento screenshots; who he went with stays out
def ticket(x):                                       # a stub in the home team's colors with the score, then the date and stadium
    a, b = x['teams']; c = TEAMC[x['color'] if x['home'] is None else x['teams'][x['home']][1]]; d = dt.date.fromisoformat(x['date'])
    side = lambda t, o: '<span%s><b>%d</b><em>%s</em></span>' % (' class="lo"' if t[2] < o[2] else '', t[2], t[0])
    say = '|'.join(['%s %d, %s %d' % (a[1], a[2], b[1], b[2]), '{0:%A}, {0:%B} {0.day}, {0.year}'.format(d), '%s, %s' % (x['venue'], x['place']), x['league'] + ('' if x['league'] == 'Friendly' else ' ' + x['sport'].lower())])
    return '<div class="tk" style="--a:%s;--b:%s" data-h="%s"><div>%s%s</div><p><strong>%s</strong><span>%s</span></p></div>' % (*c, html.escape(say), side(a, b), side(b, a), '{0:%b} {0.day}'.format(d), html.escape(x['venue']))
BOOKS = json.loads(rd(HERE, 'books_2026.json'))
AIR = json.loads(rd(HERE, 'flights.json'))
FL = [dict(date=d, year=int(d[:4]), a=a, b=b, line=l, miles=m, hours=h) for d, a, b, l, m, h in AIR['flights']]
country = lambda k: AIR['airports'][k][1]
stars = lambda n: '<span class="st" role="img" aria-label="%d out of 5 stars">%s<i>%s</i></span>' % (n, '★' * n, '★' * (5 - n))
FKIND = {True: ('Within the United States', '--pin3'), False: ('International', '--pin1')}
fkind = lambda x: FKIND[country(x['a']) == country(x['b']) == 'United States']

# ---------- Year page ----------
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
def hits(k): return ''.join('<rect x="%.2f" y="0" width="23.08" height="110" fill="none" pointer-events="all" data-k="%s %d"/>' % (w * 1200 / 52, k, w) for w in range(52))      # one per week to point at; hover text is filled in near the end
def svgrow(items, color): return blocks([(week(x['date']), x['base'], x['part'], color(x)) for x in items])
weekly(DAYS, 'runs')
rects = svgrow(DAYS, lambda d: hill(d['mountain']))
key = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (hill(n), n) for n, _, _ in resorts('2026')) + '</div>'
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
LKIND = {'only': ('Only lifting', '--pin6'), 'other': ('Another sport that day too', '--pin4')}      # two colors, Ben's call
LIFTS, was = [], 0
what = {c['date']: c['what'].split(' · ') for c in D['calendar'] if c['year'] == '2026'}
for i, h in enumerate(D['sport']['Lifting']):
    if h > was:
        d = str(dt.date(2026, 1, 1) + dt.timedelta(i)); rest = [w for w in what[d] if w != 'Lifting']
        LIFTS.append(dict(date=d, min=round((h - was) * 60), kind='other' if rest else 'only',
                          also='Also ' + ' and '.join(rest).lower() if rest else 'Only lifting'))
    was = h
assert [x['date'] for x in LIFTS] == [d for d, w in what.items() if 'Lifting' in w] and len(LIFTS) == cmp_['lift_days']['y2026']
weekly(LIFTS, 'min')
lrects = svgrow(LIFTS, lambda x: LKIND[x['kind']][1])
lkey = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in LKIND.values()) + '</div>'

# The climbing row comes from publish.py by onsight, redpoint or fall; redraw it by week and grade (Ben asked).
# The pitches and the five grade groups are the Climbing page's own.
CLIMBS = rd(T, '2026/climbing/index.html'); CLIMBS = json.JSONDecoder().raw_decode(CLIMBS, CLIMBS.index('const DATA = ') + 13)[0]
CLIMBS = [x for x in CLIMBS if x['Year'] == '2026']
GKIND = ['5.7 and under', '5.8 and 5.9', '5.10a and b', '5.10c and d', '5.11 and up']
def band(g):                                         # plain 5.10 counts as 5.10b, and "a/b" as its first letter, as there
    n, l = re.match(r'5\.(\d+)[+-]?([a-d]?)', g).groups(); n = int(n)
    return 0 if n < 8 else 1 if n < 10 else 4 if n > 10 else 3 if l in ('c', 'd') else 2
assert len(CLIMBS) == cmp_['climb_pitches']['y2026'], len(CLIMBS)
for x in CLIMBS: x['date'], x['one'], x['band'] = x['Date'], 1, band(x['Grade'])

# Hours by sport, stacked, one point every three days (same drawing as publish.py)
SPORTS = [('Climbing', '--climb'), ('Hiking', '--pin2'), ('Running', '--pin1'), ('Skiing', '--pin3'), ('Biking', '--pin4'), ('Lifting', '--pin6'), ('Other', '--s-faint')]

# Every day of the year, one cell each, Monday at the top (the Activities page's calendar, full width)
def sports_(c):                                         # that day's sports, the one with the most time first
    return list(dict.fromkeys([c['family']] + [w if w in dict(SPORTS) else 'Other' for w in c['what'].split(' · ')]))
def split(c, pin):                                      # one color, or a diagonal stripe of each
    L = ['var(%s)' % pin[k] for k in sports_(c)]
    return L[0] if len(L) == 1 else 'linear-gradient(135deg,%s)' % ','.join('%s %.4g%% %.4g%%' % (x, 100 * i / len(L), 100 * (i + 1) / len(L)) for i, x in enumerate(L))
def tally(L): return {k: sum(k in sports_(c) for c in L) for k, _ in SPORTS}
def calendar(y=2026, a=1, b=12):                      # a to b: the months to draw
    got = {c['date']: c for c in D['calendar'] if c['year'] == str(y)}; pin = dict(SPORTS); out = ''
    first = dt.date(y, a, 1)
    for n in range(((dt.date(y + 1, 1, 1) if b == 12 else dt.date(y, b + 1, 1)) - first).days):
        d = first + dt.timedelta(n); c = got.get(str(d))
        out += '<i%s%s%s></i>' % (' style="grid-row:%d%s"' % (first.weekday() + 1, ';--c:' + split(c, pin) if c else '') if n == 0 else
                                ' style="--c:%s"' % split(c, pin) if c else '', ' data-w="%s"' % c['date'] if c else '',
                                ' data-s="%s"' % ''.join(str([k for k, _ in SPORTS].index(x)) for x in sports_(c)) if c else '')      # the date is swapped for what I did near the end
    return len(got), out
def halves(y=2026, months=True):                                     # the main calendar in two rows, January to June over July to December, so its squares stay big beside the earlier years
    out = ''
    for a, b in ((1, 6), (7, 12)):
        first = dt.date(y, a, 1); col = lambda m: ((dt.date(y, m, 1) - first).days + first.weekday()) // 7 + 1
        cols = ((dt.date(y, b, 30 if b == 6 else 31) - first).days + first.weekday()) // 7 + 1
        assert cols < 28; cols = 27      # the same in every half, so the squares match
        out += ('<div class="cm" style="--n:%d" aria-hidden="true">%s</div>' % (cols, ''.join('<span style="grid-column:%d">%s</span>' % (col(m), dt.date(y, m, 1).strftime('%b')) for m in range(a, b + 1))) if months else '') + ('<div class="cal" data-y="%d" data-from="%d" style="--n:%d" role="img" aria-label="Every day from %s to %s %d, colored by every sport I did that day">%s</div>' % (
            y, (first - dt.date(y, 1, 1)).days, cols, first.strftime('%B'), dt.date(y, b, 1).strftime('%B'), y, calendar(y, a, b)[1]))
    return out
# Under it, a small one per sport: the pieces of the calendar, and its key (Ben asked for the calendar to be the main graph)
def subs(base):
    say = dict(Climbing='%d outdoor pitches at 44 crags' % len(CLIMBS), Hiking='%s ft climbed, %d nights out' % (format(round(hft), ','), nights), Running='%d miles over %d runs' % (round(rmiles), len(RUNS)),
               Skiing='%s runs at %s mountains' % (runs, mtns), Biking='%d miles, not counting e-bikes' % round(bmiles), Lifting='%d hours' % round(D['sport']['Lifting'][-1]))
    assert len({x['Crag'] for x in CLIMBS}) == 44
    n = tally([x for x in D['calendar'] if x['year'] == '2026']); L = {}
    for k in say:
        h = D['sport'][k]; L[k] = [dict(date=str(dt.date(2026, 1, 1) + dt.timedelta(i)), h=v - (h[i - 1] if i else 0)) for i, v in enumerate(h) if v > (h[i - 1] if i else 0)]
    pin = dict(SPORTS); out = ''
    for i, (k, _) in enumerate(SPORTS):
        if k not in say: continue
        t = {}
        for x in L[k]: x['base'] = t.get(week(x['date']), 0); t[week(x['date'])] = x['base'] + x['h']
        top = next(n for n in (1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 30, 40) if n >= max(t.values()))      # each sport has its own scale (Ben asked)
        out += ('<a class="sub" href="%s%s/" data-s="%d" data-c="%s" style="--c:var(%s)"><header><h3><i></i><span>%s</span></h3><p>%d of 365 days</p></header><p>%s</p>'
            '<div class="ax"><b>%d h</b><b>%s</b><b>0</b><svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 .5H1200M0 55H1200" stroke="currentColor" stroke-opacity=".14" vector-effect="non-scaling-stroke"/>'
            '<path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".35" vector-effect="non-scaling-stroke"/>%s%s</svg><div>%s</div></div></a>\n') % (
            base, k.lower(), i, pin[k], pin[k], k, n[k], say[k], top, '%g' % (top / 2), blocks([(week(x['date']), x['base'] / top, x['h'] / top, pin[k]) for x in L[k]]), hits(k), ''.join('<span>%s</span>' % m for m in 'JFMAMJJASOND'))
    return '<div class="subs">\n%s</div>\n<p class="nt">Bars are hours each week, and each sport has its own scale. Other in the calendar is everything else, %d of 365 days.</p><!--/subs-->\n' % (out, n['Other'])
# Hours so far this year, stacked by sport. Last in Activities, the size of one sport's graph with its key beside it, and without lines for earlier years (both Ben's requests)
def stack_(name, line, runs, unit, ticks, tick):           # runs: sport -> running total by day, bottom of the stack last
    R_, n = D['ridge'], len(D['sport']['Climbing']); top = sum(v[-1] for v in runs.values()) * 1.04
    X, Y = lambda i: '%.4g' % (i / 365 * 1200), lambda v: '%.4g' % (260 - v / top * 260)
    days, under, out = list(range(0, n, 2)) + ([n - 1] if (n - 1) % 2 else []), [0] * n, ''
    for k, c in SPORTS[:6][::-1] + SPORTS[6:]:
        if k not in runs: continue
        over = [a + b for a, b in zip(under, runs[k])]
        out += '<path fill="var(%s)" d="M%sZ"/>' % (c, 'L'.join(['%s %s' % (X(i + 1), Y(over[i])) for i in days] + ['%s %s' % (X(i + 1), Y(under[i])) for i in days[::-1]])); under = over
    for w in range(52):
        i = min(w * 7 + 6, 364) if w < 51 else 364; L = ['By ' + nice(R_[i]['date'])] + (['%s %s' % (fmt(under[i]), unit)] if i < n else ['%s %s so far' % (fmt(under[-1]), unit)] if w * 7 < n else [])
        out += '<rect x="%.2f" y="0" width="23.08" height="260" fill="none" pointer-events="all" data-h="%s"/>' % (w * 1200 / 52, '|'.join(L))
    return ('<div><h3>%s</h3><p>%s</p><div class="hc">%s<svg viewBox="0 0 1200 260" preserveAspectRatio="none" role="img" aria-label="Running total of %s in 2026 by sport">%s</svg></div><div class="hm" aria-hidden="true">%s</div></div>'
            % (name, line, ''.join('<b style="top:%.2f%%">%s</b>' % (100 - v / top * 100, tick(v)) for v in ticks), unit, out, ''.join('<span>%s</span>' % m for m in 'JFMAMJJASOND')))
def hours_chart(base):
    H, n = D['headline'][0], len(D['sport']['Climbing']); day = json.loads(rd(HERE, 'feet_2026.json')); feet = {}      # outdoor climbing and e-bike feet by day; the rest is on each sport's page
    for k, L in (('Hiking', HIKES), ('Running', RUNS), ('Biking', RIDES)):
        for x in L: day.setdefault(x['date'], {}); day[x['date']][k] = day[x['date']].get(k, 0) + (x['ft'] or 0)
    for k in ('Climbing', 'Hiking', 'Running', 'Biking', 'Other'):
        t = 0; feet[k] = []
        for q in D['ridge'][:n]: t += day.get(q['date'], {}).get(k, 0); feet[k].append(t)
    assert abs(sum(v[-1] for v in feet.values()) - H['human_2026']) < 50, ('feet by sport do not add up to the Activities page', sum(v[-1] for v in feet.values()), H['human_2026'])
    key = '<b></b><b>Hours</b><b>Feet</b>' + ''.join('<span><i style="background:var(%s)"></i>%s</span><em>%s</em><em>%s</em>' % (c, k, fmt(D['sport'][k][-1]), fmt(feet[k][-1]) if k in feet else '') for k, c in SPORTS)
    return '<a class="row main hrs" href="%sactivities/">%s%s<div class="hk">%s</div></a>\n' % (base, stack_('Hours', '%s so far, %s of the four years on record' % (fmt(H['hours_2026']), H['hours_rank']), D['sport'], 'hours', (200, 400, 600), lambda v: '%d%s' % (v, ' h' * (v == 600))),
        stack_('Elevation gain', '%s feet so far, chairlifts not counted' % fmt(H['human_2026']), feet, 'feet', (50000, 100000, 150000), lambda v: '%dk%s' % (v / 1000, ' ft' * (v == 150000))), key)
# The Music row: the ten albums I played most each month, ranked from the top, repeats and all (Ben: "I want the data to be true"). A column is as tall as all the plays that month, albums or not
NOCOVER = {'augustine-wishful-thinking', 'dylan-gardner-adventures-in-real-time', 'charles-wesley-godwin-lonely-mountain-town'}
def music_row(base, up):
    A = json.loads(rd(HERE, 'music_albums.json')); P, N = A['row'], A['names']; assert P['year'] == 2026 and sum(P['by']) == P['plays']; out, mean = '', P['plays'] / 12
    for m, L, all_ in zip('January February March April May June July August September October November December'.split(), P['months'], P['by']):
        assert len(L) == 10; ten = sum(x[1] for x in L); tall = 2.5 * all_ / mean; best = [(0, [])] + [None] * 10      # a column is 1 wide and this tall
        for b in range(1, 11):                       # rows of covers, in order, cut where the covers come out closest to square
            for a in range(b):
                h = sum(x[1] for x in L[a:b]) / ten * tall; c = best[a][0] + sum(abs(math.log(x[1] / ten * tall / h / h)) * (x[1] / ten + .05) for x in L[a:b])
                if best[b] is None or c < best[b][0]: best[b] = (c, best[a][1] + [(a, b)])
        t = ''
        for a, b in best[10][1]:
            q = ''
            for i in range(a, b):
                k, n, y = L[i]; here = os.path.exists(os.path.join(ROOT, 'images/trackers/albums', k + '.webp')); assert here or k in NOCOVER, ('no cover', k)
                tip = html.escape('%s|%s|No. %d in %s, %d plays|%s plays this year' % (N[k][0], N[k][1], i + 1, m, n, fmt(y)))
                q += '<img style="flex-grow:%d" src="%simages/trackers/albums/%s.webp" alt="%s" loading="lazy" data-h="%s">' % (n, up, k, html.escape('%s by %s' % tuple(N[k])), tip) if here else '<u style="flex-grow:%d" data-h="%s"></u>' % (n, tip)
            t += '<div style="flex-grow:%d">%s</div>' % (sum(x[1] for x in L[a:b]), q)
        out += '<div><div style="--r:%.3f">%s</div><p><b>%s</b><span>%s</span></p></div>' % (1 / tall, t, m[:3], fmt(all_))
    return '<a class="row" href="%smusic/"><header><h3>Music</h3><p>%s plays from %s artists</p></header><p class="pv">My ten most played albums each month. The bigger the cover, the more I played it that month. Taller months have more plays.</p><div class="mu">%s</div></a>' % (base, fmt(P['plays']), fmt(P['artists']), out)
# The Flights row: the year as one line hopping from airport to airport, a hop per flight, as high as the flight was long, a color per place. trips_2026.json has each trip's first flight
PLANE = 'M5.500 0C5.500 .7 4.600 1 3.600 1H1.600L-1 4.800H-2.300L-1 1H-3.300L-4.400 2.300H-5.400L-4.700 0L-5.400 -2.300H-4.400L-3.300 -1H-1L-2.300 -4.800H-1L1.600 -1H3.600C4.600 -1 5.500 -.7 5.500 0Z'
def hops(base, up, F):
    G = json.loads(rd(HERE, 'trips_2026.json')); T_ = []; assert G[0]['date'] <= F[0]['date']; far = max(x['miles'] for x in F)
    town = lambda k: re.sub(r' (Ezeiza|Aeroparque)$', '', AIR['airports'][k][0])
    for t, nxt in zip(G, G[1:] + [{'date': '9999'}]):
        L = [x for x in F if t['date'] <= x['date'] < nxt['date']]; assert L and L[0]['date'] == t['date'], t
        T_.append([(t, x) for x in L])
    def draw(cls, W, n):                             # n rows, cut between trips so each holds about as many flights
        rows, k = [[]], 0
        for t in T_:
            if k + len(t) / 2 > len(F) / n * len(rows): rows.append([])
            rows[-1] += t; k += len(t)
        out, y = '', 0
        for r in rows:
            top = max(x['miles'] for t, x in r) / far * 116; y += top + 14
            cuts = sum(a[1]['b'] != b[1]['a'] for a, b in zip(r, r[1:])); room = W - 28 - cuts * 26 - len(r) * 27; per = min(room / sum(x['miles'] ** .5 for t, x in r), .6); assert room > 0, (cls, room)
            X, was, trip = 14, None, None; out += '<g transform="translate(0 %.1f)">' % y
            stop = lambda k: '<text x="%.1f" y="15"%s>%s</text><circle cx="%.1f" cy="0" r="2"/>' % (X, ' class="home"' * (k == 'DEN'), k, X)
            for t, x in r:
                if x['a'] != was: X += 26 * (was is not None); out += stop(x['a'])
                if t is not trip: out += '<text class="mo" x="%.1f" y="30">%s</text>' % (X, '{0:%b}'.format(dt.date.fromisoformat(x['date'])).upper()); trip = t
                w, h = 27 + per * x['miles'] ** .5, x['miles'] / far * 116; tip = html.escape('|'.join(['%s to %s' % (town(x['a']), town(x['b'])), nice(x['date']), '%s miles, %.1f hours' % (fmt(x['miles']), x['hours']), 'Trip to ' + t['name']]))
                out += ('<g style="color:%s"><path class="hp" d="M%.1f 0a%.2f %.2f 0 0 1 %.2f %.2fa%.2f %.2f 0 0 1 %.2f %.2f"/><path class="pl" transform="translate(%.1f %.1f)" d="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" data-h="%s"/></g>'
                        % (t['color'], X, w / 2, h, w / 2, -h, w / 2, h, w / 2, h, X + w / 2, -h, PLANE, X, -top - 8, w, top + 26, tip))
                X += w; was = x['b']; out += stop(was)
            out += '</g>'; y += 44
        return '<svg class="%s" viewBox="0 0 %d %.0f" role="img" aria-label="Every flight of 2026 in order">%s</svg>' % (cls, W, y - 8, out)
    return ('<a class="row" href="%sflights/"><header><h3>Flights</h3><p>%d flights, %s miles</p></header><p class="pv">Every flight in order. The higher the hop, the longer the flight. Where the line breaks, I went on by land.</p><div class="hop">%s</div></a>\n'
            % (base, len(F), fmt(sum(x['miles'] for x in F)), draw('h1', 1104, 1) + draw('h2', 640, 2) + draw('h3', 342, 4)))
CAL_JS = '''<script>(function(){var c=document.querySelector('.cals'),k=[],n=[].slice.call(c.querySelectorAll('.cn'));n.forEach(function(p){p.dataset.t=p.textContent});
c.querySelectorAll('.cal').forEach(function(l){var y=+l.dataset.y,f=+(l.dataset.from||0);[].forEach.call(l.children,function(e,i){i+=f;k.push(e);e.y=y;
e.dataset.h=new Date(y,0,1+i).toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric',year:y<2026?'numeric':undefined})+'|'+(e.dataset.w||(y<2026||i<LAST?'Rest day':'Not added yet'))})});
document.querySelectorAll('.sub,.ck span').forEach(function(a){function on(){k.forEach(function(i){var y=(i.dataset.s||'').indexOf(a.dataset.s)>=0;i.classList.toggle('off',!y);i.classList.toggle('one',y)});c.style.setProperty('--one','var('+a.dataset.c+')');
n.forEach(function(p){var y=+p.dataset.y,d=k.filter(function(i){return i.y===y&&(i.dataset.s||'').indexOf(a.dataset.s)>=0}).length,w=a.querySelector('h3 span')||a;w=w.textContent.toLowerCase();p.textContent=d+(d===1?' day':' days')+(y===2026?' of '+(w==='other'?'other things':w):'')})}
function off(){k.forEach(function(i){i.classList.remove('off','one')});n.forEach(function(p){p.textContent=p.dataset.t})}
a.addEventListener('pointerenter',on);a.addEventListener('focus',on);a.addEventListener('pointerleave',off);a.addEventListener('blur',off)})})()</script>'''

TICKET_CSS = rd(HERE, 'log.css').split('/* tickets */\n')[1].split('/* end tickets */')[0]
YEAR_CSS = """
/* Activities and Content groups (_tools/sports.py) */
.cat{font:300 clamp(48px,7.5vw,92px)/1 var(--font-display);letter-spacing:-.01em;margin-top:clamp(64px,9vw,112px);scroll-margin-top:80px}
.cat+.mo{margin-top:28px}
.row{padding:22px 0 40px}.row header{margin-bottom:22px}
.row h3{font:300 clamp(28px,3.4vw,40px)/1 var(--font-display)}.row:hover h3{font-style:italic}
.cal{display:grid;grid-template-columns:repeat(var(--n,53),1fr);grid-template-rows:repeat(7,auto);grid-auto-flow:column;gap:clamp(1px,.25vw,3px)}
.bk{display:grid;grid-template-columns:repeat(3,1fr);gap:28px 36px}.bk div{display:flex;gap:18px;align-items:flex-end}.bk img{flex:none;width:clamp(84px,9.5vw,120px);height:auto;display:block}
.bk b{display:block;font:300 clamp(21px,2.2vw,26px)/1.12 var(--font-display);color:var(--s-text);margin-bottom:4px}.bk span{font-size:13px;color:var(--s-dim)}.bk .st{display:block;margin-top:6px;font-size:14px;letter-spacing:.12em;color:var(--s-text)}.bk .st i{font-style:normal;color:var(--s-line)}
@media(max-width:640px){.bk{grid-template-columns:1fr}}
.subs{display:grid;grid-template-columns:repeat(3,1fr);gap:36px clamp(28px,4vw,56px);padding:4px 0 20px}.sub{display:block;color:inherit;text-decoration:none}
.sub header{display:flex;justify-content:space-between;align-items:baseline}.sub h3{font:300 24px/1.1 var(--font-display)}.sub h3 i{display:inline-block;width:9px;height:9px;margin-right:10px;vertical-align:.12em;background:var(--c)}.sub:hover h3 span{font-style:italic}.sub:focus-visible{outline:1px solid var(--s-text);outline-offset:6px}
.sub p{font-size:13px;color:var(--s-dim)}.sub>p{margin-top:4px}.sub .ax{position:relative;margin-top:16px;padding-left:34px}.sub svg{display:block;width:100%;height:76px;overflow:visible}.sub .ax b{position:absolute;left:0;top:0;font-weight:400;font-size:11px;line-height:1;color:var(--s-dim);transform:translateY(-50%)}.sub .ax b:nth-of-type(2){top:38px}.sub .ax b:nth-of-type(3){top:76px}.sub .ax div{display:grid;grid-template-columns:repeat(12,1fr);margin-top:6px;font-size:11px;line-height:1.3;color:var(--s-dim)}.subs+.nt{font-size:13px;color:var(--s-dim);padding-bottom:12px}.row.main{padding-bottom:26px}.cat+.row{margin-top:28px}.mo.in{margin:0;padding-bottom:10px}
.gigs{display:flex;gap:16px}.gigs h4{font-weight:400;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--s-faint);margin-bottom:10px}.gigs>div>div{display:flex;gap:3px}.gigs figure{flex:1 1 0;min-width:0;margin:0}
.gigs img{display:block;width:100%;aspect-ratio:1/2;object-fit:cover}.gigs figcaption{margin-top:9px;padding-right:4px;font-size:12px;line-height:1.35;color:var(--s-dim)}.gigs b{display:block;font-weight:400;color:var(--s-text)}
@media(max-width:860px){.gigs{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:18px 5px}.gigs>div,.gigs>div>div{display:contents}.gigs h4{display:none}.gigs img{aspect-ratio:3/4}.gigs figcaption{font-size:11px;overflow-wrap:break-word}}
@media(max-width:860px){.subs{grid-template-columns:repeat(2,1fr)}}@media(max-width:520px){.subs{grid-template-columns:1fr;gap:26px}}
/* hours chart, earlier calendars, music by month */
.hc{position:relative}.row .hc svg{display:block;width:100%;height:96px;border-bottom:1px solid var(--s-faint)}
.hrs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px clamp(28px,4vw,56px);align-items:end;border-top:0;padding-top:12px}.hrs h3{font-size:24px;line-height:1.1}.hrs p{font-size:13px;color:var(--s-dim);margin-top:4px}.hrs .hc{margin-top:18px}.hrs .hc,.hrs .hm{padding-left:34px}.hk{display:grid;grid-template-columns:1fr auto auto;gap:5px 22px;font-size:13px;line-height:1.35;color:var(--s-dim)}.hk span{display:flex;gap:9px;align-items:center}.hk i{width:9px;height:9px}.hk em{font-style:normal;text-align:right}.hk b{font-weight:400;font-size:11px;text-align:right;letter-spacing:.08em;color:var(--s-faint)}@media(max-width:860px){.hrs{grid-template-columns:repeat(2,minmax(0,1fr))}.hk{grid-column:1/-1}}@media(max-width:520px){.hrs{grid-template-columns:1fr}}.hc b{position:absolute;left:0;font:400 11px/1 var(--font-body);color:var(--s-dim);transform:translateY(-50%)}
.cals{display:grid;grid-template-columns:minmax(0,3.2fr) minmax(0,1fr);gap:0 clamp(28px,4vw,56px);margin-bottom:44px}.subs+.nt{margin-bottom:28px}.cm,.hm{display:grid;font-size:11px;line-height:1.3;color:var(--s-dim)}.cm{grid-template-columns:repeat(var(--n),1fr);gap:clamp(1px,.25vw,3px);margin-bottom:8px}.cm span{width:0}.cal+.cm{margin-top:20px}.row .ck{margin:-6px 0 22px}.hm{grid-template-columns:repeat(12,1fr);margin-top:8px}
.old{display:flex;flex-direction:column;justify-content:space-between;gap:22px}.old p{font-size:13px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:baseline}.old b{font:300 24px/1.1 var(--font-display);color:var(--s-text)}.old .cal{gap:1px}.old .cal+.cal{margin-top:7px}
@media(max-width:860px){.cals{grid-template-columns:minmax(0,1fr);gap:34px}.old{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:600px){.old{grid-template-columns:minmax(0,1fr)}}
.pk{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:26px 4px;align-items:start}.pk>div{display:flex;flex-direction:column;gap:3px;min-width:0}.pk img{display:block;width:100%;height:auto;aspect-ratio:1}
.pv{font-size:14px;color:var(--s-dim);margin-bottom:16px}
.pk p{margin-top:7px;font-size:12px;line-height:1.3;overflow-wrap:break-word}.pk span{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.pk b{display:block;font-weight:400;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--s-faint)}
@media(max-width:760px){.pk{grid-template-columns:repeat(6,minmax(0,1fr));gap:18px 3px}.pk p{font-size:11px}}
.mu{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:26px clamp(6px,.9vw,12px);align-items:end}.mu>div>div{display:flex;flex-direction:column;gap:2px;aspect-ratio:var(--r)}.mu>div>div>div{display:flex;gap:2px;flex:1 1 0;min-height:0}.mu img,.mu u{display:block;flex:1 1 0;width:0;min-width:0;height:100%;object-fit:cover}.mu u{background:var(--s-line)}
.mu p{margin-top:9px;font-size:12px;line-height:1.3}.mu b{display:block;font-weight:400;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--s-faint)}@media(max-width:760px){.mu{grid-template-columns:repeat(4,minmax(0,1fr))}}
.hop svg{display:none;width:100%;height:auto;overflow:visible}.hop .h1{display:block}.hop text{font:400 10px/1 var(--font-body);text-anchor:middle;fill:var(--s-dim)}.hop .home{fill:var(--s-text);font-weight:500}.hop .mo{font-size:9px;letter-spacing:.1em;fill:var(--s-faint)}
.hop circle{fill:var(--s-text)}.hop .hp{fill:currentColor;fill-opacity:.14;stroke:currentColor;stroke-width:1.8}.hop .pl{fill:currentColor;stroke:var(--s-bg);stroke-width:1.6;paint-order:stroke}.hop rect{fill:none;pointer-events:all}.hop g:hover>.hp{fill-opacity:.4}
@media(max-width:1000px){.hop .h1{display:none}.hop .h2{display:block}}@media(max-width:600px){.hop .h2{display:none}.hop .h3{display:block}}
.cal{position:relative}
.cal i{aspect-ratio:1;background:var(--c,var(--s-soft))}.cal i.one{background:var(--one)}.cal i.off{background:var(--s-soft)}.cal i:hover{background:var(--s-text)}
"""
css = rd(T, 'assets/year.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + YEAR_CSS + TICKET_CSS, T, 'assets/year.css')

for f, up in (('index.html', '../'), ('2026/index.html', '../../')):
    s = regroup(rd(T, f), up, None)
    base = re.search(r'<a class="row" href="([^"]*)concerts/">', s)[1]
    s = re.sub(r'A year of [^"]*?, on one page', 'A year of climbing, skiing, running, hiking, biking, lifting, concerts, games, movies, music, books and flights, on one page', s)
    s = re.sub(r'content="Activities, climbing,[^"]*? across 2026"', 'content="Activities, climbing, skiing, running, hiking, biking, lifting, concerts, games, movies, music, books and flights across 2026"', s)
    s, n = re.subn(r'<h1>(?:Ben’s )?2026</h1>', '<h1>Ben’s 2026</h1>', s); assert n == 1      # Ben asked
    s = re.sub(r'(<p class="lede">)[^<]*', r'\1What, and how much, I did this year.', s, count=1)      # Ben's words
    s = s.replace('id="content">Content</h2>', 'id="content">Entertainment</h2>')      # what it was called first
    if 'class="cat"' not in s:
        mo = re.search(r'<div class="mo".*?</div>\n', s, re.S)[0]
        s = s.replace(mo, '<h2 class="cat" id="activities">Activities</h2>\n' + mo, 1)
        s = re.sub(r'(<a class="row".*?<header>)<h2>(.*?)</h2>', r'\1<h3>\2</h3>', s)
        i = s.index('<a class="row" href="%sconcerts/">' % base)
        s = s[:i] + '<h2 class="cat" id="content">Entertainment</h2>\n' + mo + s[i:]
    s = re.sub(r'<a class="row(?: main(?: hrs)?)?" href="[^"]*activities/">.*?</a>\n(?:<script>.*?</script>\n)?', '', s, flags=re.S)
    s = re.sub(r'<div class="subs">.*?<!--/subs-->\n(?:<script>.*?</script>\n)?', '', s, flags=re.S)      # publish.py's all-sports graph, which Ben removed, and our calendar
    s = re.sub(r'<a class="row" href="[^"]*(?:climbing|skiing|running|hiking|biking|lifting|games|books|flights)/">.*?</a>\n', '', s, flags=re.S)
    s = re.sub(r'(id="activities">Activities</h2>\n)<div class="mo".*?</div>\n', r'\1', s, flags=re.S)      # the months are on the graphs themselves
    cal = ('<a class="row main" href="%sactivities/"><div class="cals"><div><header><h3>2026 calendar</h3><p class="cn" data-y="2026">%d days with at least one activity</p></header><div class="key ck">%s</div>%s</div><div class="old">%s</div></div></a>\n' % (base, calendar()[0], ''.join('<span data-s="%d" data-c="%s"><i style="background:var(%s)"></i>%s</span>' % (i, c, c, k) for i, (k, c) in enumerate(SPORTS)), halves(), ''.join(
        '<div><p><b>%d</b><span class="cn" data-y="%d">%d days</span></p>%s</div>' % (y, y, calendar(y)[0], halves(y, False)) for y in (2025, 2024, 2023))))
    i = s.index('<h2 class="cat" id="content">'); s = s[:i] + cal + subs(base) + CAL_JS.replace('LAST', str(yday(D['headline'][0]['through']) + 1)) + '\n' + hours_chart(base) + s[i:]
    F26 = [x for x in FL if x['year'] == 2026]; weekly(F26, 'miles')
    end = ('<a class="row" href="%sbooks/"><header><h3>Books</h3><p>%d books</p></header><div class="bk">%s</div></a>\n'
           % (base, len(BOOKS), ''.join('<div><img src="%s%s" alt="" width="480" height="725" loading="lazy" data-h="%s"><p><b>%s</b><span>%s</span>%s</p></div>' % (up, x['cover'], 'Finished ' + (nice(x['date']) if len(x['date']) == 10 else '{0:%B}'.format(dt.date.fromisoformat(x['date'] + '-01'))), html.escape(x['title']), html.escape(x['author']), stars(x['stars'])) for x in BOOKS)))
    end += hops(base, up, F26)
    s, n = re.subn(r'<a class="row" href="[^"]*music/">.*?</a>', lambda m: music_row(base, up), s, flags=re.S); assert n == 1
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

# Maps come from _tools/maps.py. An outing's map is named sport-date-n, n counting the outings of that sport that day.
MAPS = {**json.loads(rd(HERE, 'maps_past.json')), **json.loads(rd(HERE, 'maps_2026.json'))}
MAP = ('<div id="map"><img><svg viewBox="0 0 1080 540" preserveAspectRatio="xMidYMid slice" aria-hidden="true"></svg><p></p>'
       '<small><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a></small></div>')
CREDIT = ' Maps are drawn from OpenStreetMap roads and trails, by way of Overture Maps, and from <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Terrain Tiles</a>. '
def whole(d): return re.sub(r'([ML])(-?\d+) (-?\d+)(?:L\2 \3(?!\d))+', r'\1\2 \3', re.sub(r'-?\d+\.\d+', lambda m: '%d' % round(float(m[0])), d))      # whole units are plenty at this size, and half the download
def mapped(sport, log, color):                       # per outing: what map.js needs, plus lowest and highest feet
    seen, out = {}, []
    for x in log:
        n = seen[x['date']] = seen.get(x['date'], 0) + 1
        k = '%s-%s-%d' % (sport, x['date'], n); m = MAPS.get(k); r = {}
        if m:
            assert os.path.exists(os.path.join(ROOT, 'images/trackers/maps', k + '.webp')), k
            r = dict(k=k, g=whole(m['d']), c1=color(x)); r.update(dict(u=whole(m['up'])) if m.get('up') else {})
        elif x.get('place') == 'Indoors': r = dict(w='Indoors, so no map')
        elif x.get('place') == 'New Jersey': r = dict(w='No map for New Jersey')
        e = x['elev']
        if e: r['e'] = [min(e), max(e)]
        out.append(r)
    unused = [k for k in MAPS if k.startswith(sport) and k not in {r.get('k') for r in out}]
    assert not unused, unused
    return out
one = lambda n: '%.1f' % n
MO = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
months = ''.join('<span>%s</span>' % m for m in MO)

# ---------- The switch between years, the same as Climbing's ----------
# Each page holds every view and shows one. assets/log.js does the switching and the slider. use() says which years a page has.
VIEWS = ()
def use(*years):
    global VIEWS
    VIEWS = ('all',) + tuple(str(y) for y in years)
SWITCH_CSS = rd(HERE, 'log.css').split('/* switch */\n')[1].split('/* end */')[0]
YEARS = ('2026', '2025', '2024', '2023')               # what the Activities page covers
PAST = json.loads(rd(HERE, 'past.json'))                # 2023 to 2025, from Strava
inview = lambda L, v: [x for x in L if v == 'all' or x['date'][:4] == v]
def top(title):
    return '<div class="top"><h1>%s</h1><div class="years" role="group" aria-label="Year">%s</div></div>' % (title, ''.join(
        '<button type="button" data-year="%s" aria-pressed="%s">%s</button>' % (v, 'true' if v == '2026' else 'false', 'All' if v == 'all' else v) for v in VIEWS))
def views(f, tag='div', cls=''):                        # f(view) is that view's HTML; an empty one is left out
    return ''.join('<%s class="v%s" data-v="%s"%s>%s</%s>\n' % (tag, cls, v, '' if v == '2026' else ' hidden', h, tag) for v, h in ((v, f(v)) for v in VIEWS) if h)
def tot(cells): return ''.join('<div><p>%s</p><b>%s</b><span>%s</span></div>' % c for c in cells)
def dated(L):                                           # all years in order, each knowing its place on the slider
    L = sorted(L, key=lambda x: x['date'])
    for i, x in enumerate(L): x['i'] = i
    return L
def stack(L, size, slot, n):
    """One year's blocks: slot(date) is the column out of n. Returns the tallest column and a function that draws to a given height."""
    at, put = {}, []
    for x in L:
        s, h = slot(x['date']), size(x); put.append((x, s, at.get(s, 0), h)); at[s] = at.get(s, 0) + h
    def draw(top, color, label):
        return ''.join('<button type="button" data-i="%d" style="left:%.3f%%;bottom:%.2f%%;height:%.2f%%;--c:var(%s)" title="%s" aria-label="%s"></button>' % (
            x['i'], s / n * 100, b / top * 100, h / top * 100, color(x), html.escape(label(x)), html.escape(label(x))) for x, s, b, h in put)
    return max(at.values(), default=0), draw
def chart(L, size, color, label, total, bymonth=lambda v: False):      # size(x, view)
    def view(v):
        n, slot = (12, lambda d: int(d[5:7]) - 1) if bymonth(v) else (52, week); w = ' m' if bymonth(v) else ''
        if v != 'all':
            t, draw = stack(inview(L, v), lambda x: size(x, v), slot, n)
            return '<div class="bars%s">%s</div><div class="mo" aria-hidden="true">%s</div>' % (w, draw(t, color, label), months)
        rows = [(y, stack(inview(L, y), lambda x: size(x, v), slot, n)) for y in VIEWS[:0:-1]]; t = max(r[1][0] for r in rows)
        return '<div class="yrs">%s<b></b><div class="mo" aria-hidden="true">%s</div><span></span></div>' % (''.join(
            '<b>%s</b><div class="bars%s">%s</div><span>%s</span>' % (y, w, d(t, color, label), total(y)) for y, (_, d) in rows), months)
    return views(view)
def slider(what, n): return ('<div class="nav"><button type="button" id="prev" aria-label="Previous %s">‹</button><input type="range" id="range" min="0" max="%d" value="%d" aria-label="%s">'
                             '<button type="button" id="next" aria-label="Next %s">›</button><span id="pos"></span></div>') % (what, n - 1, n - 1, what.capitalize(), what)
def keys(L): return '<div class="key">%s</div>' % ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in L)
DH = '<div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>'
total_ = lambda key, v: sum(cmp_[key]['y' + y] for y in YEARS) if v == 'all' else cmp_[key]['y' + v]
def check(L, pre, unit='mi', key='miles'):              # each year has to agree with the Activities page
    for y in YEARS:
        l = inview(L, y); got = (len({x['date'] for x in l}), sum(x[key] for x in l)); want = (cmp_[pre + '_days']['y' + y], cmp_[pre + '_' + unit]['y' + y])
        assert got[0] == want[0] and abs(got[1] - want[1]) < 1.5 * (unit == 'ft') + .11, (pre, y, got, want)
ABROAD = {'Canada', 'Slovenia', 'South Korea', 'Argentina', 'Switzerland'}
def spots(L):
    r = {x['place'].split(', ')[-1] for x in L if x['place']} - {'Indoors'}; a = len(r & ABROAD)
    if not r: return '%d days' % len({x['date'] for x in L})
    return ('%d days, %d states%s' % (len({x['date'] for x in L}), len(r) - a, ', %d countries' % (a + 1) if a else '')).replace(' 1 states', ' 1 state')
def dump(L): return json.dumps(L, ensure_ascii=False, separators=(',', ':'))
def barlist(L, wide='', color=lambda n: '--s-text'):                                # (name, value, text, more to show on hover)
    return ''.join('<div class="mt one%s"%s><span>%s</span><div><i style="width:%.2f%%;background:var(%s)"></i></div><b>%s</b></div>' % (wide, ' data-h="%s"' % html.escape('|'.join([n] + m[0])) if m else '', html.escape(n), x / L[0][1] * 100, color(n), t) for n, x, t, *m in L)

# ---------- Skiing page ----------
def drops(a, th=100):                                   # feet skied: every drop between two lifts
    v, hi, lo = 0, a[0], a[0]
    for x in a[1:]:
        if x < lo: lo = x
        elif x - lo > th:
            v += hi - lo if hi - lo > th else 0; hi = lo = x
        if x > hi and hi - lo <= th: hi = lo = x
    return v + (hi - lo if hi - lo > th else 0)
for x in DAYS: x.setdefault('vert', round(sum(drops(a) for a in x['ft']))); x['elev'] = [min(sum(x['ft'], [])), max(sum(x['ft'], []))]
for x in PAST['ski']: x.update({k: v for k, v in SLOPES[x['date'], x['mountain']].items() if k in ('runs', 'vert', 'mph')})
SKIED = PAST['ski'] + DAYS
have = {(x['date'], x['mountain']) for x in SKIED}
SKIED += [dict(x, elev=None) for k, x in SLOPES.items() if k not in have]            # in Slopes, never on Strava
have = {x['date'] for x in SKIED}
SKIED += [dict(date=c['date'], mountain=None, vert=None, elev=None) for c in D['calendar'] if 'Skiing' in c['what'].split(' · ') and c['date'] not in have and c['date'] != '2024-05-15']      # only on the watch; May 15 2024 is one off-piste run the Activities page doesn't count either
SKIED = dated(SKIED); use(2023, 2024, 2025, 2026)
for y in YEARS:
    l = [x for x in inview(SKIED, y)]
    assert len({x['date'] for x in l}) == cmp_['ski_days']['y' + y], y
    for k, c in (('runs', 'ski_runs'), ('vert', 'ski_vert')):      # 2026 has four December days worked out from Strava, by a slightly different method
        assert abs(sum(x.get(k) or 0 for x in l) - cmp_[c]['y' + y]) <= (0 if y != '2026' else 4 if k == 'runs' else 1500), (y, k, sum(x.get(k) or 0 for x in l), cmp_[c]['y' + y])
shade = lambda d: hill(d['mountain']) if d['mountain'] else '--s-faint'
seasons = {}
for c in D['calendar']:
    if 'Skiing' in c['what'].split(' · '):
        d = dt.date.fromisoformat(c['date']); y = d.year if d.month >= 9 else d.year - 1
        seasons.setdefault(y, []).append(d)
seasons[2022] = [dt.date.fromisoformat(d) for d in EARLY['ski_days']] + seasons[2022]
SPAN = 273                                          # Oct 1 to Jun 30
def season(y):
    ds = sorted(seasons[y])
    assert ds[0] >= dt.date(y, 10, 1) and (ds[-1] - dt.date(y, 10, 1)).days < SPAN, ds
    ticks = ''.join('<i style="left:%.2f%%" title="%s"></i>' % ((d - dt.date(y, 10, 1)).days / SPAN * 100, '{0:%B} {0.day}, {0.year}'.format(d)) for d in ds)
    note = ' so far' if y == max(seasons) else ''
    return '<div class="sn"><span>%d–%02d</span><div>%s</div><b>%d<small>%s</small></b></div>' % (y, (y + 1) % 100, ticks, len(ds), note)
smonths = ''.join('<span style="left:%.2f%%">%s</span>' % (o / SPAN * 100, m) for o, m in ((0, 'Oct'), (31, 'Nov'), (61, 'Dec'), (92, 'Jan'), (123, 'Feb'), (151, 'Mar'), (182, 'Apr'), (212, 'May'), (243, 'Jun')))
many = lambda n, w: '%s %s%s' % (fmt(n), w, '' if n == 1 else 's')
def skihill(m, v):                                      # more about one mountain
    L = [x for x in inview(SKIED, v) if x['mountain'] == m]; r, f, t = sum(x.get('runs') or 0 for x in L), sum(x['vert'] or 0 for x in L), max((x.get('mph') or 0 for x in L), default=0)
    return [many(len({x['date'] for x in L}), 'day')] + (['%s, %s vertical ft' % (many(r, 'run'), fmt(f))] if r else []) + (['Top speed %.0f mph' % t] if t else [])
def skitot(v):
    n, home = len(resorts(v)), sum(r[0] not in NOT_COLORADO for r in resorts(v)); d = total_('ski_days', v)
    return tot([('Runs', fmt(total_('ski_runs', v)), '%d days on snow' % d), ('Vertical feet', fmt(total_('ski_vert', v)), '≈ %.1f Everests, all downhill' % (total_('ski_vert', v) / 29032)),
                ('Miles', fmt(total_('ski_mi', v)), '%.0f a day on average' % (total_('ski_mi', v) / d)), ('Mountains', n, '%d in Colorado, %d elsewhere' % (home, n - home))])
def skiday(x):
    if x['vert'] is None: return 'Only my watch recorded it, so no mountain, runs or vertical'
    if not x['vert']: return 'No runs recorded'
    return '%d run%s  ·  %s vertical ft  ·  %.1f mph top speed' % (x['runs'], '' if x['runs'] == 1 else 's', fmt(x['vert']), x['mph'])
js = dump([dict(d=x['date'], n=x['mountain'] or 'Ski day', t=skiday(x), **g) for x, g in zip(SKIED, mapped('ski', SKIED, shade))])
desc = '%s runs over %s days at %s mountains in 2026, day by day.' % (runs, days, mtns)
body = f'''{top('Ski log')}
{views(skitot, cls=' tot')}
<section id="day" aria-label="One ski day at a time">
  {DH}
  {MAP}
  <div class="ax"><span id="dHi"></span><span><i></i>Run<i class="lift"></i>Lift</span></div>
  {slider('ski day', len(SKIED))}
</section>

<section>
  <h2>Days on snow</h2>
  {chart(SKIED, lambda x, v: max(x['vert'] or 0, 2000), shade, lambda x: '%s, %s' % (x['mountain'] or 'Ski day', nice(x['date'])) + (', %s vertical feet' % fmt(x['vert']) if x['vert'] else ''), lambda y: '%d days' % total_('ski_days', y))}
  {views(lambda v: keys([(n, hill(n)) for n, _, _ in resorts(v)] + [('Mountain not recorded', '--s-faint')] * (v in ('all', '2023'))))}
  <p class="note">One block per day, taller for more vertical feet. Select one to see it above.</p>
</section>

<section>
  <h2>Mountains</h2>
  {views(lambda v: barlist([(*r, skihill(r[0], v)) for r in resorts(v)], color=hill))}
  <p class="note">Days at each one.</p>
</section>

<section class="v" data-v="all" hidden>
  <h2>Season by season</h2>
  <div class="snm" aria-hidden="true">{smonths}</div>
  {''.join(season(y) for y in sorted(seasons, reverse=True))}
</section>

<p class="note src">Runs and vertical come from Slopes, which I started using in March 2023, plus four December 2026 days worked out from Strava. The 11 ski days before that only count as days, and as miles where my watch had them. Maps come from Strava’s GPS, so days that never got there have none.{CREDIT}</p>'''
wr(page('skiing', 'Skiing', 'ski', desc, body, js, 'sport'), T, '2026/skiing/index.html')
wr(rd(HERE, 'log.css'), T, 'assets/log.css')
wr(rd(HERE, 'log.js') + rd(HERE, 'map.js') + rd(HERE, 'sport.js'), T, 'assets/sport.js')
print('skiing: %s runs, %s ft, %s mi, %s days; %d days in all' % (runs, fmt(vert), miles, days, len({x['date'] for x in SKIED})))

# ---------- Running page ----------
pace = lambda x: '%d:%02d' % divmod(round(x['seconds'] / x['miles']), 60)
OLD = [dict(x, name='Run', place='', ft=0, trail=None, elev=None) for x in EARLY['run']]      # Garmin, dates and distance only
RAN = dated(OLD + PAST['run'] + RUNS); use(2017, 2018, 2019, 2023, 2024, 2025, 2026)
KIND[None] = ('No route saved', '--pin6')
check([x for x in RAN if x['trail']], 'trail'); check([x for x in RAN if x['trail']], 'trail', 'ft', 'ft'); check([x for x in RAN if x['trail'] is False], 'roadrun')
def runtot(v):
    L = inview(RAN, v); m, f, s = (sum(x[k] for x in L) for k in ('miles', 'ft', 'seconds'))
    if f == 0: return tot([('Miles', fmt(m), '%.1f a run on average' % (m / len(L))), ('Runs', len(L), spots(L)), ('Longest run', '%.1f<small class="u"> mi</small>' % max(x['miles'] for x in L), nice(max(L, key=lambda x: x['miles'])['date'])),
                               ('Hours', fmt(s / 3600), '%s a mile on average' % pace(dict(seconds=s, miles=m)))])
    trail = sum(x['miles'] for x in L if x['trail'])
    return tot([('Miles', fmt(m), '%s of them on trails' % fmt(trail) if trail else 'All on roads and tracks'), ('Runs', len(L), '%d days' % len({x['date'] for x in L}) if v == 'all' else spots(L)),
                ('Feet climbed', fmt(f), 'Since 2023' if v == 'all' else '≈ %.1f Everests' % (f / 29032)), ('Hours', fmt(s / 3600), '%s a mile on average' % pace(dict(seconds=s, miles=m)))])
# Ben: Sage, Eagle and Left Hand are part of Boulder Valley Ranch. Left Hand Canyon is somewhere else.
TRAILS = [('Mesa Trail', r'(?<!Marshall )Mesa'), ('Boulder Valley Ranch', r'Boulder Valley Ranch|Sage|Eagle|Left Hand(?! Canyon)'), ('North Sky', 'North Sky'), ('Boulder Creek and Canyon', r'(?<!South )Boulder (?:Creek|Canyon)'),
          ('Chapman', 'Chapman'), ('Bluestem', 'Bluestem'), ('Lions Lair', 'Lions Lair'), ('Tenderfoot', 'Tenderfoot'),
          ('Doudy Draw', 'Doudy Draw'), ('Switzerland Trail', 'Switzerland'), ('Walker Ranch', 'Walker Ranch')]
def ran(n, v):                                          # more about one trail
    L = [x for x in inview(RAN, v) if re.search(dict(TRAILS)[n], x['name'].replace('Davidson Mesa', ''))]; b = max(L, key=lambda x: x['miles'])
    return ['%d runs, %.0f miles in all' % (len(L), sum(x['miles'] for x in L)), 'Longest: %s, %.1f miles' % (b['name'], b['miles']), 'Last run %s' % nice(L[-1]['date']) + (', ' + L[-1]['date'][:4] if v == 'all' else '')]
def trails(v):
    if v not in ('all', '2026'): return ''                           # most of that year's trail runs have no trail in the name
    n = sorted(((sum(bool(re.search(p, x['name'].replace('Davidson Mesa', ''))) for x in inview(RAN, v)), -i, n) for i, (n, p) in enumerate(TRAILS)), reverse=True)
    return '\n  <h2>Most-run trails</h2>\n  %s\n  <p class="note">A run over several trails counts for each one.%s</p>\n' % (
        barlist([(n, c, str(c), ran(n, v)) for c, _, n in n if c >= 3]), ' Many runs before 2026 don’t name their trail, so they aren’t in here.' if v == 'all' else '')
desc = '%d miles over %d runs in 2026, run by run.' % (round(rmiles), len(RUNS))
body = f'''{top('Run log')}
{views(runtot, cls=' tot')}
<section id="day" aria-label="One run at a time">
  {DH}
  {MAP}
  <div class="ax"><span id="dHi"></span><span id="dPl"></span></div>
  {slider('run', len(RAN))}
</section>

<section>
  <h2>Every run</h2>
  {chart(RAN, lambda x, v: x['miles'], lambda x: KIND[x['trail']][1], lambda x: '%s, %s, %.1f miles' % (x['name'], nice(x['date']), x['miles']), lambda y: '%s mi' % fmt(sum(x['miles'] for x in inview(RAN, y))))}
  {views(lambda v: keys([KIND[k] for k in (True, False, None) if any(x['trail'] is k for x in inview(RAN, v))]))}
  <p class="note">One block per run, taller for more miles. Select one to see it above.</p>
</section>

{views(trails, 'section')}
<p class="note src">Runs come from Strava since April 2023. Runs from July 2017 to May 2019 come from an old Garmin and have no routes, places or elevation. I have nothing for 2020 to 2022 except one short run. Paces use moving time.{CREDIT}Runs that start or end near home are cut short on the map.</p>'''
def outing(x, t, g): return dict(d=x['date'], n=x['name'], p=x['place'], t='%.1f miles  ·  ' % x['miles'] + ('%s ft climbed  ·  ' % fmt(x['ft']) if round(x['ft']) else '') + t, **({'c': x['photos']} if x.get('photos') else {}), **g)
rjs = dump([outing(x, pace(x) + ' /mi', g) for x, g in zip(RAN, mapped('run', RAN, lambda x: KIND[x['trail']][1]))])
wr(page('running', 'Running', 'running', desc, body, rjs, 'sport'), T, '2026/running/index.html')
print('running:', {y: '%d runs, %.1f mi' % (len(inview(RAN, y)), sum(x['miles'] for x in inview(RAN, y))) for y in VIEWS[1:]})

# ---------- Hiking page ----------
for x in HIKES: x['hi'] = max(x['elev'] or [0])
HIKED = dated(EARLY['hike'] + PAST['hike'] + HIKES); use(2022, 2023, 2024, 2025, 2026)
check(HIKED, 'hike'); check(HIKED, 'hike', 'ft', 'ft')
for t in D['overnight_trips']:
    t['days'] = [x for x in HIKED if x['trip'] == t['trip'] and x['date'][:4] == t['year']]
    assert t['days'] and t['days'][0]['date'] == t['start'], t['trip']
assert sum(bool(x['trip']) for x in HIKED) == sum(len(t['days']) for t in D['overnight_trips'])
def hiketot(v):
    L = inview(HIKED, v); m, f, s = (sum(x[k] for x in L) for k in ('miles', 'ft', 'seconds')); n = [t for t in D['overnight_trips'] if v in ('all', t['year'])]
    far = max(L, key=lambda x: x['miles'])
    if v != '2022': assert sum(int(t['nights']) for t in n) == total_('nights', v)
    return tot([('Feet climbed', fmt(f), '≈ %.1f Everests' % (f / 29032)), ('Miles', fmt(m), '%s hours moving' % fmt(s / 3600)), ('Hikes', len(L), spots(L)),
                ('Nights out', total_('nights', v), '%d backpacking%s trips' % (len(n), ' and hut' if any('hut' in t['trip'] for t in n) else '')) if n else ('Longest hike', '%.1f<small class="u"> mi</small>' % far['miles'], far['name'])])

# Overnight trips, every day joined end to end, all of a year at one scale
def trips(v):
    if v in ('all', '2022'): return ''
    TS = sorted((t for t in D['overnight_trips'] if t['year'] == v), key=lambda t: t['start'])
    for t in TS:
        e = [f for x in t['days'] for f in x['elev']]; t['lo'], t['hi'] = min(e), max(x['hi'] for x in t['days'])
    long_, tall = max(sum(x['miles'] for x in t['days']) for t in TS), max(t['hi'] - t['lo'] for t in TS)
    return '\n  <h2>Nights out</h2>\n  %s\n  <p class="note">All drawn to the same scale. Shading changes with each day.%s</p>\n' % (
        ''.join(trip(t, long_, tall) for t in TS), ' The Northern Indian Peaks loop is one recording.' if v == '2025' else '')
def trip(t, long_, tall):
    at, svg = 0, ''
    H = round((t['hi'] - t['lo']) / tall * 150 + 6)
    total = sum(x['miles'] for x in t['days'])
    for n, x in enumerate(t['days']):
        pts = 'L'.join('%.1f %.1f' % ((at + x['miles'] * j / (len(x['elev']) - 1)) / total * 1000, H - 2 - (f - t['lo']) / tall * 150) for j, f in enumerate(x['elev']))
        x0, x1 = at / total * 1000, (at + x['miles']) / total * 1000
        svg += '<path class="fill%s" d="M%.1f %dL%sL%.1f %dZ"/><path d="M%s"/>' % (' alt' if n % 2 else '', x0, H, pts, x1, H, pts)
        at += x['miles']
    links = list(dict.fromkeys(x['photos'] for x in t['days'] if x.get('photos')))
    a = dt.date.fromisoformat(t['start']); b = max(dt.date.fromisoformat(t['days'][-1]['date']), a + dt.timedelta(int(t['nights'])))
    when = '{0:%B} {0.day} to {1}'.format(a, b.day if a.month == b.month else '{0:%B} {0.day}'.format(b))
    pics = ''.join('<a href="../../../%s/"><img src="../../../%s" alt="Photos from %s" width="400" height="600" loading="lazy"></a>' % (c, COVER[c][1], html.escape(COVER[c][0])) for c in links)
    return ('<div class="trip"><div class="ti"><h3>%s</h3><p>%s · %s · %s night%s</p>'
            '<svg viewBox="0 0 1000 %d" preserveAspectRatio="none" style="width:%.1f%%;height:%dpx" role="img" aria-label="Elevation, %s to %s feet" data-prof="%s">%s</svg>'
            '<p>%.1f miles, %s ft climbed, high point %s ft</p></div><div class="pics">%s</div></div>') % (
        html.escape(t['trip']), html.escape(t['where']), when, t['nights'], '' if t['nights'] == '1' else 's', H, total / long_ * 100, H,
        fmt(t['lo']), fmt(t['hi']), html.escape(dump(dict(lo=t['lo'], tall=tall, h=H, miles=round(total, 2), days=[('Day %d, ' % (n + 1) if len(t['days']) > 1 else '') + nice(x['date']) for n, x in enumerate(t['days'])]))), svg, total, fmt(sum(x['ft'] for x in t['days'])), fmt(t['hi']), pics)
COVER = {}
for l in rd(ROOT, 'site-config.js').splitlines():
    f = {k: a or b for k, a, b in re.findall(r"""(\w+):\s*(?:'([^']*)'|"([^"]*)")""", l)}
    if 'cover' in f: COVER[f['id']] = (f['shortLabel'], f['cover'])
assert all(x['photos'] in COVER for x in HIKES if x['photos'])
def highs(v):
    L = inview(HIKED, v)
    best = {x['trip'] or x['name']: x for x in sorted(L, key=lambda x: x.get('hi') or 0)}      # one per trip
    best = sorted(best.items(), key=lambda p: -(p[1].get('hi') or 0))[:10]
    best = [b for b in best if b[1].get('hi')]
    return barlist([(n, x['hi'], fmt(x['hi']), ['%s ft above sea level' % fmt(x['hi']), nice(x['date']) + ', ' + x['date'][:4], '%.1f miles, %s ft climbed' % (x['miles'], fmt(x['ft']))]) for n, x in best], ' wide') + '<p class="note">Feet above sea level. Each place counts once.%s</p>' % (
        ' Chihuahua Lake isn’t ranked, since it has no elevation recorded.' if v in ('all', '2026') else '')
assert [x['name'] for x in HIKES if not x['elev']] == ['Chihuahua Lake']
desc = '%d hikes, %s feet climbed and %d nights out in 2026, hike by hike.' % (len(HIKES), fmt(hft), nights)
body = f'''{top('Hike log')}
{views(hiketot, cls=' tot')}
<section id="day" aria-label="One hike at a time">
  {DH}
  {MAP}
  <div class="ax"><span id="dHi"></span><span id="dPl"></span></div>
  {slider('hike', len(HIKED))}
  <p class="ph"><a id="dPh" href="../../../">See the photos</a></p>
</section>

<section>
  <h2>Every hike</h2>
  {chart(HIKED, lambda x, v: x['ft'], lambda x: HKIND[bool(x['trip'])][1], lambda x: '%s, %s, %s feet climbed' % (x['name'], nice(x['date']), fmt(x['ft'])), lambda y: '%s ft' % fmt(sum(x['ft'] for x in inview(HIKED, y))))}
  {views(lambda v: keys([HKIND[k] for k in (False, True) if any(bool(x['trip']) is k for x in inview(HIKED, v))]))}
  <p class="note">One block per hike, taller for more climbing. Select one to see it above.</p>
</section>

{views(trips, 'section')}
<section>
  <h2>Highest points</h2>
  {views(highs)}
</section>

<p class="note src">Hikes come from Strava since April 2023. The 2022 ones and Chihuahua Lake come from my Apple Watch, and the watch only mapped the way down on Longs Peak Trail. The recording of Mount Massive stopped partway, so its miles and feet are short. Elevations before 2026 come from terrain data along the route.{CREDIT}</p>'''
def dur(s):
    h, m = divmod(round(s / 60), 60)
    return ('%d h %d min' % (h, m) if h else '%d min' % m) + ' moving'
hjs = dump([outing(x, dur(x['seconds']), g) for x, g in zip(HIKED, mapped('hike', HIKED, lambda x: HKIND[bool(x['trip'])][1]))])
wr(page('hiking', 'Hiking', 'hiking', desc, body, hjs, 'sport'), T, '2026/hiking/index.html')
print('hiking:', {y: '%d hikes, %.1f mi' % (len(inview(HIKED, y)), sum(x['miles'] for x in inview(HIKED, y))) for y in VIEWS[1:]})

# ---------- Biking page ----------
OLDER = [dict(x, kind='road', elev=None) for x in EARLY['ride']]      # Garmin and Apple Watch, plus the one Strava ride of 2022 that isn't marked e-bike. Ben says to count them all as regular rides
RODE = dated(OLDER + PAST['ride'] + RIDES); use(2019, 2020, 2021, 2022, 2024, 2025, 2026)
for k, pre in (('mountain', 'mtb'), ('gravel', 'gravel'), ('road', 'road')): check([x for x in RODE if x['kind'] == k], pre)
def ridetot(v):
    L = inview(RODE, v); m, f, s = (sum(x[k] for x in L) for k in ('miles', 'ft', 'seconds'))
    return tot([('Miles', fmt(m), (lambda k: 'Road, gravel and mountain' if 'gravel' in k else 'Road and mountain' if 'mountain' in k else 'All on roads')({x['kind'] for x in L})), ('Rides', len(L), spots(L)),
                ('Feet climbed', fmt(f), 'Chairlifts not counted' if v == '2026' else 'Not recorded before July 2021' if v in ('all', '2021') else '%s a ride on average' % fmt(f / len(L))) if f else ('Longest ride', '%.1f' % max(x['miles'] for x in L), 'Miles'),
                ('Hours', fmt(s / 3600), '%.1f mph on average' % (m / s * 3600))])
def kinds(v):
    out = ''
    for k in BKIND:
        L = [x for x in inview(RODE, v) if x['kind'] == k]
        if not L: continue
        m, h = sum(x['miles'] for x in L), sum(x['seconds'] for x in L) / 3600
        rows = [('Rides', len(L)), *([('Feet climbed', fmt(sum(x['ft'] for x in L)))] if any(x['ft'] for x in L) else []), ('Hours', '%.1f' % h), ('Average speed', '%.1f mph' % (m / h)), ('Longest', '%.1f mi' % max(x['miles'] for x in L))]
        out += '<div><p><i style="background:var(%s)"></i>%s</p><b>%.0f<small> mi</small></b><dl>%s</dl></div>' % (BKIND[k][1], BKIND[k][0], m, ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % r for r in rows))
    return out
desc = '%d miles of road, gravel and mountain biking over %d rides in 2026.' % (round(bmiles), len(RIDES))
body = f'''{top('Bike log')}
{views(ridetot, cls=' tot')}
<section id="day" aria-label="One ride at a time">
  {DH}
  {MAP}
  <div class="ax"><span id="dHi"></span><span id="dPl"></span></div>
  {slider('ride', len(RODE))}
  <p class="ph"><a id="dPh" href="../../../">See the photos</a></p>
</section>

<section>
  <h2>Mountain, gravel, road</h2>
  {views(kinds, cls=' kinds')}
</section>

<section>
  <h2>Every ride</h2>
  {chart(RODE, lambda x, v: x['miles'], lambda x: BKIND[x['kind']][1], lambda x: '%s, %s, %.1f miles' % (x['name'], nice(x['date']), x['miles']), lambda y: '%s mi' % fmt(sum(x['miles'] for x in inview(RODE, y))))}
  {bkey}
  <p class="note">One block per ride, taller for more miles. Select one to see it above.</p>
</section>

<p class="note src">Rides come from Strava since June 2024, and mostly from an old Garmin and my Apple Watch before that, with no routes. 2023 was all e-bike, which isn’t counted here.{CREDIT}Rides that start or end near home are cut short on the map.</p>'''
bjs = dump([outing(x, '%.1f mph  ·  %s' % (x['miles'] / x['seconds'] * 3600, BKIND[x['kind']][0]), g) for x, g in zip(RODE, mapped('ride', RODE, lambda x: BKIND[x['kind']][1]))])
wr(page('biking', 'Biking', 'biking', desc, body, bjs, 'sport'), T, '2026/biking/index.html')
print('biking:', {y: '%d rides, %.1f mi' % (len(inview(RODE, y)), sum(x['miles'] for x in inview(RODE, y))) for y in VIEWS[1:]})

# ---------- Lifting page: minutes exist only for 2026, so other years count days ----------
lh = D['sport']['Lifting'][-1]
LIFTED, past = list(LIFTS), {c['date']: c['what'].split(' · ') for c in D['calendar'] if c['year'] != '2026'}
for x in EARLY['lift']:                                 # Apple Health: every session's minutes since July 2021
    rest = x['also'] if 'also' in x else [k for k in past[x['date']] if k != 'Lifting']
    y = dict(date=x['date'], kind='other' if rest else 'only', also='Also ' + ' and '.join(rest).lower() if rest else 'Only lifting')
    if x['min'] <= 180: y['min'] = x['min']             # longer than that, the watch was left running
    LIFTED.append(y)
LIFTED = dated(LIFTED); use(2021, 2022, 2023, 2024, 2025, 2026)
for y in YEARS: assert len(inview(LIFTED, y)) == cmp_['lift_days']['y' + y], y
def lifttot(v):
    L = inview(LIFTED, v); w = len({(x['date'][:4], week(x['date'])) for x in L}); M = [x['min'] for x in L if 'min' in x]
    n = sum(52 - (week(LIFTED[0]['date']) if y == '2021' else 0) for y in (VIEWS[1:] if v == 'all' else [v]))
    return tot([('Days', len(L), 'Since July 2021' if v in ('all', '2021') else '%.0f%% of the year' % (len(L) / 365 * 100)), ('Hours', fmt(sum(M) / 60), 'Rests included'),
                ('Average session', '%d<small class="u"> min</small>' % round(sum(M) / len(M)), '%d were 45 minutes or longer' % sum(m >= 45 for m in M)), ('Weeks with a lift', w, 'Out of %d' % n)])
assert abs(sum(x['min'] for x in LIFTS) / 60 - lh) < .6
lchart = chart(LIFTED, lambda x, v: x.get('min', 45), lambda x: LKIND[x['kind']][1], lambda x: nice(x['date']) + (', %d minutes' % x['min'] if 'min' in x else ''), lambda y: '%d days' % len(inview(LIFTED, y)))
desc = '%d lifting days and %d hours in 2026, session by session.' % (len(LIFTS), round(lh))
body = f"""{top('Lift log')}
{views(lifttot, cls=' tot')}
<section id="day" class="one" aria-label="Every session">
  {lchart}
  {lkey}
  <p class="note">One block per session, taller for longer.</p>
</section>

<p class="note src">Sessions come from Apple Health, then from Strava once that export ends. They record time only, so there are no exercises or weights. Two sessions in here have no length, because I left the watch running.</p>"""
ljs = dump([dict(d=x['date'], n=nice(x['date']), t=('%d minutes  ·  ' % x['min'] if 'min' in x else 'Length not recorded  ·  ') + x['also']) for x in LIFTED])
wr(page('lifting', 'Lifting', 'lifting', desc, body, ljs, 'lifting'), T, '2026/lifting/index.html')
SWITCH_JS = '''// Only the switch between years: no slider, since pointing at a piece already says everything (Ben)
(function(){var b=document.querySelectorAll('[data-year]');b.forEach(function(x){x.onclick=function(){var y=logPage.year=x.dataset.year;
document.querySelectorAll('[data-v]').forEach(function(e){e.hidden=e.dataset.v!==y});b.forEach(function(o){o.setAttribute('aria-pressed',o===x)})}})})();
function logPage(){}logPage.year='2026';\n'''
wr(SWITCH_JS, T, 'assets/lifting.js')
print('lifting: %d days, %.1f h; %d days in all' % (len(LIFTS), lh, len(LIFTED)))

# ---------- Games page ----------
GM = dated(GAMES); use(*sorted({x['date'][:4] for x in GM}))
def gametot(v):
    L = inview(GM, v); sp = count_(x['sport'] for x in L); st = count_(x['venue'] for x in L); H = [x for x in L if x['home'] is not None]
    won = sum(x['teams'][x['home']][2] > x['teams'][1 - x['home']][2] for x in H); big = max(L, key=lambda x: abs(x['teams'][0][2] - x['teams'][1][2])); hi, lo = sorted(big['teams'], key=lambda t: -t[2])
    abroad = {x['place'].split(', ')[-1] for x in L} & {'England', 'Italy', 'Spain', 'France', 'Portugal'}
    return tot([('Games', len(L), ', '.join('%d %s' % (n, k.lower()) for k, n in sp)), ('Stadiums', len(st), 'In %d countries' % (len(abroad) + any(x['place'].split(', ')[-1] not in abroad for x in L)) if abroad else '%s, %d time%s' % (st[0][0], st[0][1], 's' * (st[0][1] > 1))),
                ('Home team won', won, 'Out of %d' % len(H)), ('Biggest win', '%d–%d' % (hi[2], lo[2]), '%s over %s' % (hi[1], lo[1]))])
def shelf(v):
    if v != 'all': return '<div class="tks">%s</div>' % ''.join(ticket(x) for x in reversed(inview(GM, v)))
    return ''.join('<h3 class="ty">%s</h3><div class="tks">%s</div>' % (y, ''.join(ticket(x) for x in reversed(inview(GM, y)))) for y in VIEWS[:0:-1])
def often(L, what):
    c = count_(L)[:8]; return '<div>%s</div>' % ''.join('<div class="mt one" data-h="%s|%d games"><span>%s</span><div><i style="width:%.1f%%"></i></div><b>%d</b></div>' % (html.escape(k), n, html.escape(k), 100 * n / c[0][1], n) for k, n in c)
G26 = inview(GM, '2026'); desc = '%d games I went to in 2026, with the score of each, and every one since 2006.' % len(G26)
body = f"""{top('Game log')}
{views(gametot, cls=' tot')}
<section aria-label="Every game">
{views(shelf)}</section>
<div class="v" data-v="all" hidden><section><h2>Stadiums I went to most</h2>{often([x['venue'] for x in GM], 'stadium')}</section>
<section><h2>Teams I saw most</h2>{often([t[1] + (' football' if x['sport'] == 'Football' and x['league'] == 'College' else ' basketball' if x['league'] == 'College' and x['sport'] == 'Basketball' else '') for x in GM for t in x['teams']], 'team')}</section></div>
<p class="note src">Each ticket has the home team’s colors. Stadiums go by their current names.</p>"""
wr(page('games', 'Games', 'game', desc, body, '0', 'games'), T, '2026/games/index.html')
wr(SWITCH_JS, T, 'assets/games.js')
print('games: %d in 2026, %d in all' % (len(G26), len(GM)))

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
city = lambda k: AIR['airports'][k][0]
FL = dated(FL); use(*sorted({x['year'] for x in FL}))
route = lambda x: tuple(sorted((x['a'], x['b'])))
pairs = count_(route(x) for x in FL); ports = count_(k for x in FL for k in (x['a'], x['b']))
at = {k: i for i, (k, _) in enumerate(pairs)}
curve = {k: arc(*k) for k, _ in pairs}
flown = lambda test: ' '.join(sorted({x['date'][:4] for x in FL if test(x)}))
on = {k: flown(lambda x: route(x) == k) for k, _ in pairs}
def flew(test):
    L = [x for x in FL if test(x)]; n = sum(x['year'] == 2026 for x in L)
    return '%d flight%s since 2017, %s in 2026' % (len(L), '' if len(L) == 1 else 's', n or 'none')
arcs = ''.join('<path class="rt" data-in="%s" data-r="%d" d="%s"/>' % (on[k], at[k], curve[k]) for k, _ in reversed(pairs))
hits = ''.join('<path class="hit" data-in="%s" data-r="%d" d="%s"><title>%s – %s|%s</title></path>' % (on[k], at[k], curve[k], city(k[0]), city(k[1]), html.escape(flew(lambda x: route(x) == k) + '|%s miles each way' % fmt(next(x['miles'] for x in FL if route(x) == k)))) for k, _ in reversed(pairs))
dots = ''.join('<circle data-in="%s" data-k="%s" cx="%.1f" cy="%.1f" r="2.2"><title>%s|%s</title></circle>' % (flown(lambda x: k in (x['a'], x['b'])), k, *sky(*AIR['airports'][k][2:]), city(k), flew(lambda x: k in (x['a'], x['b']))) for k, _ in ports)
def flytot(v):
    L = inview(FL, v); m, h = sum(x['miles'] for x in L), sum(x['hours'] for x in L); p = {k for x in L for k in (x['a'], x['b'])}
    return tot([('Miles', fmt(m), '%.1f times around the Earth' % (m / 24901)), ('Flights', len(L), 'On %d airlines' % len({x['line'] for x in L} - {''})),
                ('Hours', fmt(h), '%.0f full days, gate to gate' % (h / 24)), ('Airports', len(p), 'In %d countries' % len({country(k) for k in p}))])
fday = lambda x: nice(x['date']) if len(x['date']) == 10 else '{0:%B} {0.year}'.format(dt.date.fromisoformat(x['date'] + '-01'))
zooms = [('World', '0 0 1080 500'), ('North America', '330 60 360 166.7'), ('Europe', '640 54 240 111.1')]
fjs = dump([dict(d=x['date'], n='%s to %s' % (city(x['a']), city(x['b'])), t='%s miles  ·  %.1f hours' % (fmt(x['miles']), x['hours']) + ('  ·  ' + x['line'] if x['line'] else ''), r=at[route(x)], a=x['a'], b=x['b'], c=fkind(x)[1]) for x in FL])
F26 = inview(FL, '2026'); fm = sum(x['miles'] for x in F26)
desc = '%d flights and %s miles in 2026, one by one on a map.' % (len(F26), fmt(fm))
body = f"""{top('Flight log')}
{views(flytot, cls=' tot')}
<section id="day" aria-label="One flight at a time">
  {DH}
  <svg id="sky" viewBox="0 0 1080 500" role="img" aria-label="Map of every route I flew"><path class="land" d="{AIR['land']}"/>{arcs}<path id="now" pathLength="1"/>{hits}{dots}</svg>
  <div class="ax"><div class="tabs">{''.join('<button type="button" data-view="%s" aria-pressed="%s">%s</button>' % (v, 'true' if i == 0 else 'false', n) for i, (n, v) in enumerate(zooms))}</div></div>
  {slider('flight', len(FL))}
</section>

<section>
  <h2>Every flight</h2>
  {chart(FL, lambda x, v: x['miles'], lambda x: fkind(x)[1], lambda x: '%s to %s, %s, %s miles' % (city(x['a']), city(x['b']), fday(x), fmt(x['miles'])), lambda y: '%d flight%s' % (len(inview(FL, y)), '' if len(inview(FL, y)) == 1 else 's'), lambda v: v != '2026')}
  {keys(FKIND.values())}
  <p class="note">One block per flight, taller for more miles. Select one to see it above.</p>
</section>

<p class="note src">Put together from airline and booking emails, starting in June 2017, plus two I remembered, so a few flights may be missing. Counted through {nice(AIR['through'])}. Miles are the shortest path between airports. Hours are scheduled gate to gate, and estimated from distance for a handful of flights before 2026.</p>"""
wr(page('flights', 'Flights', 'flight', desc, body, fjs, 'flights'), T, '2026/flights/index.html')
wr(rd(HERE, 'log.js') + rd(HERE, 'flights.js'), T, 'assets/flights.js')
print('flights: %d in 2026, %s mi; %d in all, %s mi' % (len(F26), fmt(fm), len(FL), fmt(sum(x['miles'] for x in FL))))

# ---------- Concerts page: the same switch ----------
s = rd(T, '2026/concerts/index.html')
use(*sorted(set(re.findall(r'"y": ?"(\d{4})"', s))))
s = re.sub(r'<header>(?:<h1>Concerts</h1>|<div class="top">.*?</div></div>)', lambda m: '<header>' + top('Concerts'), s, count=1)
s = s.replace('<h2>The year, night by night</h2>', '<h2>Night by night</h2>'); assert 'class="years"' in s and '<h2>Night by night</h2>' in s
wr(s, T, '2026/concerts/index.html'); wr(rd(HERE, 'concerts.js'), T, 'assets/concerts.js')
c = rd(T, 'assets/concerts.css').split('\n/* switch')[0].rstrip('\n')
assert len(VIEWS) > 5, VIEWS
wr(c + '\n/* switch (_tools/sports.py) */\n' + SWITCH_CSS + '[hidden]{display:none!important}.list.long time{font-size:12px}\n', T, 'assets/concerts.css')

# ---------- Climbing page: 2023 and 2024, which have days and gym time but no pitches ----------
s = rd(T, '2026/climbing/index.html')
if 'id="y-2023"' not in s:
    a = '        <button id="y-2025"'; assert s.count(a) == 1
    s = s.replace(a, ''.join('        <button id="y-%d" data-year="%d" aria-pressed="false">%d</button>\n' % (y, y, y) for y in (2023, 2024)) + a)
    a = 'function render(){\n  const d = filtered();\n'; assert s.count(a) == 1
    s = s.replace(a, """function renderNoPitches(){
  const o = daySets(), out = Object.keys(o.out).length, gym = Object.keys(o.ind), min = gym.reduce(function(s, k){ return s + INDOOR[k]; }, 0);
  const crags = new Set(EARLY.filter(function(e){ return e.Date.slice(0, 4) === year; }).map(function(e){ return e.Crag; })).size;
  document.getElementById('headline').innerHTML = [['Days climbing', out + gym.length, year === '2023' ? 'Starting in June' : 'Inside and out'], ['Outside', out, 'At ' + crags + ' crags'],
    ['Indoor days', gym.length, 'No outdoor climbing'], ['Indoor hours', Math.round(min / 60), Math.round(min / gym.length) + ' minutes a session']].map(function(h){
    return '<div class="hl"><div class="k">' + h[0] + '</div><div class="v">' + h[1] + '</div><div class="d">' + h[2] + '</div></div>'; }).join('');
  document.getElementById('tiles').innerHTML = '<div>I started logging pitches in 2025, so there are no grades or routes for this year.</div>';
}
""" + a + """  document.querySelector('.wrap').classList.toggle('nolog', !d.length);
  if (!d.length) { drawTopo(); renderDow(); renderGoal(); renderNoPitches(); renderStates(d); renderCalendar(d); return; }
""")
    wr(s, T, '2026/climbing/index.html')
# Pitches by week and grade, in the log's order. It was on the year page until the calendar became the main graph there.
s = rd(T, '2026/climbing/index.html')
if 'id="weeksPanel"' not in s:
    a = '  <section class="panel">\n    <div class="sec-head"><h2>Grade distribution</h2>'; assert s.count(a) == 1
    s = s.replace(a, """  <section class="panel" id="weeksPanel"><div class="sec-head"><h2>Pitches by week</h2><span class="sec-sub">One block per pitch, in the order I logged them, first at the bottom</span></div>
    <div class="legend wk-key">%s</div><div id="weeks"></div></section>

""" % ''.join('<span><i style="background:var(--k%d)"></i>%s</span>' % (i, n) for i, n in enumerate(GKIND)) + a)
    a = 'function renderGrades(d){'; assert s.count(a) == 1
    s = s.replace(a, """function renderWeeks(d){
  const by = {};
  d.forEach(function(c){
    const w = Math.min(51, Math.floor((Date.parse(c.Date) - Date.UTC(+c.Year, 0, 1)) / 6048e5)), y = by[c.Year] = by[c.Year] || {}, m = c.Grade.match(/^5\\.(\\d+)[+-]?([a-d]?)/);
    const k = !m ? -1 : +m[1] < 8 ? 0 : +m[1] < 10 ? 1 : +m[1] > 10 ? 4 : m[2] === 'c' || m[2] === 'd' ? 3 : 2;
    (y[w] = y[w] || []).push('<b style="background:var(' + (k < 0 ? '--s-faint' : '--k' + k) + ')" title="' + esc([c.Name, c.Grade + ', ' + c.Ascent.toLowerCase() + (c.Completed === 'N' ? ', didn\u2019t finish' : ''), c.Crag, fmtDate(c.Date, {month:'long', day:'numeric', year:'numeric'})].join('|')) + '"></b>');
  });
  const ys = Object.keys(by).sort().reverse(), top = Math.max.apply(null, ys.map(function(y){ return Math.max.apply(null, Object.values(by[y]).map(function(a){ return a.length; })); }));
  document.getElementById('weeks').innerHTML = ys.map(function(y){
    let h = ''; for (let w = 0; w < 52; w++) h += '<span>' + (by[y][w] || []).join('') + '</span>';
    return (ys.length > 1 ? '<p>' + y + '</p>' : '') + '<div class="wk" style="height:' + (top * 9 + 1) + 'px">' + h + '</div>';
  }).join('') + '<div class="wk-mo">' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'].map(function(m){ return '<span>' + m + '</span>'; }).join('') + '</div>';
}

""" + a)
    a = '  renderGrades(d); renderDonuts(d);'; assert s.count(a) == 1
    s = s.replace(a, '  renderWeeks(d); renderGrades(d); renderDonuts(d);')
    wr(s, T, '2026/climbing/index.html')
c = rd(T, 'assets/climbing.css').split('\n/* years without pitches')[0].rstrip('\n')
wr(c + '\n/* years without pitches (_tools/sports.py) */\n.nolog #latest,.nolog .panel:has(canvas),.nolog .panel:has(#areas),.nolog .panel:has(#favs),.nolog #weeksPanel{display:none}.wk{display:grid;grid-template-columns:repeat(52,1fr);gap:2px;border-bottom:1px solid var(--s-line)}.wk span{display:flex;flex-direction:column-reverse;gap:1px}.wk b{display:block;height:8px}#weeks p{font-size:13px;color:var(--s-dim);margin-top:18px}.wk-mo{display:grid;grid-template-columns:repeat(12,1fr);margin-top:8px;font-size:11px;color:var(--s-faint)}.legend.wk-key i{width:9px;height:9px}.toggle{flex-wrap:wrap}\n', T, 'assets/climbing.css')

# ---------- What happened each day, for the calendars on the year page and the Activities page ----------
OTHERS = json.loads(rd(HERE, 'others.json'))            # e-bike miles, and minutes of everything without its own page
num = lambda n: ('%.1f' % n).removesuffix('.0')
long_ = lambda m: '%d min' % m if m < 60 else '%d h' % (m / 60) if m % 60 == 0 else '%d h %d min' % divmod(m, 60)
WHERE = {                                               # names the rules below would get wrong
    'Treadmill': 'on the treadmill', 'Teller Farms': 'at Teller Farms', 'Druid Arch': 'to Druid Arch', 'Royal Arch': 'to Royal Arch', 'Mallory Cave': 'to Mallory Cave', 'Ouzel Lake': 'to Ouzel Lake',
    'Yoho Lake': 'to Yoho Lake', 'Ptarmigan Lake': 'to Ptarmigan Lake', 'Twin Cones via Second Creek': 'up Twin Cones via Second Creek', 'Woods Quarry': 'to Woods Quarry', 'DeCaLiBron': 'on the DeCaLiBron loop',
    'Lake Louise': 'at Lake Louise', 'Crater Lakes': 'to Crater Lakes', 'Sky Pond': 'to Sky Pond', 'Emerald Lake': 'at Emerald Lake', 'Caribou Lake via Arapaho Pass': 'to Caribou Lake via Arapaho Pass',
    'Emerald Lake and Lake Haiyaha': 'to Emerald Lake and Lake Haiyaha', 'Mills, Haiyaha, Dream and Emerald Lakes': 'to Mills, Haiyaha, Dream and Emerald Lakes', 'Lake Haiyaha boulders': 'to the Lake Haiyaha boulders',
    'Squamish boulders': 'to the Squamish boulders', 'Never Winter Wall': 'to Never Winter Wall', 'Rifle Falls': 'to Rifle Falls', 'Chorrillo del Salto': 'to Chorrillo del Salto', 'Perito Moreno Glacier': 'at Perito Moreno Glacier',
    'Loma del Pliegue Tumbado': 'up Loma del Pliegue Tumbado', 'Ojstrica': 'up Ojstrica', 'Mireuksan': 'up Mireuksan', 'The Chief, all three peaks': 'up all three peaks of the Chief', 'First and Second Flatirons': 'up the First and Second Flatirons',
    'Green Mountain West Ridge': 'up Green Mountain’s West Ridge', 'New Saddle via E.M. Greenman': 'to New Saddle via E.M. Greenman', 'Twin Lakes from Chicago Basin': 'to Twin Lakes from Chicago Basin', 'Lake Louise, Plain of Six Glaciers and Lake Agnes': 'to Plain of Six Glaciers and Lake Agnes',
    'Marin coast and Tennessee Valley': 'on the Marin coast and Tennessee Valley', 'Professor Creek and Mary Jane Canyon': 'up Professor Creek and Mary Jane Canyon', 'Lauterbrunnen and Mürren': 'around Lauterbrunnen and Mürren',
    'Skunk Canyon, Mesa and NCAR': 'on Skunk Canyon, Mesa and NCAR', 'Mesa and NCAR via Skunk Canyon': 'on Mesa and NCAR via Skunk Canyon', 'Boulder Canyon and Chapman': 'on Boulder Canyon and Chapman', 'Fowler via Doudy Draw': 'on Fowler via Doudy Draw',
    'Boulder Reservoir and Independence Road': 'on Boulder Reservoir and Independence Road', 'River Trail to Hemlock Falls': 'on the River Trail to Hemlock Falls', 'Goat Trail to Sanitas Valley': 'on the Goat Trail to Sanitas Valley',
    'LoBo Trail to Boulder Reservoir': 'on the LoBo Trail to Boulder Reservoir', 'Johnston Canyon to the Upper Falls': 'up Johnston Canyon to the Upper Falls', 'Bright Angel Trail to Havasupai Gardens': 'on the Bright Angel Trail to Havasupai Gardens',
    'Squamish forest trails to Alice Lake': 'on forest trails to Alice Lake', 'Antelope Trail to Nelson Loop': 'on the Antelope Trail to Nelson Loop', 'Chasm Lake': 'to Chasm Lake', 'Chihuahua Lake': 'to Chihuahua Lake', 'Lake Dorothy': 'to Lake Dorothy', 'Lake Isabelle': 'to Lake Isabelle',
    'Mesa Trail, point to point': 'on the Mesa Trail, point to point', 'Most of North Sky': 'on most of North Sky', 'Boulder brewery tour': 'on a Boulder brewery tour', 'Quick Boulder ride': 'in Boulder', 'A straight line': 'in a straight line',
    'Avery Brewing fun run': 'at the Avery Brewing fun run', 'BolderBoulder 10K': 'at the BolderBoulder 10K', 'After the BolderBoulder': 'after the BolderBoulder', 'Test run': 'in Boulder', 'Lil run': 'in Boulder', 'Mags': 'on Mags', 'Breakfast Meats': 'on Breakfast Meats',
    'Copper Mountain': 'at Copper Mountain', 'Cheyenne Mountain Zoo': 'at Cheyenne Mountain Zoo', '5 × 800 m': 'with 5 × 800 m', 'Warm-up for race day': 'to warm up for race day', 'Warm-up': 'to warm up', 'Cool-down': 'to cool down',
    '1600 m time trial': ', a time trial', 'Mile time trial': ', a time trial', 'Mud Lake': 'at Mud Lake', 'Naejangsan ridge traverse': 'along the Naejangsan ridge', 'Longs Peak Trail': 'on the Longs Peak Trail', 'New Jersey loop': 'in New Jersey',
    'North Boulder gravel roads': 'on North Boulder gravel roads', 'Boulder County trails': 'on Boulder County trails', 'Shanahan, Mesa, Big Bluestem': 'on Shanahan, Mesa and Big Bluestem'}
def where(n, place):
    if n in WHERE: return WHERE[n]
    m = re.match(r'(.*), day (\d)$', n)
    if m: return 'on day %s at the %s' % (m[2], m[1])
    if re.match(r'(To|Back|Down|Into|Out|Up) ', n): return n[0].lower() + n[1:]
    if re.search(r'\b(run|jog|ride|hike)$', n): return 'in ' + place.split(', ')[0]
    if ' to ' in n: return 'from ' + n
    if re.search(r'\b[Ll]oop$', n) and not re.search('Appleton', n): return 'on the ' + n
    if re.match(r'(Bear|Quandary|Vasquez|South Arapaho) Peak|(Mount|Deer Mountain|Green Mountain)\b', n): return 'up ' + n
    if re.search(r'Trail$|Road$', n): return 'on ' + ('' if n == 'Independence Road' else 'the ') + n.replace('The ', '')
    if re.search(r' via | from |[Rr]oads$|Sky$|Ridge$|Lair$|Creek|Left ?[Hh]and$|Ditch|^Eagle|Chapman|Kiln|Bobolink|Doudy Draw$|Picture Rock$|Skunk|^Cobalt|West Mag', n): return 'on ' + (n[0].lower() + n[1:] if n == 'Dirt roads' else n)
    if re.search(r'(Canyon|Gorge|Beach)$', n) or n in ('El Calafate', 'Gyeongju', 'Lafayette', 'Niwot', 'Boulder', 'North Boulder', 'New Jersey', 'Raton', 'Gunnae-myeon', 'Eldorado Springs'): return 'in ' + n
    return 'at ' + n
def outing(x, what): w = where(x['name'], x['place']); return '%s mile %s%s%s' % (num(x['miles']), what, '' if w[0] == ',' else ' ', w)
said = {}
def tell(d, sport, t): said.setdefault((d, sport), []).append(t)
for x in RAN:
    if x['trail'] is not None: tell(x['date'], 'Running', outing(x, 'trail run' if x['trail'] else 'run'))
for x in HIKED: tell(x['date'], 'Hiking', outing(x, 'hike'))
for x in RODE: tell(x['date'], 'Biking', outing(x, {'road': 'bike ride', 'gravel': 'gravel ride', 'mountain': 'mountain bike ride'}[x['kind']]))
for x in SKIED: tell(x['date'], 'Skiing', 'Skiing, mountain not recorded' if not x['mountain'] else 'Skied %s, no runs recorded' % x['mountain'] if not x['runs'] else
                     '%d ski run%s at %s, %s vertical ft' % (x['runs'], '' if x['runs'] == 1 else 's', x['mountain'], fmt(x['vert'])))
for x in LIFTED: tell(x['date'], 'Lifting', 'Lifted' + (' for ' + long_(x['min']) if 'min' in x else ''))
page_ = rd(T, '2026/climbing/index.html')
if '"Wall":' not in page_:                              # the one early day whose wall Ben gave
    for a, b in (('{"Date":"2024-09-06","Crag":"Tonnere Tower",', '{"Date":"2024-09-06","Crag":"Tonnere Tower","Wall":"Buried Treasure",'),
                 ("""'<div class="t-w">' + esc(e.Crag) + '</div>'""", """'<div class="t-w">' + esc(e.Crag) + (e.Wall ? ', ' + esc(e.Wall) : '') + '</div>'""")):
        assert page_.count(a) == 1, a; page_ = page_.replace(a, b)
    wr(page_, T, '2026/climbing/index.html')
PITCHES, FIRST, GYM = (json.JSONDecoder().raw_decode(page_, page_.index('const %s = ' % k) + len(k) + 9)[0] for k in ('DATA', 'EARLY', 'INDOOR'))
crag = lambda n: {'Riviera': 'the Riviera', 'Palace': 'the Palace', 'Monastery': 'the Monastery', 'Bowling Alley': 'the Bowling Alley', 'Smoke Bluffs': 'the Smoke Bluffs', 'Nursing Home': 'the Nursing Home', 'Sport Park': 'the Sport Park', 'Cornerstone': 'the Cornerstone', 'Solar Dome': 'the Solar Dome'}.get(n, n.replace('The ', 'the '))
join = lambda L: L[0] if len(L) == 1 else ', '.join(L[:-1]) + ' and ' + L[-1]
hard = lambda g: (int(re.match(r'5\.(\d+)', g)[1]), {'a': 1, 'b': 2, 'c': 3, 'd': 4, '-': 1, '+': 3.5}.get(g[-1] if '/' not in g else g[-3], 2) + ('/' in g) / 2)
out_ = {}
for x in PITCHES: out_.setdefault(x['Date'], []).append(x)
for d, L in out_.items():
    g = [x['Grade'] for x in L if x['Completed'] == 'Y' and x['Grade'] != '-']
    tell(d, 'Climbing', '%d pitch%s at %s' % (len(L), '' if len(L) == 1 else 'es', join(list(dict.fromkeys(crag(re.sub(r' \(.*', '', x['Crag'])) for x in L)))) + (', up to ' + max(g, key=hard) if g else ''))
for x in FIRST:
    if x['Date'] not in out_: out_[x['Date']] = 1; tell(x['Date'], 'Climbing', '%s at %s' % ('Bouldered' if x['Kind'] == 'boulder' else 'Climbed', crag(re.sub(r' \(.*', '', x['Crag'])) + (', ' + x['Wall'] if x.get('Wall') else '')))
late = {str(dt.date(2026, 1, 1) + dt.timedelta(i)): round((h - (D['sport']['Climbing'][i - 1] if i else 0)) * 60) for i, h in enumerate(D['sport']['Climbing'])}      # the gym log stops in October
for c in D['calendar']:
    d, w = c['date'], c['what'].split(' · ')
    if 'Climbing' in w and d not in out_: m = GYM.get(d) or late.get(d); tell(d, 'Climbing', 'Climbed indoors' + (' for ' + long_(m) if m else ''))
    for k, v in OTHERS.get(d, {}).items():
        if k == 'E-bike': tell(d, 'Biking', '%s mile e-bike ride' % num(v) if v else 'E-bike ride')
        else: tell(d, k, {'Other workout': 'Workout'}.get(k, k) + (', ' + long_(v) if v else ''))
    c['all'] = sports_(c)
    c['say'] = [t for k in w for t in said.get((d, k), [k])]
trip_ = {}
for a in D['away']: trip_.setdefault(a['region'], []).append(a)
for x in D['places']:
    a_ = sorted({y['date'] for L in (RAN, HIKED, RODE) for y in L if y['date'][:4] == '2026' and y['place'].endswith(x['region'])})
    x['say'] = ['%.0f%% of these days' % (100 * x['days'] / sum(y['days'] for y in D['places']))] if x['region'] == 'Colorado' else ['%s to %s' % (nice(a['start']), a['end'][8:].lstrip('0') if a['start'][:7] == a['end'][:7] else nice(a['end'])) for a in trip_.get(x['region'], [])] or [nice(d) for d in a_]
wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', T, '2026/activities/data.js')
for f in ('index.html', '2026/index.html'):
    s = rd(T, f); by = {c['date']: c['say'] for c in D['calendar']}
    wr(re.sub(r'data-w="(\d{4}-\d\d-\d\d)"', lambda m: 'data-w="%s"' % html.escape('|'.join(by[m[1]])), s), T, f)
s = rd(T, '2026/activities/index.html').replace('<h2 class="sec-h">Every day out</h2>', '<h2 class="sec-h">Calendar</h2>'); assert '>Calendar<' in s
s = s.replace('colored by the sport that took the most of it. Point', 'colored by every sport I did that day. Point'); assert 'every sport I did' in s; wr(s, T, '2026/activities/index.html')
s = rd(T, 'assets/activities-draw.js')
if 'const paint' not in s:
    for a, b in (("r ? [r.what] : ['Rest day']", "r ? r.say : ['Rest day']"),
                 ("YF.color(byDate.get(p.iso).family) : 'var(--cell)'", "paint(byDate.get(p.iso).all) : 'var(--cell)'"),
                 ("  const tip = YF.tip(el);\n  YF.years.slice().reverse()", """  const tip = YF.tip(el);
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
  YF.years.slice().reverse()"""),
                 ("s.appendChild(document.createTextNode(f));", "const c = dash.data('calendar').data, n = c.filter((r) => r.all.includes(f)).length;\n    s.appendChild(document.createTextNode(f + ' (' + n + ' of ' + (Date.UTC(2027, 0, 1) - Date.UTC(2023, 0, 1)) / 86400000 + ')'));")):
        assert s.count(a) == 1, a; s = s.replace(a, b)
    wr(s, T, 'assets/activities-draw.js')
s = rd(T, 'assets/activities-draw.js')
if 'const STACK' not in s:                               # color (Ben asked): 2026 stacked by sport in the first graph, and by the day's main sport in the monthly one
    for a, b in (("  s.append('path').attr('d', area(r26)).style('fill', 'var(--ink)');\n", """  const STACK = ['Lifting', 'Biking', 'Skiing', 'Running', 'Hiking', 'Climbing', 'Other'], by = dash.data('sport').data, under = r26.map(() => 0);
  for (const f of STACK) {
    const p = r26.map((r, i) => ({day: r.day, a: under[i], b: (under[i] += by[f][i] || 0)}));
    s.append('path').attr('d', d3.area().x((q) => x(q.day)).y0((q) => y(q.a)).y1((q) => y(q.b)).curve(d3.curveStepAfter)(p)).style('fill', YF.color(f));
  }
"""),
                 ("  const order = ['2023', '2024', '2025', '2026'];\n  for (const yr of order) {", """  const order = ['2023', '2024', '2025', '2026'], main = {}, bw = Math.min(46, (width - m.l - m.r) / 12 * 0.62);
  for (const c of dash.data('calendar').data) if (c.year === '2026') { const o = main[c.date.slice(5, 7)] = main[c.date.slice(5, 7)] || {}; o[c.family] = (o[c.family] || 0) + 1; }
  for (const r of d.data) {
    let at = 0;
    for (const f of YF.fams) { const n = (main[r.month] || {})[f] || 0; if (n) s.append('rect').attr('x', x(r.month) - bw / 2).attr('width', bw).attr('y', y(at + n)).attr('height', y(at) - y(at + n)).style('fill', YF.color(f)); at += n; }
  }
  for (const yr of order.slice(0, 3)) {"""),
                 ("range([m.l + 8, width - m.r])", "range([m.l + (width < 560 ? 14 : 30), width - m.r - (width < 560 ? 6 : 24)])"),
                 ("const ends = order.map((yr) => ({yr: yr, y: y(lastRow", "const ends = order.slice(0, 3).map((yr) => ({yr: yr, y: y(lastRow"),
                 ("order.slice().reverse().map((yr) => yr + ': ' + r['y' + yr] + ' days'));", "order.slice().reverse().map((yr) => yr + ': ' + r['y' + yr] + ' days').concat(YF.fams.filter((f) => (main[r.month] || {})[f]).map((f) => f + ' first on ' + main[r.month][f])));")):
        assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    wr(s, T, 'assets/activities-draw.js')
s = rd(T, '2026/activities/index.html')
s = s.replace('Days with at least one activity of any kind, out of each month’s 28 to 31.', 'Days with at least one activity. 2026 is colored by each day’s main sport, and the lines are the years before.')
wr(s, T, '2026/activities/index.html')
c = rd(T, 'assets/activities.css').split('\n/* calendar labels')[0].rstrip('\n').replace('--c-climbing:var(--pin5)', '--c-climbing:var(--climb)')
wr(c + '\n/* calendar labels (_tools/sports.py) */\n.yf .tip{max-width:320px}\n#monthly-sec .key span:first-child{display:none}\n', T, 'assets/activities.css')

# ---------- Every graph says more when pointed at (Ben's general rule). hover.js shows it; this fills in what to say ----------
wr(rd(HERE, 'hover.js'), T, 'assets/hover.js')
c = rd(T, 'assets/tracker.css').split('\n/* hover label')[0].split('\n/* map of places')[0].rstrip('\n')
wr(c + """
/* hover label (_tools/sports.py, _tools/hover.js) */
.hv{position:fixed;z-index:50;left:0;top:0;width:max-content;max-width:min(320px,calc(100vw - 16px));padding:9px 13px 10px;background:var(--s-text);color:var(--s-bg);font:400 13px/1.5 var(--font-body);text-align:left;pointer-events:none}.hv[hidden]{display:none}.hv span{display:block}.hv span:first-child{opacity:.65;font-size:12px}
""", T, 'assets/tracker.css')
H = lambda *L: ' data-h="%s"' % html.escape('|'.join(x for x in L if x))
def span(w):                                            # the days of one of the year's 52 columns
    a = dt.date(2026, 1, 1) + dt.timedelta(w * 7); return a, [a + dt.timedelta(i) for i in range(8 if w == 51 else 7)]
def when_(a, b): return '{0:%B} {0.day} to {1}'.format(a, b.day if a.month == b.month else '{0:%B} {0.day}'.format(b))
def wk(m):
    k, w = m[1], int(m[2]); a, L = span(w); head = when_(a, L[-1])
    if k == 'Flights':
        f = [x for x in F26 if week(x['date']) == w]
        return H(head, *(['%s, %s miles' % (many(len(f), 'flight'), fmt(sum(x['miles'] for x in f)))] + ['{0:%a}: '.format(dt.date.fromisoformat(x['date'])) + '%s to %s' % (city(x['a']), city(x['b'])) for x in f] if f else ['No flights']))
    h = D['sport'][k]; i = L[0].timetuple().tm_yday - 1; t = h[min(i + len(L), len(h)) - 1] - (h[i - 1] if i else 0) if i < len(h) else 0
    say = ['{0:%a}: '.format(d) + x for d in L for x in said.get((str(d), k), [])]
    return H(head, *(['%.1f hours of %s' % (t, k.lower())] + say if say else ['No ' + k.lower()]))
SH = json.JSONDecoder().raw_decode(*(lambda s: (s, s.index('const SHOWS=') + 12))(rd(T, '2026/concerts/index.html')))[0]
VENUES = json.loads(rd(HERE, 'venues.json'))              # a little drawing of each concert venue in its own color: p is pale, l lit up, q a shaded line, k a light line, s a line, w water
def pic(v): return '<svg class="ven" style="--v:%s" viewBox="0 0 80 60" role="img" aria-label="%s" data-h="%s">%s</svg>' % (VENUES[v]['color'], html.escape(v), html.escape(v), VENUES[v]['art']) if v in VENUES else ''
VEN_CSS = '.gigs figure{display:flex;flex-direction:column}.gigs>div{display:flex;flex-direction:column}.gigs>div>div{flex:1}.gigs figcaption{flex:1;display:flex;flex-direction:column;align-items:flex-start}.list time{grid-row:1/span 2}.list li{grid-template-rows:auto 1fr}.gigs figcaption .ven{flex:none;align-self:flex-start;height:auto;aspect-ratio:4/3;max-width:60px;margin-top:auto;padding-top:3px;box-sizing:content-box}@media(max-width:860px){.gigs>div,.gigs>div>div{display:contents}}.ven{display:block;width:100%;max-width:72px;height:auto;margin-top:9px;overflow:visible}.ven{color:var(--v)}.ven path,.ven circle{fill:currentColor;stroke:currentColor;stroke-width:1.6;stroke-linejoin:round;stroke-linecap:round}.ven .p{opacity:.32}.ven .l{fill:#fff4dc;stroke:#fff4dc;stroke-width:.6}.ven .q{fill:none;stroke:#1a1a1a;stroke-opacity:.38;stroke-width:1.8}.ven .k{fill:none;stroke:#fff4dc;stroke-width:1.8}.ven .s{fill:none;stroke-width:2.2}.ven .w{fill:none;stroke:#3f9fd6;stroke-width:2.2}.ven .w2{fill:#eda91f;stroke:#eda91f;stroke-width:.8}.ven .w3{fill:#f0691f;stroke:#f0691f;stroke-width:1}.ven .b{fill:#eda91f;stroke:#eda91f}.ven .b2{fill:none;stroke:#eda91f;stroke-width:2.4}.ven text{font-family:var(--font-body);font-weight:700;fill:currentColor;text-anchor:middle}.ven .t,.ven .t text{fill:#fff4dc}\n'
for f_ in ('year.css', 'concerts.css'): wr(rd(T, 'assets/' + f_).split('/* venues */')[0] + '/* venues */\n' + VEN_CSS, T, 'assets/' + f_)
c_ = rd(HERE, 'concerts.js').replace('/*VENUES*/', dump({v: pic(v) for v in VENUES})); assert 'aria-label' in c_; wr(c_, T, 'assets/concerts.js')
assert not {x['venue'] for x in SH} - set(VENUES), 'a venue has no drawing'
def gig(x, up):                                         # one show: the artist's photo, name and day
    f = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', x['act'].lower()).encode('ascii', 'ignore').decode()).strip('-') + '.webp'
    src = '%strackers/2026/music/artists/' % up if os.path.exists(os.path.join(T, '2026/music/artists', f)) else '%simages/trackers/artists/' % up
    assert os.path.exists(os.path.join(ROOT, src[len(up):], f)), 'no photo of ' + x['act']
    d = dt.date.fromisoformat(x['d'])
    return '<figure%s><img src="%s%s" alt="" loading="lazy"><figcaption><b>%s</b>%s%s</figcaption></figure>' % (
        H(x['act'], nice(x['d']), '%s, %s' % (x['venue'], x['state']), 'With ' + ', '.join(x['op'][:5]) + (' and %d more' % (len(x['op']) - 5) if len(x['op']) > 5 else '') if x['op'] else '', 'Festival day' if x['fest'] else '', 'A favorite' if x['fav'] else ''), src, f, html.escape(x['act']), '{0:%b} {0.day}'.format(d), pic(x['venue']))
def gigs(up):                                           # 2026's shows in order, grouped by month (Ben: dots on a timeline looked silly with so few)
    by = {}
    for x in SH:
        if x['y'] == '2026': by.setdefault(x['d'][5:7], []).append(x)
    return '<div class="gigs">%s</div>' % ''.join('<div style="flex:%d %d %dpx"><h4>%s</h4><div>%s</div></div>' % (len(L), len(L), 3 * len(L) - 3, MON[int(m) - 1][:3], ''.join(gig(x, up) for x in L)) for m, L in sorted(by.items()))
import unicodedata
MON = 'January February March April May June July August September October November December'.split()
for f, up in (('index.html', '../'), ('2026/index.html', '../../')):
    s = re.sub(r' data-k="(\w+) (\d+)"', wk, rd(T, f))
    s, n = re.subn(r'(<a class="row" href="[^"]*concerts/"><header>.*?</header>).*?</a>', lambda m: m[1] + gigs(up) + '</a>', s, flags=re.S); assert n == 1
    L = [x for x in GAMES if x['date'][:4] == '2026'][::-1]
    s, n = re.subn(r'(<a class="row" href="([^"]*)flights/">.*?</a>\n)', lambda m: m[1] + '<a class="row" href="%sgames/"><header><h3>Games</h3><p>%d games in %d stadiums</p></header><div class="tks up">%s</div></a>\n' % (m[2], len(L), len({x['venue'] for x in L}), ''.join(map(ticket, L))), s, flags=re.S); assert n == 1
    s = re.sub(r'(id="content">Entertainment</h2>\n)<div class="mo".*?</div>\n', r'\1', s, flags=re.S)      # no row lines up with the months any more
    s = re.sub(r'<div class="mo in".*?</div>', '', s, flags=re.S)
    wr(s, T, f)
# hours by sport
s = rd(T, '2026/activities/index.html'); n_ = {k: sum(k in x['all'] for x in D['calendar'] if x['year'] == '2026') for _, k in hours}; all_ = sum(h for h, _ in hours)
for h, k in hours:
    s, n = re.subn(r'<(a href="[^"]*"|div)(?: data-h="[^"]*")?><span>%s</span><div>' % k, lambda m: '<%s%s><span>%s</span><div>' % (m[1], H(k, '%.0f hours over %d days' % (h, n_[k]), '%.1f hours each of those days' % (h / n_[k]), '%.0f%% of all my hours' % (100 * h / all_)), k), s); assert n == 1, k
wr(s, T, '2026/activities/index.html')
s = rd(T, 'assets/activities-draw.js')
if 'r.say || []' not in s:
    a = "(r) => lw + x(r.days) + 6).attr('y', (r, i) => i * row + row * 0.62).style('fill', 'var(--ink)').text((r) => r.days);"; assert s.count(a) == 1
    s = s.replace(a, a + """
  const tip = YF.tip(el);
  s.append('g').selectAll('rect').data(rows).join('rect').attr('x', 0).attr('y', (r, i) => i * row).attr('width', width).attr('height', row).style('fill', 'transparent')
    .on('pointermove', (event, r) => tip.show(event, r.region, [r.days + (r.days === 1 ? ' day' : ' days')].concat(r.say || [])))
    .on('pointerleave', () => tip.hide());""")
    wr(s, T, 'assets/activities-draw.js')
# skiing: each day of a season
iso = lambda t: str(dt.date(int(t[-4:]), MON.index(t.split()[0]) + 1, int(t.split()[1][:-1])))
s = rd(T, '2026/skiing/index.html'); wr(re.sub(r' title="(\w+ \d+, \d{4})"', lambda m: H(m[1], *said.get((iso(m[1]), 'Skiing'), [])), s), T, '2026/skiing/index.html')
# music
s = re.sub(r'<rect class="hit"[^>]*/>', '', rd(T, '2026/music/index.html'))
def plays(m):
    name, svg, top = html.unescape(m[2]), m[3], int(re.search(r'<span>([\d,]+) the week', m[4])[1].replace(',', ''))
    out = ''
    for x, h in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="[\d.]+" height="([\d.]+)"', svg):
        a = dt.date(2026, 1, 1) + dt.timedelta(round(float(x) - .8)); b = min(a + dt.timedelta(6), dt.date(2026, 12, 31))
        out += '<rect class="hit" x="%.1f" y="0" width="7" height="40" fill="none" pointer-events="all"%s/>' % (float(x) - .8, H(name, when_(a, b), many(round(float(h) / 40 * top), 'play')))
    return m[1] + svg.replace('</svg>', out + '</svg>') + m[4]
s, n = re.subn(r'(<div class="wk"><img src="[^"]*" alt="([^"]*)"[^>]*><b>[^<]*</b><div class="g">)(<svg.*?</svg>)(.*?</span></div>)', plays, s); assert n > 5
s = re.sub(r'(<div class="lv"><img src="[^"]*" alt="(?P<n>[^"]*)".*?)<div class="bb"(?: data-h="[^"]*")?>(.*?<em>([\d,]+)</em>.*?<em>([\d,]+)</em>)',
           lambda m: (lambda a, b: m[1] + '<div class="bb"%s>' % H(html.unescape(m['n']), many(a, 'play') + ' in the 30 days before', many(b, 'play') + ' in the 30 days after', '%.1f times as many' % (b / a) if a else '') + m[3])(int(m[4].replace(',', '')), int(m[5].replace(',', ''))), s)
s = re.sub(r'<li(?: data-h="[^"]*")?>(<img src="[^"]*" alt="[^"]*"[^>]*><div><b>([^<]*)</b><span>([^<]*)</span></div>)(<div class="bar">.*?<em>([\d,]+)</em>)', lambda m: '<li%s>' % H(html.unescape(m[2]), html.unescape(m[3]), m[5] + ' plays, about one every %.1f days' % (358 / int(m[5].replace(',', '')))) + m[1] + m[4], s)
FULL = dict(Mon='Monday', Tue='Tuesday', Wed='Wednesday', Thu='Thursday', Fri='Friday', Sat='Saturday', Sun='Sunday')
def heat(m): return '<b>%s</b>' % m[1] + re.sub(r' title="([^":]*): ([\d,]+)"', lambda q: H(FULL[m[1]] + 's, ' + q[1], q[2] + ' plays in 2026'), m[2])
s = re.sub(r'<b>(Mon|Tue|Wed|Thu|Fri|Sat|Sun)</b>((?:<i [^>]*></i>)+)', heat, s)
s = re.sub(r'<div class="y( on)?"(?: data-h="[^"]*")?>(<div class="col"><em>([\d.]+)k</em>.*?<b>(\d{4})</b><span>([^<]*)</span>)', lambda m: '<div class="y%s"%s>%s' % (m[1] or '', H(m[4] + {'2015': ', December only', '2026': ', through December 24'}.get(m[4], ''), 'About %s plays' % fmt(float(m[3]) * 1000), 'Most played: ' + html.unescape(m[5])), m[2]), s)
ALBUM_CSS = '''/* albums */
.al{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px clamp(12px,2vw,28px);margin-top:30px}.al img,.am img,.al .noc,.am .noc{width:100%;height:auto;aspect-ratio:1}.noc{display:block;background:var(--s-line)}.sg .noc{width:44px;height:44px}.al figcaption{padding-top:12px}.al b{display:block;font:400 clamp(18px,1.9vw,23px)/1.18 var(--font-display);margin-bottom:3px;overflow-wrap:anywhere}
.am{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:26px 8px;margin-top:30px}.am h3{font:400 11px/1 var(--font-body);letter-spacing:.1em;text-transform:uppercase;color:var(--s-faint);margin-bottom:10px}.am b{display:block;margin-top:9px;font-size:13px;line-height:1.3;overflow-wrap:break-word;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.am span{font-size:12px;line-height:1.35;color:var(--s-dim);display:block;margin-top:3px}
.sh{display:grid;grid-template-columns:repeat(11,minmax(0,1fr));gap:8px;align-items:end;margin:34px 0 8px}.sh div{text-align:center;font-size:12px;color:var(--s-dim)}.sh i{display:block;margin:4px 0 8px;height:calc(var(--v)*4px);background:var(--pin4)}
@media(max-width:760px){.al{grid-template-columns:repeat(2,minmax(0,1fr))}.am{grid-template-columns:repeat(4,minmax(0,1fr))}.sh{gap:4px}.sh div{font-size:10px}}
'''
# music: the years before 2026, and All (_tools/music.js draws them from the totals music_data.py made)
MY = json.loads(rd(HERE, 'music_years.json')); art_ = lambda k: os.path.exists(os.path.join(T, '2026/music/artists', k + '.webp'))
used = {k: 1 for y in MY.values() for k in [x[1] for x in y['top'] + y['over']] + [x[2] for x in y['songs']] + [x[1] for x in (y['new'] or [0, []])[1]]}
NOPIC = {'red-september-sun', 'scars-on-45'}      # no photo that is surely theirs; a grey square instead
has_ = {k: 1 if art_(k) else 2 for k in used if art_(k) or os.path.exists(os.path.join(ROOT, 'images/trackers/artists', k + '.webp'))}; assert not set(used) - set(has_) - NOPIC, ('no photo', set(used) - set(has_) - NOPIC)
saw = {}
for x in SH: k = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', x['act'].lower()).encode('ascii', 'ignore').decode()).strip('-'); saw.setdefault(k, []).append(x['d'])
if 'id="y2026"' not in s:
    s = s.replace('<h1>Music</h1>', (use(*range(2015, 2027)), top('Music'))[1], 1).replace('<p class="lede">', '<p class="lede" id="lede">', 1)
    i = s.index('<section>'); j = s.index('<section><h2>Eleven years of it</h2>'); k = s.index('<footer>')
    s = s[:i] + '<div id="allyears" hidden>\n' + s[j:k].rstrip() + '\n</div>\n<div id="years"></div>\n<div id="y2026">\n' + s[i:j].rstrip() + '\n</div>\n' + s[k:]
    s = re.sub(r'<p class="sub">256,\d+ plays since December 2015, with', '<p class="sub">Plays each year, with', s)
s = re.sub(r'<script>const YEARS=.*?</script>\n<script[^>]*></script>\n', '', s, flags=re.S)
AL = json.loads(rd(HERE, 'music_albums.json')); gone = [k for k in AL['names'] if not os.path.exists(os.path.join(ROOT, 'images/trackers/albums', k + '.webp'))]; assert set(gone) <= NOCOVER, ('no cover', gone)      # those aren't on Spotify: a grey square
AL['none'] = gone; s = s.replace('Artist photos from Spotify.', 'Artist photos and album covers from Spotify.')
s = s.replace('</body>', '<script>const YEARS=%s,SAW=%s,HAVE=%s,ALBUMS=%s;</script>\n<script src="../../../trackers/assets/music.js"></script>\n</body>' % tuple(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in (MY, {k: v for k, v in saw.items() if k in used}, has_, AL)))
wr(rd(HERE, 'music.js'), T, 'assets/music.js')
c = rd(T, 'assets/music.css').split('\n/* switch */')[0].rstrip('\n'); wr(c + '\n/* switch */\n' + SWITCH_CSS + ':root{--live:#1f6fd6}:root[data-theme="dark"]{--live:#5aa2ff}.key .k2,.g i{background:var(--live)}.g i{width:11px;height:11px;margin-left:-5.5px;top:-1px}[hidden]{display:none!important}.nopic{display:block;background:var(--s-line)}.wk .nopic{width:44px;height:44px}.sg .nopic{width:48px;height:48px}.wall .nopic,.new .nopic{aspect-ratio:1}@media(max-width:760px){.ax span{min-width:0;letter-spacing:.04em}.ax span:nth-child(even){overflow:hidden}}\n' + ALBUM_CSS, T, 'assets/music.css')
s = re.sub(r'<section><h2>(?:What a concert does|New to me)</h2>.*?</section>\n?', '', s, flags=re.S).replace(', and what a concert does.', '.')      # Ben had these taken out
assert 'What a concert does' not in s and 'New to me' not in s
wr(s, T, '2026/music/index.html')
# movies: the ones watched after publish.py's data ends (movies_after.json). w is where: t theater, i IMAX, x 70mm IMAX, p plane, h home; empty when Ben hasn't said, and then it isn't in the places drawing
s = rd(T, '2026/movies/index.html'); F_, e_ = json.JSONDecoder().raw_decode(s, s.index('const F=') + 8); new_ = [f for f in json.loads(rd(HERE, 'movies_after.json')) if f['s'] not in {x['s'] for x in F_}]
def filmfacts(F): return [(p, t % v) for p, t, v in (                # every count written into the page's text
    (r'%d films', '%d films', len(F)), (r'on %d of %d\.', 'on %d of %d.', (sum(f['r'] < f['a'] for f in F), len(F))), (r'My mean is %s stars, theirs for the same films is %s', 'My mean is %.1f stars, theirs for the same films is %.1f', tuple(sum(f[k] for f in F) / len(F) for k in 'ra')),
    (r'%d of the %d landed on a Tuesday', '%d of the %d landed on a Tuesday', (sum(dt.date.fromisoformat(f['d']).weekday() == 1 for f in F), len(F))), (r'%d hours</span>', '%d hours</span>', round(sum(f['m'] for f in F) / 60)),
    (r'%d of %d came out since 2020, %d of them this year', '%d of %d came out since 2020, %d of them this year', (sum(f['y'] >= 2020 for f in F), len(F), sum(f['y'] == 2026 for f in F))),
    ('last', '%s on %s', (F[-1]['t'], nice(F[-1]['d']))), ('grey', "d>'%s'", F[-1]['d']))]
if new_:
    was_, now_ = filmfacts(F_), filmfacts(F_ + new_)
    for (_, a), (_, b) in zip(was_, now_): assert a in s, a; s = s.replace(a, b)
    i = s.index('const F=') + 8; e_ = json.JSONDecoder().raw_decode(s, i)[1]; s = s[:e_ - 1] + ''.join(',' + json.dumps(f, ensure_ascii=False, separators=(',', ':')) for f in new_) + s[e_ - 1:]
    s = s.replace("s:'at a friend\\'s place'}[f.w])", "s:'at a friend\\'s place'}[f.w]||'')"); assert "[f.w]||''" in s; s = s.replace('${PL(f)}', '${PL(f).trimEnd()}')
    wr(s, T, '2026/movies/index.html')
for f in json.loads(rd(HERE, 'movies_after.json')): s = re.sub(r'(\{"s":"%s",[^{}]*"w":")\w?(")' % f['s'], r'\g<1>%s\2' % f['w'], s)      # where, once Ben says
home_ = [f['m'] for f in json.JSONDecoder().raw_decode(s, s.index('const F=') + 8)[0] if f['w'] == 'h']
s, n = re.subn(r'My home, \d+ films</h3><p>\d+ hours', 'My home, %d films</h3><p>%d hours' % (len(home_), round(sum(home_) / 60)), s); assert n == 1
s, n = re.subn(r'Home still wins with \d+', 'Home still wins with %d' % sum(f['w'] == 'h' for f in json.JSONDecoder().raw_decode(s, s.index('const F=') + 8)[0]), s); assert n == 1; wr(s, T, '2026/movies/index.html')
for f in json.loads(rd(HERE, 'movies_after.json')): shutil.copy(os.path.join(ROOT, 'images/trackers/posters', f['s'] + '.webp'), os.path.join(T, '2026/movies/posters'))
F_ = json.JSONDecoder().raw_decode(s, s.index('const F=') + 8)[0]
for f in ('index.html', '2026/index.html'):
    s = rd(T, f); d_ = '2026/movies/posters/' if f == 'index.html' else 'movies/posters/'
    for x in [x for x in json.loads(rd(HERE, 'movies_after.json')) if 'data-t="%s"' % html.escape(x['t']) not in s]: s = s.replace('</div><div class="cap" aria-hidden="true">', '<i data-t="%s" data-d="%s" data-r="%s" style="background-image:url(%s%s.webp)"></i></div><div class="cap" aria-hidden="true">' % (html.escape(x['t']), nice(x['d']), '★' * int(x['r']) + '½' * (x['r'] % 1 > 0), d_, x['s']), 1)
    s, n = re.subn(r'\d+ films in the order I watched them, \d+ hours', '%d films in the order I watched them, %d hours' % (len(F_), round(sum(x['m'] for x in F_) / 60)), s); assert n == 1 and len(re.findall(r'<i\b[^>]*data-t=', s)) == len(F_), len(re.findall(r'<i\b[^>]*data-t=', s)); wr(s, T, f)
# movies: every poster and spine says when, how it rated and how long, except the strip on top, which has its own caption
s = rd(T, '2026/movies/index.html')
if 'const more=' not in s:
    a = 'const btn=(f,css,inner)=>'; assert s.count(a) == 1 and s.count('title="${E(f.t)}"') == 1 and s.count('title="${E(f.t)} (${f.y})"') == 1 and s.count("F.map(f=>btn(f,bg(f))).join('');\nconst sl") == 1
    s = s.replace("F.map(f=>btn(f,bg(f))).join('');\nconst sl", "F.map(f=>btn(f,bg(f)).replace(/ data-h=\"[^\"]*\"/,'')).join('');\nconst sl")
    s = s.replace('title="${E(f.t)}"', 'data-h="${E(more(f))}"').replace('title="${E(f.t)} (${f.y})"', 'data-h="${E(more(f))}"')
    s = s.replace(a, "const more=f=>[`${f.t} (${f.y})`,'Watched '+day(f.d,{weekday:'long',month:'long',day:'numeric'}),`${st(f.r)}, Letterboxd says ${f.a.toFixed(1)}`,(f.m<60?f.m+' min':Math.floor(f.m/60)+' h '+(f.m%60?f.m%60+' min':''))+(f.dir&&f.dir.length?', directed by '+f.dir.join(' and '):'')].join('|');\n" + a)
    wr(s, T, '2026/movies/index.html')
# movies: the years before 2026, and All (_tools/movies.js)
s = rd(T, '2026/movies/index.html'); F_ = json.JSONDecoder().raw_decode(s, s.index('const F=') + 8)[0]
MP = json.loads(rd(HERE, 'movies_past.json')) + [{k: f.get(k) or [] if k == 'dir' else f[k] for k in ('s', 't', 'y', 'a', 'm', 'dir', 'd', 'r')} for f in F_]
MP.sort(key=lambda f: f['d'])
for f in MP:                                            # publish.py rewrites trackers/, so the earlier years' posters live in images/
    if not os.path.exists(os.path.join(T, '2026/movies/posters', f['s'] + '.webp')): assert os.path.exists(os.path.join(ROOT, 'images/trackers/posters', f['s'] + '.webp')), f['s']; f['o'] = 1
s = re.sub('double last year’s \\d+', 'double last year’s %d' % len({f['s'] for f in MP if f['d'][:4] == '2025'}), s)
if 'id="y2026"' not in s:
    use(*range(2022, 2027)); i = s.index('<header class="hero">'); j = s.index('<dialog id="dlg"')
    s = s[:i] + '<div class="in sw">%s</div>\n<div id="yr"></div>\n<div id="y2026">\n' % re.search(r'<div class="years".*?</div>', top(''), re.S)[0] + s[i:j].rstrip() + '\n</div>\n' + s[j:]
s = re.sub(r'<script>const PAST=.*?</script>\n<script[^>]*></script>\n', '', s, flags=re.S)
s = s.replace('</body>', '<script>const PAST=%s;</script>\n<script src="../../../trackers/assets/movies.js"></script>\n</body>' % json.dumps(MP, ensure_ascii=False, separators=(',', ':')))
wr(rd(HERE, 'movies.js'), T, 'assets/movies.js'); wr(s, T, '2026/movies/index.html')
c = rd(T, 'assets/movies.css').split('\n/* switch */')[0].rstrip('\n')
def twin(sel, new):                                     # the 2026 page's own rules for one piece, for the other years
    flat = re.sub(r'@media[^{]*\{((?:[^{}]*\{[^{}]*\})*)\}', '', c); return ''.join(''.join(m).replace(sel, new) for m in re.findall(r'([^{}]*%s[^{}]*)(\{[^{}]*\})' % sel, flat))
wr(c + '\n/* switch */\n' + SWITCH_CSS + twin('#slits', '.slits') + twin('#piles', '.piles') + """
.sw{padding:22px max(5vw,16px) 0;max-width:calc(1240px + 10vw)}.sw .years{padding:0}[hidden]{display:none!important}
.rows{display:grid;gap:26px;margin-top:30px!important}.rows h2{font-size:30px}.rows small{font:300 13px var(--font-body);color:var(--s-dim);margin-left:8px}.rows .slits{height:150px;margin-top:10px}.rows .slits button.on{flex:0 0 100px}
.best{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:26px clamp(10px,2vw,24px)}.best button{text-align:left;align-self:start;font-size:14px;color:var(--s-dim)}.best img{width:100%;aspect-ratio:2/3;object-fit:cover}.best b{display:block;margin-top:10px;font-weight:400;line-height:1.3;color:var(--s-text)}
@media(max-width:760px){.piles{grid-template-columns:repeat(4,minmax(0,1fr))!important;row-gap:32px}.best{grid-template-columns:repeat(3,minmax(0,1fr))}.rows .slits{height:120px}.rows .slits button.on{flex-basis:80px}}
""", T, 'assets/movies.css')
# climbing: areas
s = rd(T, '2026/climbing/index.html')
if 'const inArea' not in s:
    a = """return '<div class="bar"><div class="l">' + esc(e[0])"""; assert s.count(a) == 1
    s = s.replace(a, """const inArea = Array.from(new Set(d.filter(function(c){ return c.Area === e[0]; }).map(function(c){ return c.Crag; })));
    return '<div class="bar" title="' + esc([e[0], e[1] + ' of ' + d.length + ' pitches', inArea.slice(0, 6).join(', ') + (inArea.length > 6 ? ' and ' + (inArea.length - 6) + ' more crags' : '')].join('|')) + '"><div class="l">' + esc(e[0])""")
    wr(s, T, '2026/climbing/index.html')
for f in ['index.html', '2026/index.html'] + ['2026/%s/index.html' % k for k in os.listdir(os.path.join(T, '2026')) if os.path.isdir(os.path.join(T, '2026', k))]:
    s = re.sub(r'<script src="[^"]*hover\.js[^"]*"></script>\n', '', rd(T, f))
    s, n = re.subn(r'(<script src="([^"]*)theme\.js[^"]*"></script>\n)', r'\1<script src="\2hover.js"></script>\n', s); assert n == 1, f
    wr(s, T, f)

# ---------- The pin maps ("Where I skied" and so on) are gone: Ben found them low-res and not informative. This clears what an older run left ----------
for k in ('climbing', 'skiing', 'running', 'hiking', 'biking'):
    f = '2026/%s/index.html' % k; wr(re.sub(r'<!--places-->.*?<!--/places-->\n?', '', rd(T, f), flags=re.S).replace('<h1>Rock log</h1>', '<h1>Climb log</h1>'), T, f)
wr(rd(T, 'assets/tracker.css').split('\n/* map of places')[0].rstrip('\n') + '\n', T, 'assets/tracker.css')
if os.path.exists(os.path.join(T, 'assets/places.js')): os.remove(os.path.join(T, 'assets/places.js'))

# ---------- Every page: tag each stylesheet and script with its contents, so a browser never mixes a new page with an old file ----------
import glob, hashlib
for f in glob.glob(os.path.join(T, '**', 'index.html'), recursive=True):
    def tag(m):
        own = os.path.normpath(os.path.join(os.path.dirname(f), m[2]))
        if not os.path.exists(own): own = os.path.join(T, 'assets', os.path.basename(m[2]))
        return '%s"%s?v=%s"' % (m[1], m[2], hashlib.md5(open(own, 'rb').read()).hexdigest()[:8])
    s = open(f, encoding='utf-8').read()
    wr(re.sub(r'(href=|src=)"((?!https?:)[^"?]+\.(?:css|js))(?:\?v=\w+)?"', tag, s), f)
