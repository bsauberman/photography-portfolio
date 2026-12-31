#!/usr/bin/env python3
"""Adds the Skiing, Running, Hiking, Biking, Lifting, Games, Books, Cube and Flights pages and the Activities / Entertainment grouping to trackers/.

Run from anywhere, after trackers-drafts/_src/publish.py (which deletes and rewrites trackers/):
    python3 _tools/sports.py
Safe to run twice. Data: _tools/ski_2026.json, running_2026.json, hiking_2026.json and biking_2026.json (made from Strava recordings) plus the published
_tools/activities.js: every activity's totals, days and calendar. publish.py writes it as trackers/2026/activities/data.js, and this moves it here.
There is no Activities page any more (Ben: the main page covers it); what publish.py writes for one is deleted.
"""
import unicodedata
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

# ---------- activities.js: add the four December days Slopes doesn't have yet ----------
new_ = os.path.join(T, '2026/activities/data.js'); src = rd(new_) if os.path.exists(new_) else rd(HERE, 'activities.js')      # fresh from publish.py, or ours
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
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')

# ---------- activities.js: add hikes recorded only on the Apple Watch ----------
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
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
# ---------- activities.js: the Northern Indian Peaks loop was three days, July 27 to 29 2025, joined into one recording on Strava (Ben) ----------
if not any(c['date'] == '2025-07-28' for c in D['calendar']):
    D['calendar'] = sorted(D['calendar'] + [dict(date=d, year='2025', family='Hiking', what='Hiking') for d in ('2025-07-28', '2025-07-29')], key=lambda c: c['date'])
    for key in ('activities', 'active_days', 'hike_days'):
        r = cmp_[key]; r['y2025'] += 2; r['pct'] = round((r['y2026'] / r['y2025'] - 1) * 100)
    next(m for m in D['monthly'] if m['month'] == '07')['y2025'] += 2
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
# ---------- activities.js: Ben climbed at Rifle on Sep 24 2024 as well. It's in his climbing list, but was never recorded ----------
c = next(c for c in D['calendar'] if c['date'] == '2024-09-24')
if 'Climbing' not in c['what'].split(' · '):
    c.update(family='Climbing', what='Climbing · ' + c['what'])
    for key in ('activities', 'climb_days'): cmp_[key]['y2024'] += 1
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
# ---------- activities.js: May 15 2024 was one short backcountry run, which no page counts as a ski day, so the calendar has it under Other ----------
c = next(c for c in D['calendar'] if c['date'] == '2024-05-15')
if c['what'] == 'Skiing': c.update(family='Other', what='Backcountry ski'); wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
# ---------- activities.js: add ski days that came straight from a Slopes file, after publish.py's data ends ----------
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
    for i in range(len(D['sport']['Skiing'])):
        q = D['ridge'][i]; q['y2026'] = round(sum(v[i] for v in D['sport'].values()), 1); q['gain2026'] = q['gain2026'] or 0
    D['ridge'][at]['gain2026'] = round(x['moving'] / 3600, 1)
    h = D['headline'][0]; h.update(hours_2026=round(sum(v[-1] for v in D['sport'].values())), through=max(h['through'], x['date']))
    rec = next(r for r in D['recaps'] if r['year'] == '2026')
    t, n = re.subn(r'Total Activities: \d+', 'Total Activities: %d' % cmp_['activities']['y2026'], rec['text'])
    t, m = re.subn(r'- \d+ Skiing Days\n\t\t- \d+ Runs\n\t\t- [\d.,]+ Miles\n\t\t- \d+k ft', '- %d Skiing Days\n\t\t- %d Runs\n\t\t- %s Miles\n\t\t- %dk ft' % (
        cmp_['ski_days']['y2026'], cmp_['ski_runs']['y2026'], cmp_['ski_mi']['y2026'], round(cmp_['ski_vert']['y2026'] / 1000)), t)
    assert n == m == 1; rec['text'] = t
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
# ---------- ...and gym climbing (climb_after.json: date, seconds), lifts (lifts_after in ski_2026.json, the same) and runs (running_2026.json) from Strava after it ends, also on a day with other sports ----------
def later(d_, sport, sec, add):
    c = next((c for c in D['calendar'] if c['date'] == d_), None); w = c['what'].split(' · ') if c else []
    if sport in w: return                                # already counted
    if not c: c = dict(date=d_, year='2026'); D['calendar'].append(c); D['calendar'].sort(key=lambda c: c['date']); add = dict(add, active_days=1); next(m for m in D['monthly'] if m['month'] == d_[5:7])['y2026'] += 1
    w = [k for k in ('Hiking', 'Running', 'Skiing', 'Climbing', 'Biking', 'Lifting') if k in w + [sport]] + [k for k in w if k not in ON_]
    c.update(what=' · '.join(w), family=next(k for k in ON_ if k in w))
    for key, n in dict(add, activities=1).items(): r = cmp_[key]; r['y2026'] = round(r['y2026'] + n, 1); r['pct'] = round((r['y2026'] / r['y2025'] - 1) * 100)
    at = dt.date.fromisoformat(d_).timetuple().tm_yday - 1
    for v in D['sport'].values(): v.extend([v[-1]] * (at + 1 - len(v)))
    D['sport'][sport] = [round(v + sec / 3600, 2) if i >= at else v for i, v in enumerate(D['sport'][sport])]
    for i in range(len(D['sport']['Skiing'])):
        q = D['ridge'][i]; q['y2026'] = round(sum(v[i] for v in D['sport'].values()), 1); q['gain2026'] = q['gain2026'] or 0
    D['ridge'][at]['gain2026'] = round(D['ridge'][at]['gain2026'] + sec / 3600, 1)
    h, f = D['headline'][0], cmp_['human_ft']; h.update(human_2026=f['y2026'], human_pct=f['pct'], everests=round(f['y2026'] / 29032, 1), hours_2026=round(sum(v[-1] for v in D['sport'].values())), through=max(h['through'], d_))
    rec = next(r for r in D['recaps'] if r['year'] == '2026'); C_ = lambda k: format(round(cmp_[k]['y2026']), ',')
    for a_, b_ in ((r'Total Activities: \d+', 'Total Activities: ' + str(cmp_['activities']['y2026'])), (r'- \d+ Indoor Climbing Days', '- %s Indoor Climbing Days' % C_('climb_in_days')), (r'- \d+ Lifting Days', '- %s Lifting Days' % C_('lift_days')),
                 (r'- \d+ Trail Running Days\n\t\t- [\d.,]+ miles\n\t\t- [\d,]+ ft', '- %s Trail Running Days\n\t\t- %s miles\n\t\t- %s ft' % (C_('trail_days'), cmp_['trail_mi']['y2026'], C_('trail_ft'))),
                 (r'- \d+ Road Running Days\n\t\t- [\d.,]+ miles', '- %s Road Running Days\n\t\t- %s miles' % (C_('roadrun_days'), cmp_['roadrun_mi']['y2026']))):
        rec['text'], n = re.subn(a_, b_, rec['text']); assert n == 1, a_
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
ON_ = ('Climbing', 'Hiking', 'Running', 'Skiing', 'Biking', 'Lifting')
for d_, sec in json.loads(rd(HERE, 'climb_after.json')): later(d_, 'Climbing', sec, dict(climb_days=1, climb_in_days=1))
for d_, sec in json.loads(rd(HERE, 'ski_2026.json')).get('lifts_after', []): later(d_, 'Lifting', sec, dict(lift_days=1))
for x in RUNS:                                           # one run a day; a day with two needs both adding here
    if x['date'] <= '2026-12-24': continue
    assert sum(y['date'] == x['date'] for y in RUNS) == 1, 'two runs on ' + x['date']
    k_ = 'trail' if x['trail'] else 'roadrun'
    if not any(c['date'] == x['date'] and 'Running' in c['what'].split(' · ') for c in D['calendar']): next(p for p in D['places'] if p['region'] == x['place'].split(', ')[-1])['days'] += 1
    later(x['date'], 'Running', x['seconds'], {k_ + '_days': 1, k_ + '_mi': x['miles'], 'human_ft': x['ft'] or 0, **({'trail_ft': x['ft'] or 0} if x['trail'] else {})})
# ---------- activities.js: road and gravel as separate rows ----------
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
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
# ---------- activities.js: no e-bike rides, anywhere (Ben, Dec 26 2026). ebike.json says how many there were each day ----------
if 'ebike_days' in cmp_:
    EB = json.loads(rd(HERE, 'ebike.json')); past_ = json.loads(rd(HERE, 'past.json'))['ride']; real = {x['date'] for x in RIDES + past_}
    assert cmp_['road_days'] and all(len([d for d in EB if d[:4] == y]) == cmp_['ebike_days']['y' + y] for y in ('2023', '2024', '2025', '2026')), 'an e-bike ride is missing from ebike.json'
    for c in [c for c in D['calendar'] if c['date'] in EB]:
        y = 'y' + c['year']; cmp_['activities'][y] -= EB[c['date']]
        if c['date'] in real: continue                  # a regular ride that day too
        w = [k for k in c['what'].split(' · ') if k != 'Biking']
        if w: c.update(what=' · '.join(w), family=w[0] if w[0] in ('Climbing', 'Hiking', 'Running', 'Skiing', 'Lifting') else 'Other')
        else: D['calendar'].remove(c); cmp_['active_days'][y] -= 1; next(m for m in D['monthly'] if m['month'] == c['date'][5:7])[y] -= 1
    t, by_day = 0, {}
    for x in RIDES: by_day[x['date']] = by_day.get(x['date'], 0) + x['seconds'] / 3600
    n = len(D['sport']['Biking']); D['sport']['Biking'] = []
    for i in range(n): t += by_day.get(D['ridge'][i]['date'], 0); D['sport']['Biking'].append(round(t, 2))
    was = 0
    for i in range(n):
        q = D['ridge'][i]; now = sum(v[i] for v in D['sport'].values()); q['y2026'] = round(now, 1); q['gain2026'] = round(now - was, 1); was = now
    feet_ = json.loads(rd(HERE, 'feet_2026.json')); h = D['headline'][0]
    cmp_['human_ft']['y2026'] = round(sum(v for x in feet_.values() for v in x.values()) + sum(x['ft'] or 0 for x in HIKES + RUNS + RIDES))      # 2023 to 2025 aren't shown anywhere, so their feet and hours still have e-bikes
    h.update(human_2026=cmp_['human_ft']['y2026'], everests=round(cmp_['human_ft']['y2026'] / 29032, 1), hours_2026=round(was))
    for key in ('activities', 'active_days', 'human_ft'): q = cmp_[key]; q['pct'] = round((q['y2026'] / q['y2025'] - 1) * 100)
    D['compare'] = [q for q in D['compare'] if not q['key'].startswith('ebike')]; cmp_ = {q['key']: q for q in D['compare']}
    for q in D['recaps']:
        q['text'] = re.sub(r'\n\t- \d+ E-Bike[^\n]*(\n\t\t- [^\n]*)*', '', q['text']); q['text'] = re.sub(r'Total Activities: \d+', 'Total Activities: %d' % cmp_['activities']['y' + q['year']], q['text'])
    wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
TOTAL = '%d hours over %d activities' % (D['headline'][0]['hours_2026'], cmp_['activities']['y2026'])

hours = sorted(((v[-1], k) for k, v in D['sport'].items() if k != 'Other'), reverse=True) + [(D['sport']['Other'][-1], 'Other')]
assert abs(sum(h for h, _ in hours) - D['headline'][0]['hours_2026']) < 1, hours
shutil.rmtree(os.path.join(T, '2026/activities'), ignore_errors=True)
for k in ('activities-draw.js', 'activities.css', 'dash.js'):
    if os.path.exists(os.path.join(T, 'assets', k)): os.remove(os.path.join(T, 'assets', k))

# ---------- Shared bar: two groups ----------
GROUPS = [[('#activities', 'Activities'), ('climbing', 'Climbing'), ('skiing', 'Skiing'), ('running', 'Running'), ('hiking', 'Hiking'), ('biking', 'Biking'), ('lifting', 'Lifting')],
          [('#content', 'Entertainment'), ('concerts', 'Concerts'), ('movies', 'Movies'), ('music', 'Music'), ('books', 'Books'), ('games', 'Games'), ('cube', 'Cube'), ('flights', 'Flights')]]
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
for slug in ('climbing', 'concerts', 'movies', 'music'):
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
.tb__l{align-items:baseline}.tb__name{display:inline-flex;align-items:baseline;gap:10px}.tb__name .mark{align-self:center;height:19px;width:auto}.tb__r{gap:34px}.tb__g{display:flex;gap:20px}
.tb__g a:first-child{color:var(--s-text)}
.tb__g+.tb__g{padding-left:34px;background:linear-gradient(var(--s-line),var(--s-line)) left center/1px 16px no-repeat}
@media(max-width:1560px){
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
BAR_CSS += '''/* cube times, on the year page and the Cube page */
:root{--cube:#a63a3f}:root[data-theme="dark"]{--cube:#dc6f72}
.cu{position:relative;height:var(--h,320px);margin:30px 0 40px 44px}.cu>*{position:absolute}.cu .g{left:0;right:0;height:1px;background:var(--s-line)}.cu .g span{position:absolute;right:calc(100% + 10px);top:-8px;font-size:12px;line-height:16px;color:var(--s-dim)}
.cu>svg{inset:0;width:100%!important;height:100%!important;overflow:visible}.cu>svg path{fill:none;stroke:var(--cube);stroke-width:1.5;vector-effect:non-scaling-stroke}
.cu .s{width:11px;height:11px;margin:-5.5px;border-radius:50%;background:var(--s-faint)}.cu .s::before{content:"";position:absolute;inset:-7px}.cu .s.b{width:15px;height:15px;margin:-7.5px;background:var(--cube)}
.cu .t{transform:translate(-50%,13px);font-size:13px;line-height:18px;color:var(--s-dim)}.cu .t.b{color:var(--s-text);font-weight:500}
.cu .c{top:-18px;bottom:0;width:0;border-left:1px dashed var(--s-faint)}.cu .c b{position:absolute;left:-11px;top:-4px;width:22px;height:22px;border:1px solid var(--s-text);border-radius:50%;background:var(--s-bg);font:400 12px/20px var(--font-body);text-align:center}
.cu .d{top:calc(100% + 10px);transform:translateX(-50%);font-size:12px;line-height:16px;color:var(--s-dim);white-space:nowrap}
.cbx{display:grid;grid-template-columns:150px minmax(0,1fr);gap:0 clamp(28px,5vw,72px);align-items:center}.cbx .cu{margin-top:20px}
:root{--pk:#1b1b1b;--px:#8d8d8b}:root[data-theme="dark"]{--pk:#000;--px:#5a5a5a}.pic .k{fill:var(--pk)}.pic .x{fill:var(--px)}.pic .w{fill:#fdfdfb}.pic .y{fill:#e6bd3f}.pic .b{fill:#3b6a9e}.pic .g{fill:#4b8454}.pic .r{fill:#b23f39}.pic .o{fill:#d47b3a}
.big .p{position:relative;aspect-ratio:54/62}.big svg{position:absolute;inset:0;width:100%;height:100%!important;opacity:0;transition:opacity .45s}.big svg.on{opacity:1}.big p{margin-top:12px;text-align:center;font-size:13px;color:var(--s-dim)}
.cbx .cu .s:not(.b){width:9px;height:9px;margin:-4.5px;border-radius:1px}.cbx .cu .s.b{width:var(--z);height:calc(var(--z)*1.148);margin:calc(var(--z)*-.574) calc(var(--z)*-.5);background:none;border-radius:0;z-index:1}.cbx .s svg{display:block;width:100%;height:100%!important}.cbx .cu .t.b{transform:translate(-50%,calc(var(--z)*.574 + 3px))}
@media(max-width:600px){.cbx{grid-template-columns:minmax(0,1fr)}.big{display:flex;align-items:center;gap:20px}.big .p{width:92px}.big p{margin:0}.cbx .cu{margin-top:26px;--z:26px!important}}
@media(prefers-reduced-motion:reduce){.big svg{transition:none}}
'''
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
BALL = {                                            # each sport's ball, 20x20 (Ben: a ticket didn't say which sport, and then the league rather than the sport)
    'Baseball': '<circle cx="10" cy="10" r="8.4"/><path d="M4.6 3.8c3 3.6 3 8.8 0 12.4M15.4 3.8c-3 3.6-3 8.8 0 12.4"/>',
    'Football': '<path d="M1.6 10C5 4.4 15 4.4 18.4 10 15 15.6 5 15.6 1.6 10z"/><path d="M6.6 10h6.8M8.4 8.6v2.8M10 8.6v2.8M11.6 8.6v2.8"/>',
    'Basketball': '<circle cx="10" cy="10" r="8.4"/><path d="M1.6 10h16.8M10 1.6v16.8M4.2 4c3.4 3.2 3.4 8.8 0 12M15.8 4c-3.4 3.2-3.4 8.8 0 12"/>',
    'Soccer': '<circle cx="10" cy="10" r="8.4"/><path d="M10 6.4l3.5 2.5-1.3 4.1H7.8L6.5 8.9zM10 6.4V1.8M13.5 8.9l4.5-1.4M12.2 13l2.8 3.7M7.8 13L5 16.7M6.5 8.9L2 7.5"/>',
    'Hockey': '<path d="M2 8v4.6c0 1.5 3.6 2.7 8 2.7s8-1.2 8-2.7V8"/><ellipse cx="10" cy="7.6" rx="8" ry="2.9"/>'}
def stadium(x): p = x['place'].split(', ')[-1]; return x['venue'] + ', ' + {'New Jersey': 'NJ'}.get(p, p)      # with its state, or the country abroad (Ben)
def ticket(x):                                       # a stub in the home team's colors with the score, then the date and stadium
    a, b = x['teams']; c = TEAMC[x['color'] if x['home'] is None else x['teams'][x['home']][1]]; d = dt.date.fromisoformat(x['date'])
    side = lambda t, o: '<span%s><em>%s</em><b>%d</b></span>' % (' class="lo"' if t[2] < o[2] else '', html.escape(t[1]), t[2])      # the team's name, not its code (Ben)
    say = '|'.join(['%s %d, %s %d' % (a[1], a[2], b[1], b[2]), '{0:%A}, {0:%B} {0.day}, {0.year}'.format(d), '%s, %s' % (x['venue'], x['place']), x['league'] + ('' if x['league'] == 'Friendly' else ' ' + x['sport'].lower())])
    return '<div class="tk" data-go="%s" style="--a:%s;--b:%s" data-h="%s"><div>%s%s</div><p><strong>%s</strong><span class="sp"><svg viewBox="0 0 20 20" aria-hidden="true">%s</svg>%s</span><span>%s</span></p></div>' % ('%s-%s' % (x['date'], b[0]), *c, html.escape(say), side(a, b), side(b, a), '{0:%b} {0.day}'.format(d), BALL[x['sport']], 'College ' + x['sport'].lower() if x['league'] == 'College' else x['league'], html.escape(stadium(x)))
BOOKS = json.loads(rd(HERE, 'books_2026.json')); bookid = lambda x: os.path.basename(x['cover'])[:-5]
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
def hits(k, days): return ''.join('<rect x="%.2f" y="0" width="23.08" height="110" fill="none" pointer-events="all" data-k="%s %d"%s/>' % (w * 1200 / 52, k, w, ' data-days="%s"' % ' '.join(days[w]) if w in days else '') for w in range(52))      # one per week to point at; hover text is filled in near the end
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
HKIND = {False: ('Day hike', '--pin2'), True: ('Backpacking', '--pin4')}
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

# Every day of the year, one cell each, Monday at the top 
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
                                ' style="--c:%s"' % split(c, pin) if c else '', ' data-w="%s" data-d="%s"' % (c['date'], c['date']) if c else '',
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
def axis_(k, L, t, color, hits=hits):                              # one sport's hours by week; t has each week's total
    top = next(n for n in (1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 30, 40) if n >= max(t.values())); by_ = {}
    for x in L: by_.setdefault(week(x['date']), []).append('%s@%.3f' % (x['date'], (x['base'] + x['h']) / top))      # each sport has its own scale (Ben asked)
    return ('<div class="ax"><b>%d h</b><b>%s</b><b>0</b><svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 .5H1200M0 55H1200" stroke="currentColor" stroke-opacity=".14" vector-effect="non-scaling-stroke"/>'
        '<path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".35" vector-effect="non-scaling-stroke"/>%s%s</svg><div>%s</div></div>') % (
        top, '%g' % (top / 2), blocks([(week(x['date']), x['base'] / top, x['h'] / top, color) for x in L]), hits(k, by_), ''.join('<span>%s</span>' % m for m in 'JFMAMJJASOND'))
AXES = {}                                               # each sport's little graph, which its own page has too (Ben)
def subs(base):
    say = dict(Climbing='%d outdoor pitches at 44 crags' % len(CLIMBS), Hiking='%s ft climbed, %d nights backpacking' % (format(round(hft), ','), nights), Running='%d miles over %d runs' % (round(rmiles), len(RUNS)),
               Skiing='%s runs at %s mountains' % (runs, mtns), Biking='%d miles over %d rides' % (round(bmiles), len(RIDES)), Lifting='%d hours' % round(D['sport']['Lifting'][-1]))
    assert len({x['Crag'] for x in CLIMBS}) == 44
    n = tally([x for x in D['calendar'] if x['year'] == '2026']); L = {}
    for k in say:
        h = D['sport'][k]; L[k] = [dict(date=str(dt.date(2026, 1, 1) + dt.timedelta(i)), h=v - (h[i - 1] if i else 0)) for i, v in enumerate(h) if v > (h[i - 1] if i else 0)]
    pin = dict(SPORTS); out = ''
    for i, (k, _) in enumerate(SPORTS):
        if k not in say: continue
        t = {}
        for x in L[k]: x['base'] = t.get(week(x['date']), 0); t[week(x['date'])] = x['base'] + x['h']
        AXES[k] = axis_(k, L[k], t, pin[k])
        out += '<a class="sub" href="%s%s/" data-s="%d" data-c="%s" style="--c:var(%s)"><header><h3><i></i><span>%s</span></h3><p>%d of 365 days</p></header><p>%s</p>%s</a>\n' % (base, k.lower(), i, pin[k], pin[k], k, n[k], say[k], AXES[k])
    return '<div class="subs">\n%s</div>\n<!--/subs-->\n' % out
# Hours so far this year, stacked by sport. Last in Activities, the size of one sport's graph with its key beside it, and without lines for earlier years (both Ben's requests)
def stack_(name, line, runs, unit, ticks, tick, y=2026):           # runs: sport -> running total by day, bottom of the stack last
    R_, n = [str(dt.date(y, 1, 1) + dt.timedelta(i)) for i in range(365)], min(365, max(map(len, runs.values()))); top = sum(v[-1] for v in runs.values()) * 1.04
    X, Y = lambda i: '%.4g' % (i / 365 * 1200), lambda v: '%.4g' % (260 - v / top * 260)
    days, under, out = list(range(0, n, 2)) + ([n - 1] if (n - 1) % 2 else []), [0] * n, ''
    for k, c in SPORTS[:6][::-1] + SPORTS[6:]:
        if k not in runs: continue
        over = [a + b for a, b in zip(under, runs[k])]
        out += '<path data-s="%d" fill="var(%s)" d="M%sZ"/>' % ([q for q, _ in SPORTS].index(k), c, 'L'.join(['%s %s' % (X(i + 1), Y(over[i])) for i in days] + ['%s %s' % (X(i + 1), Y(under[i])) for i in days[::-1]])); under = over
    for w in range(52):
        i = min(w * 7 + 6, 364) if w < 51 else 364; L = ['By ' + nice(R_[i])] + (['%s %s' % (fmt(under[i]), unit)] if i < n else ['%s %s so far' % (fmt(under[-1]), unit)] if w * 7 < n else [])
        out += '<rect x="%.2f" y="0" width="23.08" height="260" fill="none" pointer-events="all" data-end="%s" data-h="%s"/>' % (w * 1200 / 52, R_[i], '|'.join(L))
    return ('<div><h3>%s</h3><p>%s</p><div class="hc">%s<svg viewBox="0 0 1200 260" preserveAspectRatio="none" role="img" aria-label="Running total of %s in %d by sport">%s</svg></div><div class="hm" aria-hidden="true">%s</div></div>'
            % (name, line, ''.join('<b style="top:%.2f%%">%s</b>' % (100 - v / top * 100, tick(v)) for v in ticks), unit, y, out, ''.join('<span>%s</span>' % m for m in 'JFMAMJJASOND')))
def hours_chart(base):
    H, n = D['headline'][0], len(D['sport']['Climbing']); day = json.loads(rd(HERE, 'feet_2026.json')); feet = {}      # outdoor climbing feet by day; the rest is on each sport's page
    for k, L in (('Hiking', HIKES), ('Running', RUNS), ('Biking', RIDES)):
        for x in L: day.setdefault(x['date'], {}); day[x['date']][k] = day[x['date']].get(k, 0) + (x['ft'] or 0)
    for k in ('Climbing', 'Hiking', 'Running', 'Biking'):
        t = 0; feet[k] = []
        for q in D['ridge'][:n]: t += day.get(q['date'], {}).get(k, 0); feet[k].append(t)
    assert abs(sum(v[-1] for v in feet.values()) - H['human_2026']) < 50, ('feet by sport do not add up to activities.js', sum(v[-1] for v in feet.values()), H['human_2026'])
    key = '<b></b><b>Hours</b><b>Feet</b>' + ''.join('<span><i style="background:var(%s)"></i>%s</span><em>%s</em><em>%s</em>' % (c, k if k == 'Other' else '<a href="%s%s/">%s</a>' % (base, k.lower(), k), fmt(D['sport'][k][-1]), fmt(feet[k][-1]) if k in feet else '') for k, c in SPORTS)
    return '<div class="row main hrs">%s%s<div class="hk">%s</div></div><!--/main-->\n' % (stack_('Hours', '%s hours' % fmt(H['hours_2026']), D['sport'], 'hours', (200, 400, 600), lambda v: '%d%s' % (v, ' h' * (v == 600))),
        stack_('Elevation gain', '%s feet' % fmt(H['human_2026']), feet, 'feet', (50000, 100000, 150000), lambda v: '%dk%s' % (v / 1000, ' ft' * (v == 150000))), key)
# The Music row: the ten albums I played most each month, ranked from the top, repeats and all (Ben: "I want the data to be true"). A column is as tall as all the plays that month, albums or not
NOCOVER = {'augustine-wishful-thinking', 'dylan-gardner-adventures-in-real-time', 'charles-wesley-godwin-lonely-mountain-town', 'oliver-hazard-wild-eyed-blue-living-room-version'}
def month_covers(up, y=2026):
    A = json.loads(rd(HERE, 'music_albums.json')); P, N = A['row'] if y == 2026 else A['rows'][str(y)], A['names']; assert P['year'] == y and sum(P['by']) == P['plays']; out, mean = '', P['plays'] / 12; pre = '' if y == 2026 else '%d.' % y; that = 'this year' if y == 2026 else 'in %d' % y
    for at, (m, L, all_) in enumerate(zip('January February March April May June July August September October November December'.split(), P['months'], P['by'])):
        assert len(L) == 10; ten = sum(x[1] for x in L); tall = 2.5 * all_ / mean; best = [(0, [])] + [None] * 10      # a column is 1 wide and this tall
        for b in range(1, 11):                       # rows of covers, in order, cut where the covers come out closest to square
            for a in range(b):
                h = sum(x[1] for x in L[a:b]) / ten * tall; c = best[a][0] + sum(abs(math.log(x[1] / ten * tall / h / h)) * (x[1] / ten + .05) for x in L[a:b])
                if best[b] is None or c < best[b][0]: best[b] = (c, best[a][1] + [(a, b)])
        t = ''
        for a, b in best[10][1]:
            q = ''
            for i in range(a, b):
                k, n, all_y = L[i]; here = os.path.exists(os.path.join(ROOT, 'images/trackers/albums', k + '.webp')); assert here or k in NOCOVER, ('no cover', k)
                tip = html.escape('%s|%s|No. %d in %s, %d plays|%s plays %s' % (N[k][0], N[k][1], i + 1, m, n, fmt(all_y), that))
                q += '<img style="flex-grow:%d" src="%simages/trackers/albums/%s.webp" alt="%s" loading="lazy" data-go="%s%s.%s" data-h="%s">' % (n, up, k, html.escape('%s by %s' % tuple(N[k])), pre, m[:3].lower(), k, tip) if here else '<u style="flex-grow:%d" data-go="%s%s.%s" data-h="%s"></u>' % (n, pre, m[:3].lower(), k, tip)
            t += '<div style="flex-grow:%d">%s</div>' % (sum(x[1] for x in L[a:b]), q)
        t += ''.join('<i%s style="bottom:%.2f%%"><em>%s</em></i>' % (' class="hi"' if v > 1.05 * max(P['by'][at // 4 * 4:at // 4 * 4 + 4]) else '', v / all_ * 100, fmt(v)) for v in ((0, 500, 1000, 1500) if y == 2026 else range(0, max(P['by']) + 500, 1000)))      # the plays axis: each month draws its own piece of the lines, behind the covers
        out += '<div><div style="--r:%.5f">%s</div><p><b>%s</b><span>%s</span></p></div>' % (1 / tall, t, m[:3], fmt(all_))
    return '<div class="mu">%s</div>' % out
def music_row(base, up, y=2026):
    P = json.loads(rd(HERE, 'music_albums.json')); P = P['row'] if y == 2026 else P['rows'][str(y)]
    return '<a class="row" href="%smusic/%s"><header><h3>Music</h3><p>%s plays from %s artists</p></header><p class="pv">Ten most played albums each month. Bigger cover, more plays.</p>%s</a>' % (base, '' if y == 2026 else '#%d' % y, fmt(P['plays']), fmt(P['artists']), month_covers(up, y))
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
# The Flights row: the year as one line hopping from airport to airport, a hop per flight, as high as the flight was long, a color per place. trips_2026.json has each trip's first flight
PLANE = 'M5.500 0C5.500 .7 4.600 1 3.600 1H1.600L-1 4.800H-2.300L-1 1H-3.300L-4.400 2.300H-5.400L-4.700 0L-5.400 -2.300H-4.400L-3.300 -1H-1L-2.300 -4.800H-1L1.600 -1H3.600C4.600 -1 5.500 -.7 5.500 0Z'
def trips_(F):                                          # the flights of each trip; before 2026 the dates are months, so a trip goes by its first flight's place in the year
    if F[0]['year'] == 2026: G = json.loads(rd(HERE, 'trips_2026.json')); at = [next(i for i, x in enumerate(F) if x['date'] == t['date']) for t in G]
    else: G = json.loads(rd(HERE, 'trips_past.json'))[str(F[0]['year'])]; at = [t['at'] for t in G]
    assert at[0] == 0 and at == sorted(set(at)) and at[-1] < len(F); return [[(t, x) for x in F[a:b]] for t, a, b in zip(G, at, at[1:] + [len(F)])]
day1 = lambda d: dt.date.fromisoformat((d + '-01')[:10])
when1 = lambda d: nice(d) if len(d) == 10 else '{0:%B %Y}'.format(day1(d))
def hops_(F):
    T_ = trips_(F); far = max(x['miles'] for x in F)
    town = lambda k: re.sub(r' (Ezeiza|Aeroparque)$', '', AIR['airports'][k][0])
    def draw(cls, W, n):                             # n rows, cut between trips so each holds about as many flights
        rows, k = [[]], 0
        for t in T_:
            if k + len(t) / 2 > len(F) / n * len(rows): rows.append([])
            rows[-1] += t; k += len(t)
        out, y = '', 0
        for r in rows:
            top = max(x['miles'] for t, x in r) / far * 70; y += top + 14
            cuts = sum(a[1]['b'] != b[1]['a'] for a, b in zip(r, r[1:])); room = W - 28 - cuts * 26 - len(r) * 27; per = min(room / sum(x['miles'] ** .5 for t, x in r), .6 if F[0]['year'] == 2026 else 2); assert room > 0, (cls, room)
            X, was, trip = 14, None, None; out += '<g transform="translate(0 %.1f)">' % y
            stop = lambda k: '<text x="%.1f" y="15"%s>%s</text><circle cx="%.1f" cy="0" r="2"/>' % (X, ' class="home"' * (k == 'DEN'), k, X)
            for t, x in r:
                if x['a'] != was: X += 26 * (was is not None); out += stop(x['a'])
                if t is not trip: out += '<text class="mo" x="%.1f" y="30">%s</text>' % (X, '{0:%b}'.format(day1(x['date'])).upper()); trip = t
                w, h = 27 + per * x['miles'] ** .5, x['miles'] / far * 70; tip = html.escape('|'.join(['%s to %s' % (town(x['a']), town(x['b'])), when1(x['date']), '%s miles, %.1f hours' % (fmt(x['miles']), x['hours']), 'Trip to ' + t['name']]))
                out += ('<g style="color:%s"><path class="hp" d="M%.1f 0a%.2f %.2f 0 0 1 %.2f %.2fa%.2f %.2f 0 0 1 %.2f %.2f"/><path class="pl" transform="translate(%.1f %.1f)" d="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" data-go="%s" data-h="%s"/></g>'
                        % (t['color'], X, w / 2, h, w / 2, -h, w / 2, h, w / 2, h, X + w / 2, -h, PLANE, X, -top - 8, w, top + 26, '%s-%s-%s' % (x['date'], x['a'], x['b']), tip))
                X += w; was = x['b']; out += stop(was)
            out += '</g>'; y += 44
        return '<svg class="%s" viewBox="0 0 %d %.0f" role="img" aria-label="Every flight of %d in order">%s</svg>' % (cls, W, y - 8, F[0]['year'], out)
    return '<div class="hop">%s</div>' % (draw('h1', 1104, 1) + draw('h2', 640, 2) + draw('h3', 342, 4))
def hops(base, up, F):
    return ('<a class="row" href="%sflights/%s"><header><h3>Flights</h3><p>%d flights, %s miles</p></header>%s</a>\n'
            % (base, '' if F[0]['year'] == 2026 else '#%d' % F[0]['year'], len(F), fmt(sum(x['miles'] for x in F)), hops_(F)))
# Under it, a plane flying them all over a world map (Ben's idea). fly.js moves it; without it, or with motion turned off, the finished map shows
def fly(up, F):                                         # drawn at 42% of its height (Ben), so everything on it goes through flat()
    flat = lambda y: 14 + (y - 14) * .42; low = lambda d: re.sub(r'([ML][\d.-]+) ([\d.-]+)', lambda m: '%s %.1f' % (m[1], flat(float(m[2]))), d); spot = lambda k: (lambda p: (p[0], flat(p[1])))(sky(*AIR['airports'][k][2:]))
    G = [t for q in trips_(F) for t, _ in q]; town = lambda k: re.sub(r' (Ezeiza|Aeroparque)$', '', AIR['airports'][k][0]); out, was, ends = '', None, {}
    for n, x in enumerate(F):
        c = G[n]['color']
        if was and was != x['a']: out += '<path class="lg gap" data-a="%s" data-b="%s" d="%s"/>' % (was, x['a'], low(arc(was, x['a'])))
        d = low(arc(x['a'], x['b'])); assert d.count('M') == 1, x      # a route over the map's edge would need two pieces
        out += '<path class="lg" style="color:%s" data-a="%s" data-b="%s" data-mi="%d" data-no="%d" data-id="%s" data-w="%s" data-n="%s to %s" d="%s"/>' % (c, x['a'], x['b'], x['miles'], n, '%s-%s-%s' % (x['date'], x['a'], x['b']), when1(x['date']), town(x['a']), town(x['b']), d); was = x['b']
        for k in (x['a'], x['b']): ends.setdefault(k, []).append(n)
    dots = ''.join('<g data-h="%s (%s)|%d flight%s in or out"><circle class="ap" data-k="%s" cx="%.1f" cy="%.1f" r="1"/><circle class="near" cx="%.1f" cy="%.1f" r="1"/></g>' % ((town(k), k, len(ns), 's' * (len(ns) > 1), k) + spot(k) * 2) for k, ns in ends.items())
    return ('<!--fly--><div class="fly" data-n="%d" data-end="All of %d"><svg viewBox="0 14 1000 192" role="img" aria-label="World map of every flight of %d"><path class="land" transform="matrix(1 0 0 .42 0 8.12)" d="%s"/>%s%s<text class="la"></text><text class="lb"></text><g class="jet"><path d="%s"/></g></svg><input type="range" min="0" max="1" step="any" value="0" aria-label="Slide through the year’s flights">'
            '<div class="ff"><b class="fn">All of %d</b><span class="fw">%d flights</span><span class="fm">%s miles</span><button type="button">Pause</button></div></div><script src="%strackers/assets/fly.js"></script><!--/fly-->\n' % (len(F), F[0]['year'], F[0]['year'], AIR['land'], out, dots, PLANE, F[0]['year'], len(F), fmt(sum(x['miles'] for x in F)), up))
CAL_JS = '''<script>(function(){var c=document.querySelector('.cals'),M=+c.querySelector('.cal').dataset.y,k=[],n=[].slice.call(c.querySelectorAll('.cn'));n.forEach(function(p){p.dataset.t=p.textContent});
c.querySelectorAll('.cal').forEach(function(l){var y=+l.dataset.y,f=+(l.dataset.from||0);[].forEach.call(l.children,function(e,i){i+=f;k.push(e);e.y=y;
e.dataset.h=new Date(y,0,1+i).toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric',year:y<2026?'numeric':undefined})+'|'+(e.dataset.w||(y<2026||i<LAST?'Rest day':'Not added yet'))})});
document.querySelectorAll('.sub,.ck span').forEach(function(a){function on(){k.forEach(function(i){var y=(i.dataset.s||'').indexOf(a.dataset.s)>=0;i.classList.toggle('off',!y);i.classList.toggle('one',y)});c.style.setProperty('--one','var('+a.dataset.c+')');
n.forEach(function(p){var y=+p.dataset.y,d=k.filter(function(i){return i.y===y&&(i.dataset.s||'').indexOf(a.dataset.s)>=0}).length,w=a.querySelector('h3 span')||a;w=w.textContent.toLowerCase();p.textContent=d+(d===1?' day':' days')+(y===M?' of '+(w==='other'?'other things':w):'')})}
function off(){k.forEach(function(i){i.classList.remove('off','one')});n.forEach(function(p){p.textContent=p.dataset.t})}
a.addEventListener('pointerenter',on);a.addEventListener('focus',on);a.addEventListener('pointerleave',off);a.addEventListener('blur',off)})})()</script>'''

TICKET_CSS = rd(HERE, 'log.css').split('/* tickets */\n')[1].split('/* end tickets */')[0]
YEAR_CSS = """
/* Activities and Content groups (_tools/sports.py) */
.top{display:flex;justify-content:space-between;align-items:flex-end;gap:14px 32px;flex-wrap:wrap}.years{display:flex;gap:4px 20px;padding-bottom:6px}.years a{padding:4px 0;border-bottom:1px solid transparent;font:300 13px/1.6 var(--font-body);letter-spacing:.12em;color:var(--s-dim);text-decoration:none}.years a[aria-current],.years a:hover{color:var(--s-text)}.years a[aria-current]{border-color:var(--s-text)}
h1{font-size:clamp(54px,7.5vw,92px);line-height:.95}main{padding-top:clamp(40px,5vw,68px)}.lede{margin-top:18px}
.cat{font:300 clamp(40px,5vw,62px)/1 var(--font-display);letter-spacing:-.01em;margin-top:clamp(52px,6vw,76px);scroll-margin-top:80px}
.cat+.mo{margin-top:28px}
.row{padding:22px 0 40px}.row header{margin-bottom:22px}
.row h3{font:300 clamp(28px,3.4vw,40px)/1 var(--font-display)}.row:hover h3{font-style:italic}div.row:hover h3{font-style:normal}
.cal{display:grid;grid-template-columns:repeat(var(--n,53),1fr);grid-template-rows:repeat(7,auto);grid-auto-flow:column;gap:clamp(1px,.25vw,3px)}
.bk{display:grid;grid-template-columns:repeat(3,1fr);gap:28px 36px}.bk div{display:flex;gap:18px;align-items:flex-end}.bk img{flex:none;width:clamp(84px,9.5vw,120px);height:auto;display:block}
.bk b{display:block;font:300 clamp(21px,2.2vw,26px)/1.12 var(--font-display);color:var(--s-text);margin-bottom:4px}.bk span{font-size:13px;color:var(--s-dim)}.bk .st{display:block;margin-top:6px;font-size:14px;letter-spacing:.12em;color:var(--s-text)}.bk .st i{font-style:normal;color:var(--s-line)}
@media(max-width:640px){.bk{grid-template-columns:1fr}}
.subs{display:grid;grid-template-columns:repeat(3,1fr);gap:36px clamp(28px,4vw,56px);padding:4px 0 20px}.sub{display:block;color:inherit;text-decoration:none}
.sub header{display:flex;justify-content:space-between;align-items:baseline}.sub h3{font:300 24px/1.1 var(--font-display)}.sub h3 i{display:inline-block;width:9px;height:9px;margin-right:10px;vertical-align:.12em;background:var(--c)}.sub:hover h3 span{font-style:italic}.sub:focus-visible{outline:1px solid var(--s-text);outline-offset:6px}
.sub p{font-size:13px;color:var(--s-dim)}.sub>p{margin-top:4px}.sub .ax{position:relative;margin-top:16px;padding-left:34px}.sub svg{display:block;width:100%;height:76px;overflow:visible}.sub .ax b{position:absolute;left:0;top:0;font-weight:400;font-size:11px;line-height:1;color:var(--s-dim);transform:translateY(-50%)}.sub .ax b:nth-of-type(2){top:38px}.sub .ax b:nth-of-type(3){top:76px}.sub .ax div{display:grid;grid-template-columns:repeat(12,1fr);margin-top:6px;font-size:11px;line-height:1.3;color:var(--s-dim)}.subs+.nt{font-size:13px;color:var(--s-dim);padding-bottom:12px}.row.main{padding-bottom:26px}.cat+.row{margin-top:28px}.mo.in{margin:0;padding-bottom:10px}
.gigs{display:flex;gap:16px}.gigs h4{font-weight:400;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--s-faint);margin-bottom:10px}.gigs>div>div{display:flex;gap:3px}.gigs figure{flex:1 1 0;min-width:0;margin:0}
.gigs img{display:block;width:100%;aspect-ratio:1/2;object-fit:cover}.gigs figcaption{margin-top:9px;font-size:10.5px;letter-spacing:-.015em;line-height:1.35;color:var(--s-dim);hyphens:auto;overflow-wrap:break-word}.gigs b{display:block;font-weight:400;color:var(--s-text)}
.gigs.lots{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:26px 6px}.gigs.lots>div,.gigs.lots>div>div{display:contents}.gigs.lots h4{display:none}.gigs.lots img{aspect-ratio:3/4}
@media(max-width:1180px){.gigs,.gigs.lots{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:18px 5px}.gigs>div,.gigs>div>div{display:contents}.gigs h4{display:none}.gigs img{aspect-ratio:3/4}.gigs figcaption{font-size:11px;letter-spacing:0}}@media(max-width:860px){.gigs,.gigs.lots{grid-template-columns:repeat(5,minmax(0,1fr))}}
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
.mu{--g:clamp(6px,.9vw,12px);display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:26px var(--g);align-items:end;padding-left:38px}.mu i{position:absolute;left:0;width:calc(100% + var(--g));height:1px;background:var(--s-line);z-index:-1}.mu>div:last-child i{width:100%}.mu em{display:none;position:absolute;right:100%;bottom:0;margin-right:9px;transform:translateY(50%);font:400 11px/1 var(--font-body);color:var(--s-faint)}.mu>div:first-child em{display:block}.mu>div>div{position:relative;isolation:isolate;display:flex;flex-direction:column;gap:2px;aspect-ratio:var(--r)}.mu>div>div>div{display:flex;gap:2px;flex:1 1 0;min-height:0}.mu img,.mu u{display:block;flex:1 1 0;width:0;min-width:0;height:100%;object-fit:cover}.mu u{background:var(--s-line)}
.mu p{margin-top:9px;font-size:12px;line-height:1.3}.mu b{display:block;font-weight:400;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--s-faint)}@media(max-width:760px){.mu .hi{display:none}.mu{grid-template-columns:repeat(4,minmax(0,1fr));row-gap:44px}.mu>div:nth-child(4n+1) em{display:block}.mu>div:nth-child(4n) i{width:100%}}
.hop svg{display:none;width:100%;height:auto;overflow:visible}.hop .h1{display:block}.hop text{font:400 10px/1 var(--font-body);text-anchor:middle;fill:var(--s-dim)}.hop .home{fill:var(--s-text);font-weight:500}.hop .mo{font-size:9px;letter-spacing:.1em;fill:var(--s-faint)}
.hop circle{fill:var(--s-text)}.hop .hp{fill:currentColor;fill-opacity:.14;stroke:currentColor;stroke-width:1.8}.hop .pl{fill:currentColor;stroke:var(--s-bg);stroke-width:1.6;paint-order:stroke}.hop rect{fill:none;pointer-events:all}.hop g:hover>.hp,.hop .on>.hp{fill-opacity:.4}
.fly{margin:-8px 0 48px;--z:1}.fly svg{display:block;width:100%;height:auto;overflow:hidden}.fly .land{fill:var(--s-soft)}.fly .lg{fill:none;stroke:currentColor;stroke-width:calc(1.6px*var(--z));stroke-linecap:round}.fly .gap{stroke:var(--s-faint);stroke-width:calc(1.2px*var(--z));stroke-dasharray:calc(1px*var(--z)) calc(5px*var(--z))}
.fly .ap{r:calc(2px*var(--z));fill:var(--s-faint)}.fly .ap.in{r:calc(3px*var(--z));fill:var(--s-text)}.fly .near{r:calc(9px*var(--z));fill:transparent}.fly .jet{fill:currentColor;stroke:var(--s-bg);stroke-width:1.2;paint-order:stroke;pointer-events:none;visibility:hidden}
.fly text{font:500 calc(12px*var(--z))/1 var(--font-body);fill:var(--s-text);stroke:var(--s-bg);stroke-width:calc(3px*var(--z));paint-order:stroke;pointer-events:none}
.fly input{appearance:none;-webkit-appearance:none;display:block;width:100%;height:28px;margin:10px 0 0;background:none;cursor:pointer}.fly input::-webkit-slider-runnable-track{height:1px;background:var(--s-faint)}.fly input::-moz-range-track{height:1px;background:var(--s-faint)}
.fly input::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;margin-top:-7.5px;border:0;border-radius:50%;background:var(--s-text)}.fly input::-moz-range-thumb{width:16px;height:16px;border:0;border-radius:50%;background:var(--s-text)}.fly input:focus-visible{outline:1px solid var(--s-text);outline-offset:2px}
.ff{display:flex;align-items:baseline;gap:6px 20px;margin-top:6px;font-size:14px;color:var(--s-dim);font-variant-numeric:tabular-nums}.ff b{font:300 24px/1.2 var(--font-display);color:var(--s-text)}.ff .fm{margin-left:auto}.ff button{font:inherit;color:inherit;background:none;border:0;padding:0;min-width:46px;text-align:right;text-decoration:underline;text-underline-offset:4px;cursor:pointer}.ff button:hover{color:var(--s-text)}
@media(max-width:600px){.ff{display:grid;grid-template-columns:1fr auto}.ff .fw{order:1}.ff .fm{order:2;margin:0;text-align:right}}
@media(max-width:1000px){.hop .h1{display:none}.hop .h2{display:block}}@media(max-width:600px){.hop .h2{display:none}.hop .h3{display:block}}
.cal{position:relative}
.cal i{aspect-ratio:1;background:var(--c,var(--s-soft))}.cal i.one{background:var(--one)}.cal i.off{background:var(--s-soft)}.cal i:hover{background:var(--s-text)}
"""
wr(rd(HERE, 'fly.js'), T, 'assets/fly.js')
css = rd(T, 'assets/year.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + YEAR_CSS + TICKET_CSS, T, 'assets/year.css')

def cals_(y):                                           # one year big, the other three beside it
    return ('<div class="row main"><div class="cals"><div><header><h3>%d calendar</h3><p class="cn" data-y="%d">%d days / %d activities</p></header><div class="key ck">%s</div>%s</div><div class="old">%s</div></div></div><!--/main-->\n' % (y, y, calendar(y)[0], cmp_['activities']['y%d' % y], ''.join('<span data-s="%d" data-c="%s"><i style="background:var(%s)"></i>%s</span>' % (i, c, c, k) for i, (k, c) in enumerate(SPORTS)), halves(y), ''.join(
        '<div><p><b>%d</b><span class="cn" data-y="%d">%d days / %d activities</span></p>%s</div>' % (z, z, calendar(z)[0], cmp_['activities']['y%d' % z], halves(z, False)) for z in (2026, 2025, 2024, 2023) if z != y)))
THROUGH = '2026-12-30'                                  # the last day Ben has told me about, so a day with nothing says Rest day
def head_(y, here):                                     # the title, and a link to each year's page (Ben: 2026 first, with the earlier years a click away). here: where this page is
    return '<div class="top"><h1>Ben’s %d</h1><nav class="years" aria-label="Year">%s</nav></div>' % (y, ''.join('<a href="%s"%s>%d</a>' % (
        (here if z == 2026 else here + '%d/' % z), ' aria-current="page"' if z == y else '', z) for z in (2026, 2025, 2024, 2023)))
for f, up in (('index.html', '../'), ('2026/index.html', '../../')):
    s = regroup(rd(T, f), up, None)
    base = re.search(r'<a class="row" href="([^"]*)concerts/">', s)[1]
    s = re.sub(r'A year of [^"]*?, on one page', 'A year of climbing, skiing, running, hiking, biking, lifting, concerts, games, movies, music, books, cube and flights, on one page', s)
    s = re.sub(r'content="Activities, climbing,[^"]*? across 2026"', 'content="Activities, climbing, skiing, running, hiking, biking, lifting, concerts, games, movies, music, books, cube and flights across 2026"', s)
    s = re.sub(r'images/og-(?:trackers|calendar-2026)\.jpg', 'images/og-calendar-2026.jpg', s); s = re.sub(r'(og:image:alt" content=")[^"]*', r'\1Calendar of 2026, each day colored by the sports I did', s)      # the link preview is the calendar (Ben)
    s, n = re.subn(r'(?:<div class="top">)?<h1>(?:Ben’s )?2026</h1>(?:<nav class="years".*?</nav></div>)?', lambda m: head_(2026, './' if f == 'index.html' else '../'), s); assert n == 1      # Ben asked
    s = re.sub(r'(<p class="lede">)[^<]*', r'\1What I did this year, and how much.', s, count=1)      # Ben picked this wording
    s = s.replace('id="content">Content</h2>', 'id="content">Entertainment</h2>')      # what it was called first
    if 'class="cat"' not in s:
        mo = re.search(r'<div class="mo".*?</div>\n', s, re.S)[0]
        s = s.replace(mo, '<h2 class="cat" id="activities">Activities</h2>\n' + mo, 1)
        s = re.sub(r'(<a class="row".*?<header>)<h2>(.*?)</h2>', r'\1<h3>\2</h3>', s)
        i = s.index('<a class="row" href="%sconcerts/">' % base)
        s = s[:i] + '<h2 class="cat" id="content">Entertainment</h2>\n' + mo + s[i:]
    s = re.sub(r'<a class="row(?: main(?: hrs)?)?" href="[^"]*activities/">.*?</a>\n(?:<script>.*?</script>\n)?', '', s, flags=re.S)
    s = re.sub(r'<!--fly-->.*?<!--/fly-->\n', '', s, flags=re.S)
    s = re.sub(r'<div class="row main(?: hrs)?">.*?<!--/main-->\n', '', s, flags=re.S)
    s = re.sub(r'<div class="subs">.*?<!--/subs-->\n(?:<script>.*?</script>\n)?', '', s, flags=re.S)      # publish.py's all-sports graph, which Ben removed, and our calendar
    s = re.sub(r'<a class="row" href="[^"]*(?:climbing|skiing|running|hiking|biking|lifting|games|books|cube|flights)/">.*?</a>\n', '', s, flags=re.S)
    s = re.sub(r'(id="activities">Activities</h2>\n)<div class="mo".*?</div>\n', r'\1', s, flags=re.S)      # the months are on the graphs themselves
    cal = cals_(2026)
    i = s.index('<h2 class="cat" id="content">'); s = s[:i] + cal + subs(base) + CAL_JS.replace('LAST', str(yday(max(D['headline'][0]['through'], THROUGH)) + 1)) + '\n' + hours_chart(base) + s[i:]
    F26 = [x for x in FL if x['year'] == 2026]; weekly(F26, 'miles')
    end = ('<a class="row" href="%sbooks/"><header><h3>Books</h3><p>%d books</p></header><div class="bk">%s</div></a>\n'
           % (base, len(BOOKS), ''.join('<div data-go="%s"><img src="%s%s" alt="" width="480" height="725" loading="lazy" data-h="%s"><p><b>%s</b><span>%s</span>%s</p></div>' % (bookid(x), up, x['cover'], 'Finished ' + (nice(x['date']) if len(x['date']) == 10 else '{0:%B}'.format(dt.date.fromisoformat(x['date'] + '-01'))), html.escape(x['title']), html.escape(x['author']), stars(x['stars'])) for x in BOOKS)))
    end += hops(base, up, F26) + fly(up, F26)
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
YEARS = ('2026', '2025', '2024', '2023')               # what activities.js covers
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
def check(L, pre, unit='mi', key='miles'):              # each year has to agree with activities.js
    for y in YEARS:
        l = inview(L, y); got = (len({x['date'] for x in l}), sum(x[key] for x in l)); want = (cmp_[pre + '_days']['y' + y], cmp_[pre + '_' + unit]['y' + y])
        assert got[0] == want[0] and abs(got[1] - want[1]) < 1.5 * (unit == 'ft') + .11, (pre, y, got, want)
ABROAD = {'Canada', 'Slovenia', 'South Korea', 'Argentina', 'Switzerland'}
def spots(L):
    r = {x['place'].split(', ')[-1] for x in L if x['place']} - {'Indoors'}; a = len(r & ABROAD)
    if not r: return ''
    return many(len(r) - a, 'state') + (', %d countries' % (a + 1) if a else '')
def daytot(L, v):                                       # how many days had that sport, first on every page (Ben)
    n = len({x['date'] for x in L}); return ('Days', fmt(n), 'Since %s' % L[0]['date'][:4] if v == 'all' else '%.0f%% of the year' % (n / 365 * 100))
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
    for k, c in (('runs', 'ski_runs'), ('vert', 'ski_vert')):
        assert abs(sum(x.get(k) or 0 for x in l) - cmp_[c]['y' + y]) == 0, (y, k, sum(x.get(k) or 0 for x in l), cmp_[c]['y' + y])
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
    return tot([('Days', d, '%s runs' % fmt(total_('ski_runs', v))), ('Vertical feet', fmt(total_('ski_vert', v)), '≈ %.1f Everests, all downhill' % (total_('ski_vert', v) / 29032)),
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

<!--hours Skiing-->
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

<p class="note src">Runs and vertical come from Slopes, which I started using in March 2023. The 11 ski days before that only count as days, and as miles where my watch had them. Maps come from Strava’s GPS, so days that never got there have none.{CREDIT}</p>'''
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
    if f == 0: return tot([daytot(L, v), ('Miles', fmt(m), '%.1f a run on average' % (m / len(L))), ('Runs', len(L), spots(L)), ('Longest run', '%.1f<small class="u"> mi</small>' % max(x['miles'] for x in L), nice(max(L, key=lambda x: x['miles'])['date'])),
                               ('Hours', fmt(s / 3600), '%s a mile on average' % pace(dict(seconds=s, miles=m)))])
    trail = sum(x['miles'] for x in L if x['trail'])
    return tot([daytot(L, v), ('Miles', fmt(m), '%s of them on trails' % fmt(trail) if trail else 'All on roads and tracks'), ('Runs', len(L), spots(L)),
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

<!--hours Running-->
{views(trails, 'section')}
<p class="note src">Runs come from Strava since April 2023. Runs from July 2017 to May 2019 come from an old Garmin and have no routes, places or elevation. I have nothing for 2020 to 2022 except one short run. Paces use moving time.{CREDIT}Runs that start or end near home are cut short on the map.</p>'''
def outing(x, t, g): return dict(d=x['date'], n=x['name'], p=x['place'], t='%.1f miles  ·  ' % x['miles'] + ('%s ft climbed  ·  ' % fmt(x['ft']) if round(x['ft']) else '') + t, **({'c': x['photos']} if x.get('photos') else {}), **g)
rjs = dump([outing(x, pace(x) + ' /mi', g) for x, g in zip(RAN, mapped('run', RAN, lambda x: KIND[x['trail']][1]))])
wr(page('running', 'Running', 'running', desc, body, rjs, 'sport'), T, '2026/running/index.html')
print('running:', {y: '%d runs, %.1f mi' % (len(inview(RAN, y)), sum(x['miles'] for x in inview(RAN, y))) for y in VIEWS[1:]})

# ---------- Hiking page ----------
for x in HIKES: x['hi'] = x.get('hi') or max(x['elev'] or [0])                # Chihuahua Lake's is typed in: the lake's own elevation, 12,175 from the Forest Service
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
    return tot([daytot(L, v), ('Feet climbed', fmt(f), '≈ %.1f Everests' % (f / 29032)), ('Miles', fmt(m), '%s hours moving' % fmt(s / 3600)), ('Hikes', len(L), spots(L)),
                ('Nights', total_('nights', v), '%d backpacking%s trips' % (len(n), ' and hut' if any('hut' in t['trip'] for t in n) else '')) if n else ('Longest hike', '%.1f<small class="u"> mi</small>' % far['miles'], far['name'])])

# Overnight trips (Ben found the old version empty and slow to read): three photos beside the trail's profile, with every day labeled and a tent or hut at each night
NIGHTS = {'Chicago Basin': ['cb-alpine-sunset', 'cb-camp-2', 'cb-glacial-lake'],
    'Appleton Pass and Seven Lakes Basin': ['op-1246', 'op-1440', 'op-1494'],
    'Missouri Lakes': ['ml-emerald', 'ml-sunset-camp', 'ml-from-pass'],
    'Seven Lakes hut to hut': ['sl-alpenglow', 'sl-high-hut', 'sl-emerald'],
    'Willow Lakes': ['wl-first-lake', 'wl-spires', 'wl-cirque'],
    'Los Glaciares': ['lt-alpenglow', 'ldt-fitz-roy', 'pf-bridge']}
PH = {p['id']: p for p in json.loads(rd(ROOT, 'photos.json'))}
TENT = '<path d="M11 1.5 21 17H1z"/><path class="d" d="M11 8.5 14.6 17H7.4z"/>'; HUT = '<path d="M11 1.5 21.5 9H19v8H3V9H.5z"/><path class="d" d="M8.7 11h4.6v6H8.7z"/>'
def trips(v):
    if v == '2022': return ''
    if v == 'all':                                      # every trip there is, newest first (Ben)
        return '\n  <h2>Backpacking</h2>\n' + ''.join('  <h3 class="ny">%s</h3>\n  <div class="nights">%s</div>\n' % (y, ''.join(map(trip, L))) for y in YEARS for L in [sorted((t for t in D['overnight_trips'] if t['year'] == y), key=lambda t: t['start'], reverse=True)] if L)
    return '\n  <h2>Backpacking</h2>\n  <div class="nights">%s</div>\n' % ''.join(map(trip, sorted((t for t in D['overnight_trips'] if t['year'] == v), key=lambda t: t['start'])))
def trip(t):
    e = [f for x in t['days'] for f in x['elev']]; lo, hi, top = min(e), max(e), max(x['hi'] for x in t['days']); H_, at, svg, marks, peak = 156, 0, '', '', 0
    total = sum(x['miles'] for x in t['days']); dates = list(dict.fromkeys(x['date'] for x in t['days'])); hut = 'hut' in t['trip']
    assert len(dates) == int(t['nights']) + 1, t['trip']
    Y = lambda f: H_ - 2 - (f - lo) / (hi - lo) * 150
    for n, x in enumerate(t['days']):
        X = lambda j: (at + x['miles'] * j / (len(x['elev']) - 1)) / total * 1000
        pts = 'L'.join('%.1f %.1f' % (X(j), Y(f)) for j, f in enumerate(x['elev'])); k = dates.index(x['date'])
        svg += '<path class="fill%s" d="M%.1f %dL%sL%.1f %dZ"/><path d="M%s"/>' % (' alt' if k % 2 else '', X(0), H_, pts, X(len(x['elev']) - 1), H_, pts)
        if hi in x['elev']: peak = X(x['elev'].index(hi)) / 10
        at += x['miles']
        if n + 1 < len(t['days']) and t['days'][n + 1]['date'] != x['date']:
            marks += '<svg class="tent%s" style="left:%.1f%%;top:%.1fpx" viewBox="0 0 22 18" data-h="%s">%s</svg>' % (' in' if Y(x['elev'][-1]) < 30 else '', at / total * 100, 20 + Y(x['elev'][-1]) / H_ * 112, 'Night %d%s|%s|%s ft' % (k + 1, ', in a hut' if hut else '', nice(x['date']), fmt(x['elev'][-1])), HUT if hut else TENT)
    a, b = (dt.date.fromisoformat(d) for d in (dates[0], dates[-1]))
    when = '{0:%B} {0.day} to {1}'.format(a, b.day if a.month == b.month else '{0:%B} {0.day}'.format(b))
    days = ''
    for k, d in enumerate(dates):
        L = [x for x in t['days'] if x['date'] == d]
        days += '<div style="flex:%.2f 1 0"><b>Day %d</b>%.1f miles<br>%s ft up</div>' % (sum(x['miles'] for x in L), k + 1, sum(x['miles'] for x in L), fmt(sum(x['ft'] for x in L)))
    pics = ''.join('<a href="../../../%s/" style="flex:%.3f 1 0" data-h="%s"><img src="../../../images/trackers/nights/%s.webp" alt="%s" loading="lazy"></a>' % (
        PH[i]['collection'], 2 / 3 if PH[i]['size'] == 'tall' else 1.5, html.escape(PH[i]['title'] + '|' + PH[i]['date'][:-5]), i, html.escape(PH[i]['title'])) for i in NIGHTS.get(t['trip'], []) if t['year'] == '2026')
    prof = dict(lo=lo, tall=hi - lo, h=H_, miles=round(total, 2), days=['Day %d, ' % (dates.index(x['date']) + 1) + nice(x['date']) for x in t['days']])
    return ('<div class="trip%s"><h3>%s</h3><p>%s · %s · %.1f miles, %s ft climbed</p>%s<div class="pf"><div class="pw"><svg class="pl" viewBox="0 0 1000 %d" preserveAspectRatio="none" role="img" aria-label="Elevation, %s to %s feet" data-prof="%s">%s</svg>'
            '<span class="hp" style="left:%.1f%%">%s ft</span>%s</div><div class="dy">%s</div></div></div>') % (
        '' if pics else ' nop', html.escape(t['trip']), html.escape(t['where']), when, total, fmt(sum(x['ft'] for x in t['days'])), '<div class="pics">%s</div>' % pics if pics else '',
        H_, fmt(lo), fmt(hi), html.escape(dump(prof)), svg, min(93, max(7, peak)), fmt(top), marks, days)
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
    return barlist([(n, x['hi'], fmt(x['hi']), ['%s ft above sea level' % fmt(x['hi']), nice(x['date']) + ', ' + x['date'][:4], '%.1f miles, %s ft climbed' % (x['miles'], fmt(x['ft']))]) for n, x in best], ' wide') + '<p class="note">Feet above sea level. Each place counts once.</p>'
def longest(v):                                         # one row per day, so a day of a trip counts on its own
    best = sorted(inview(HIKED, v), key=lambda x: -x['miles'])[:10]
    return barlist([(x['name'], x['miles'], '%.1f' % x['miles'], [nice(x['date']) + ', ' + x['date'][:4], x['place'], '%.1f miles' % x['miles'] + (', %s ft climbed' % fmt(x['ft']) if x['ft'] else '')]) for x in best], ' wide') + '<p class="note">Miles in one day.</p>'
assert [x['name'] for x in HIKES if not x['elev']] == ['Chihuahua Lake']
desc = '%d hikes, %s feet climbed and %d nights backpacking in 2026, hike by hike.' % (len(HIKES), fmt(hft), nights)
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

<!--hours Hiking-->
{views(trips, 'section')}
<section class="two">
  <div><h2>Longest hikes</h2>
  {views(longest)}</div>
  <div><h2>Highest points</h2>
  {views(highs)}</div>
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
    return tot([daytot(L, v), ('Miles', fmt(m), (lambda k: 'Road, gravel and mountain' if 'gravel' in k else 'Road and mountain' if 'mountain' in k else 'All on roads')({x['kind'] for x in L})), ('Rides', len(L), spots(L)),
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

<!--hours Biking-->
<p class="note src">Rides come from Strava since June 2024, and mostly from an old Garmin and my Apple Watch before that, with no routes. E-bike rides aren’t counted.{CREDIT}Rides that start or end near home are cut short on the map.</p>'''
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
<div class="v" data-v="all" hidden><section><h2>Stadiums I went to most</h2>{often([stadium(x) for x in GM], 'stadium')}</section>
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
{''.join('<section class="book" id="%s"><img src="../../../%s" alt="Cover of %s" width="480" height="725"><div><p class="lab">%s</p><h2>%s</h2><p>%s</p>%s</div></section>' % (bookid(x), x['cover'], html.escape(x['title']), when(x['date']), html.escape(x['title']), html.escape(x['author']), stars(x['stars'])) for x in sorted(BOOKS, key=lambda x: x['date'], reverse=True))}
<p class="note src">Dates and ratings come from my Goodreads. Covers come from Google Books.</p>"""
wr(page('books', 'Books', 'book', desc, body), T, '2026/books/index.html')
print('books: %d' % len(BOOKS))

# ---------- Flights page ----------
import math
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
  <div data-v="2026"><a class="own">{hops_(F26)}</a>{fly('../../../', F26)}</div>
  {DH.replace('class="dh"', 'class="dh" data-not="2026" hidden')}
  <div data-not="2026" hidden><svg id="sky" viewBox="0 0 1080 500" role="img" aria-label="Map of every route I flew"><path class="land" d="{AIR['land']}"/>{arcs}<path id="now" pathLength="1"/>{hits}{dots}</svg></div>
  <div class="ax" data-not="2026" hidden><div class="tabs">{''.join('<button type="button" data-view="%s" aria-pressed="%s">%s</button>' % (v, 'true' if i == 0 else 'false', n) for i, (n, v) in enumerate(zooms))}</div></div>
  {slider('flight', len(FL)).replace('class="nav"', 'class="nav" data-not="2026" hidden')}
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
i = s.index('const SHOWS=') + 12; L, j = json.JSONDecoder().raw_decode(s, i); L += [x for x in json.loads(rd(HERE, 'concerts_after.json')) if x['d'] not in {y['d'] for y in L}]      # shows after publish.py's list ends
s = s[:i] + json.dumps(L, ensure_ascii=False, separators=(',', ':')) + s[j:]
use(*sorted(set(re.findall(r'"y": ?"(\d{4})"', s))))
s = re.sub(r'<header>(?:<h1>Concerts</h1>|<div class="top">.*?</div></div>)', lambda m: '<header>' + top('Concert log'), s, count=1)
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
    ['Indoor days', gym.length, 'Days with no outdoor climbing'], ['Indoor hours', Math.round(min / 60), Math.round(min / gym.length) + ' minutes a session']].map(function(h){
    return '<div class="hl"><div class="k">' + h[0] + '</div><div class="v">' + h[1] + '</div><div class="d">' + h[2] + '</div></div>'; }).join('');
  document.getElementById('tiles').innerHTML = '<div>I started logging pitches in 2025, so there are no grades or routes for this year.</div>';
}
""" + a + """  document.querySelector('.wrap').classList.toggle('nolog', !d.length);
  if (!d.length) { drawTopo(); renderDow(); renderGoal(); renderNoPitches(); renderStates(d); renderCalendar(d); return; }
""")
    wr(s, T, '2026/climbing/index.html')
# days of climbing, inside and out, first in the totals
s = rd(T, '2026/climbing/index.html'); s = s.replace("[['Days climbing', out", "[['Days', out")
if "['', 'Days'," not in s:
    a = "    ['', 'Pitches', d.length, days + ' days on rock'],"; assert s.count(a) == 1
    s = s.replace(a, "    ['', 'Days', o.length + g.length, o.length + ' outside, ' + g.length + ' inside'],\n" + a)
    a = "  const elcaps = (ft / 3000).toFixed(1);"; assert s.count(a) == 1
    s = s.replace(a, "  const w = daySets(), o = Object.keys(w.out), g = Object.keys(w.ind);\n" + a)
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
wr(c + '\n/* years without pitches (_tools/sports.py) */\n@media(min-width:900px){.headline:has(>:nth-child(5)){grid-template-columns:repeat(5,minmax(0,1fr))}.headline:has(>:nth-child(5)) .v{font-size:clamp(40px,4.8vw,60px)}}@media(max-width:899px){.headline>:first-child:nth-last-child(5){grid-column:1/-1}}.nolog #latest,.nolog .panel:has(canvas),.nolog .panel:has(#areas),.nolog .panel:has(#favs),.nolog #weeksPanel{display:none}.wk{display:grid;grid-template-columns:repeat(52,1fr);gap:2px;border-bottom:1px solid var(--s-line)}.wk span{display:flex;flex-direction:column-reverse;gap:1px}.wk b{display:block;height:8px}#weeks p{font-size:13px;color:var(--s-dim);margin-top:18px}.wk-mo{display:grid;grid-template-columns:repeat(12,1fr);margin-top:8px;font-size:11px;color:var(--s-faint)}.legend.wk-key i{width:9px;height:9px}.toggle{flex-wrap:wrap}\n', T, 'assets/climbing.css')

# ---------- What happened each day, for the calendars on the year page ----------
OTHERS = json.loads(rd(HERE, 'others.json'))            # minutes of everything without its own page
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
    'Boulder Reservoir and Independence Road': 'on Boulder Reservoir and Independence Road', 'Goat Trail to Sanitas Valley': 'on the Goat Trail to Sanitas Valley',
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
    if m: return 'on day %s %s the %s' % (m[2], 'of' if m[1].endswith('loop') else 'at', m[1])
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
late.update({d: round(q / 60) for d, q in json.loads(rd(HERE, 'climb_after.json'))})      # exact, where the hours above are rounded
for c in D['calendar']:
    d, w = c['date'], c['what'].split(' · ')
    if 'Climbing' in w and d not in out_: m = GYM.get(d) or late.get(d); tell(d, 'Climbing', 'Climbed indoors' + (' for ' + long_(m) if m else ''))
    for k, v in OTHERS.get(d, {}).items():
        tell(d, k, {'Other workout': 'Workout'}.get(k, k) + (', ' + long_(v) if v else ''))
    c['all'] = sports_(c)
    c['say'] = [t for k in w for t in said.get((d, k), [k])]
trip_ = {}
for a in D['away']: trip_.setdefault(a['region'], []).append(a)
for x in D['places']:
    a_ = sorted({y['date'] for L in (RAN, HIKED, RODE) for y in L if y['date'][:4] == '2026' and y['place'].endswith(x['region'])})
    x['say'] = ['%.0f%% of these days' % (100 * x['days'] / sum(y['days'] for y in D['places']))] if x['region'] == 'Colorado' else ['%s to %s' % (nice(a['start']), a['end'][8:].lstrip('0') if a['start'][:7] == a['end'][:7] else nice(a['end'])) for a in trip_.get(x['region'], [])] or [nice(d) for d in a_]
wr(head + '=' + json.dumps(D, ensure_ascii=True, separators=(',', ':')) + ';\n', HERE, 'activities.js')
ON = {'Climbing': {c['date'] for c in D['calendar'] if 'Climbing' in c['what'].split(' · ')}, **{k: {x['date'] for x in L} for k, L in (('Hiking', HIKED), ('Running', RAN), ('Skiing', SKIED), ('Biking', RODE), ('Lifting', LIFTED))}}      # days each sport's page can open
def days_(m):
    L = [x for x in m[2].split() if x[:10] in ON[m[1]]]; return ' data-days="%s"' % ' '.join(L) if L else ''
def filled(s):                                          # what I did each day, on the calendars
    by = {c['date']: c['say'] for c in D['calendar']}; no_ = {k: str(i) for i, (k, _) in enumerate(SPORTS)}
    lines = {c['date']: ''.join(no_.get(k, '6') for k in c['what'].split(' · ') for _ in said.get((c['date'], k), [k])) for c in D['calendar']}      # whose line each one is, for the menu a day opens
    return re.sub(r'data-w="(\d{4}-\d\d-\d\d)"( data-d="[^"]*") data-s="(\d*)"', lambda m: 'data-w="%s"%s data-s="%s"%s' % (html.escape('|'.join(by[m[1]])), m[2], m[3], ' data-g="%s" data-l="%s"' % (''.join(q if int(q) < 6 and m[1] in ON[SPORTS[int(q)][0]] else '-' for q in m[3]), lines[m[1]])), s)
for f in ('index.html', '2026/index.html'): wr(filled(rd(T, f)), T, f)
# ---------- Every graph says more when pointed at (Ben's general rule). hover.js shows it; this fills in what to say ----------
wr(rd(HERE, 'hover.js'), T, 'assets/hover.js'); wr(rd(HERE, 'go.js'), T, 'assets/go.js')
c = rd(T, 'assets/tracker.css').split('\n/* hover label')[0].split('\n/* map of places')[0].rstrip('\n')
wr(c + """
/* hover label (_tools/sports.py, _tools/hover.js) */
.hv{position:fixed;z-index:50;left:0;top:0;width:max-content;max-width:min(320px,calc(100vw - 16px));padding:9px 13px 10px;background:var(--s-text);color:var(--s-bg);font:400 13px/1.5 var(--font-body);text-align:left;pointer-events:none}.hv[hidden]{display:none}.hv span{display:block}.hv span:first-child{opacity:.65;font-size:12px}
.here{outline:2px solid var(--s-text);outline-offset:3px;position:relative;z-index:2}a.to,.cal i[data-g]{cursor:pointer}.pick{position:absolute;z-index:40;width:max-content;max-width:min(340px,calc(100vw - 16px));background:var(--s-text);color:var(--s-bg);font:400 14px/1.45 var(--font-body);padding:10px 0 8px}.pick p{margin:0;padding:0 16px 6px;font-size:12px;opacity:.65}
.pick a,.pick div{display:grid;grid-template-columns:11px 1fr;gap:11px;padding:8px 16px;color:inherit;text-decoration:none}.pick i{width:11px;height:11px;margin-top:5px}.pick b{display:block;font-weight:500}.pick span span{display:block;font-size:13px;opacity:.75}.pick a:hover,.pick a:focus-visible{background:var(--s-bg);color:var(--s-text);outline:0}.pick div{opacity:.6}.pick.peek{pointer-events:none}.picking .hv{display:none}.cal i.on,.cal i.on:hover{background:var(--c);outline:2px solid var(--s-text);outline-offset:1px;position:relative;z-index:2}
.hk a{color:inherit;text-decoration:none}.hk a:hover{text-decoration:underline}.hc svg path[data-s],.hc svg rect,.tks.up .tk,.gigs figure,.mu img{cursor:pointer}
""", T, 'assets/tracker.css')
H = lambda *L: ' data-h="%s"' % html.escape('|'.join(x for x in L if x))
def span(w, y=2026):                                    # the days of one of the year's 52 columns
    a = dt.date(y, 1, 1) + dt.timedelta(w * 7); return a, [a + dt.timedelta(i) for i in range((dt.date(y, 12, 31) - a).days + 1 if w == 51 else 7)]
def when_(a, b): return '{0:%B} {0.day} to {1}'.format(a, b.day if a.month == b.month else '{0:%B} {0.day}'.format(b))
def wk(m, y=2026, hrs=D['sport']):
    k, w = m[1], int(m[2]); go = days_((0, k, m[3])) if m[3] else ''; a, L = span(w, y); head = when_(a, L[-1])
    if k == 'Flights':
        f = [x for x in F26 if week(x['date']) == w]
        return H(head, *(['%s, %s miles' % (many(len(f), 'flight'), fmt(sum(x['miles'] for x in f)))] + ['{0:%a}: '.format(dt.date.fromisoformat(x['date'])) + '%s to %s' % (city(x['a']), city(x['b'])) for x in f] if f else ['No flights']))
    h = hrs[k]; i = L[0].timetuple().tm_yday - 1; t = h[min(i + len(L), len(h)) - 1] - (h[i - 1] if i else 0) if i < len(h) else 0
    say = ['{0:%a}: '.format(d) + x for d in L for x in said.get((str(d), k), [])]
    return H(head, *(['%.1f hours of %s' % (t, k.lower())] + say if say else ['No ' + k.lower()])) + go
SH = json.JSONDecoder().raw_decode(*(lambda s: (s, s.index('const SHOWS=') + 12))(rd(T, '2026/concerts/index.html')))[0]
VENUES = json.loads(rd(HERE, 'venues.json'))              # a little drawing of each concert venue in its own color: p is pale, l lit up, q a shaded line, k a light line, s a line, w water
def pic(v): return '<svg class="ven" style="--v:%s" viewBox="0 0 80 60" role="img" aria-label="%s" data-h="%s">%s</svg>' % (VENUES[v]['color'], html.escape(v), html.escape(v), VENUES[v]['art']) if v in VENUES else ''
VEN_CSS = '.gigs figure{display:flex;flex-direction:column}.gigs>div{display:flex;flex-direction:column}.gigs.lots>div,.gigs.lots>div>div{display:contents}.gigs>div>div{flex:1}.gigs figcaption{flex:1;display:flex;flex-direction:column;align-items:flex-start}.list time{grid-row:1/span 2}.list li{grid-template-rows:auto 1fr}.gigs figcaption .ven{flex:none;align-self:flex-start;height:auto;aspect-ratio:4/3;max-width:60px;margin-top:auto;padding-top:3px;box-sizing:content-box}@media(max-width:1180px){.gigs>div,.gigs>div>div{display:contents}}.ven{display:block;width:100%;max-width:72px;height:auto;margin-top:9px;overflow:visible}.ven{color:var(--v)}.ven path,.ven circle{fill:currentColor;stroke:currentColor;stroke-width:1.6;stroke-linejoin:round;stroke-linecap:round}.ven .p{opacity:.32}.ven .l{fill:#fff4dc;stroke:#fff4dc;stroke-width:.6}.ven .q{fill:none;stroke:#1a1a1a;stroke-opacity:.38;stroke-width:1.8}.ven .k{fill:none;stroke:#fff4dc;stroke-width:1.8}.ven .s{fill:none;stroke-width:2.2}.ven .w{fill:none;stroke:#3f9fd6;stroke-width:2.2}.ven .w2{fill:#eda91f;stroke:#eda91f;stroke-width:.8}.ven .w3{fill:#f0691f;stroke:#f0691f;stroke-width:1}.ven .b{fill:#eda91f;stroke:#eda91f}.ven .b2{fill:none;stroke:#eda91f;stroke-width:2.4}.ven text{font-family:var(--font-body);font-weight:700;fill:currentColor;text-anchor:middle}.ven .t,.ven .t text{fill:#fff4dc}\n'
STAR = '--gold:#e2a21b;--star:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27%3E%3Cpath d=%27M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5L7 14.3l-5.3-5 7.2-.9z%27 fill=%27%23f0b429%27 stroke=%27%231a1a1a%27 stroke-width=%271.6%27 stroke-linejoin=%27round%27/%3E%3C/svg%3E")'      # a gold star on Ben's favorites (his ask)
STAR_CSS = ':root{%s}.fv{position:relative}.fv::after{content:"";position:absolute;top:5px;right:5px;width:22px;height:22px;background:var(--star) center/contain no-repeat}.slits i{position:relative}.slits i[data-r="★★★★★"]::after{content:"";position:absolute;top:6px;left:50%%;width:16px;height:16px;margin-left:-8px;z-index:2;background:var(--star) center/contain no-repeat}.slits i.on[data-r]::after{left:auto;right:8px;top:8px;width:26px;height:26px}.list h3 .star{display:inline-block;width:.82em;height:.82em;margin-left:.36em;vertical-align:-.06em;background:var(--star) center/contain no-repeat}.dot.fav{border-radius:0;box-shadow:none;background:var(--star) center/contain no-repeat;transform:scale(1.35)}\n' % STAR
css_ = lambda *k: '\n'.join(l for l in YEAR_CSS.splitlines() if l.startswith(k) or (l.startswith('@media') and any(q + '{' in l or q + ' ' in l for q in k)))      # the year page's rules for a graph its own page has too
OWN_CSS = '\n/* the same graph as on the year page */\n' + ''.join(re.findall(r'\.sub (?:\.ax|svg)[^{}]*\{[^}]*\}', YEAR_CSS)) + '.own{display:block;color:inherit;text-decoration:none}.sub.own .ax{display:block;margin-top:0}.sub.own svg{height:110px}.sub.own .ax b:nth-of-type(2){top:55px}.sub.own .ax b:nth-of-type(3){top:110px}' + '\n'
wr(rd(HERE, 'log.css') + STAR_CSS + OWN_CSS + css_('.hop', '.fly', '.ff'), T, 'assets/log.css')
for f_ in ('year.css', 'concerts.css'): wr(rd(T, 'assets/' + f_).split('/* venues */')[0] + '/* venues */\n' + VEN_CSS + STAR_CSS, T, 'assets/' + f_)
slug_ = lambda a: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', a.lower()).encode('ascii', 'ignore').decode()).strip('-') + '.webp'
assert not [a for a in {x['act'] for x in SH} if not os.path.exists(os.path.join(ROOT, 'images/trackers/artists', slug_(a))) and not os.path.exists(os.path.join(T, '2026/music/artists', slug_(a)))], 'an act has no photo'
c_ = rd(HERE, 'concerts.js').replace('/*VENUES*/', dump({v: pic(v) for v in VENUES})).replace('/*PHOTOS*/', dump({a: ('../music/artists/' if os.path.exists(os.path.join(T, '2026/music/artists', slug_(a))) else '../../../images/trackers/artists/') + slug_(a) for a in sorted({x['act'] for x in SH})})); assert 'aria-label' in c_; wr(c_, T, 'assets/concerts.js')
assert not {x['venue'] for x in SH} - set(VENUES), 'a venue has no drawing'
# Concerts: every show as a small card, the artist's photo, the venue's drawing (Ben: he wants the artists there, and one long row per night dragged on)
LIST_CSS = '''
.tl .dot,.legend .dot{background:var(--pin3);cursor:pointer}.tl .dot.fest,.legend .dot.fest{background:var(--pin1)}.tl .dot.fav,.legend .dot.fav{background:var(--star) center/contain no-repeat}.legend .dot{cursor:default}
.now{border-top:0;padding-top:0;margin-top:clamp(40px,5vw,64px)}.now+section{margin-top:clamp(40px,5vw,64px)}
.list,.list.long{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px 32px}.list li,.list li:first-child{display:grid;grid-template-columns:72px minmax(0,1fr) 44px;grid-template-rows:none;gap:0 14px;padding:0;border:0;align-items:center;scroll-margin:120px}
.list .ph{display:block;width:72px;height:72px;background:var(--s-soft)}.list .ph img{display:block;width:100%;height:100%;object-fit:cover}.list .ph.fv::after{width:18px;height:18px;top:3px;right:3px}
.list h3{font-size:21px;line-height:1.12;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}.list li p{margin-top:3px;font-size:13px;line-height:1.35;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}.list li .ven{margin:0;max-width:44px}
.list .yh,.list .yh:first-child{display:block;grid-column:1/-1;font:300 24px/1.2 var(--font-display);margin-top:18px;font-variant-numeric:lining-nums}.list .yh:first-child{margin-top:0}
'''
def gig(x, up):                                         # one show: the artist's photo, name and day
    f = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', x['act'].lower()).encode('ascii', 'ignore').decode()).strip('-') + '.webp'
    src = '%strackers/2026/music/artists/' % up if os.path.exists(os.path.join(T, '2026/music/artists', f)) else '%simages/trackers/artists/' % up
    assert os.path.exists(os.path.join(ROOT, src[len(up):], f)), 'no photo of ' + x['act']
    d = dt.date.fromisoformat(x['d'])
    return '<figure data-go="n%d"%s%s><img src="%s%s" alt="" loading="lazy"><figcaption><b>%s</b>%s%s</figcaption></figure>' % (
        x['n'], H(x['act'], nice(x['d']), '%s, %s' % (x['venue'], x['state']), 'With ' + ', '.join(x['op'][:5]) + (' and %d more' % (len(x['op']) - 5) if len(x['op']) > 5 else '') if x['op'] else '', 'Festival day' if x['fest'] else '', 'A favorite' if x['fav'] else ''), ' class="fv"' if x['fav'] else '', src, f, html.escape(x['act']), '{0:%b} {0.day}'.format(d), pic(x['venue']))
def gigs(up, y='2026'):                                           # 2026's shows in order, grouped by month (Ben: dots on a timeline looked silly with so few)
    by = {}
    for x in SH:
        if x['y'] == y: by.setdefault(x['d'][5:7], []).append(x)
    return '<div class="gigs%s">%s</div>' % (' lots' if sum(map(len, by.values())) > 18 else '', ''.join('<div style="flex:%d %d %dpx"><h4>%s</h4><div>%s</div></div>' % (len(L), len(L), 3 * len(L) - 3, MON[int(m) - 1][:3], ''.join(gig(x, up) for x in L)) for m, L in sorted(by.items())))
MON = 'January February March April May June July August September October November December'.split()
for f, up in (('index.html', '../'), ('2026/index.html', '../../')):
    s = re.sub(r' data-k="(\w+) (\d+)"(?: data-days="([^"]*)")?', wk, rd(T, f))
    s, n = re.subn(r'(<a class="row" href="[^"]*concerts/"><header>.*?</header>).*?</a>', lambda m: m[1] + gigs(up) + '</a>', s, flags=re.S); assert n == 1
    s, n = re.subn(r', (?:\w+ with the full five stars|\d+ of them 5 out of 5)(?=<)', ', %d of them 5 out of 5' % sum(x['r'] == 5 for x in json.loads(rd(HERE, 'movies_2026.json')) + json.loads(rd(HERE, 'movies_after.json'))), s); assert n == 1
    L = [x for x in SH if x['y'] == '2026']; s, n = re.subn(r'(concerts/"><header><h3>Concerts</h3><p>)[^<]*', lambda m: m[1] + '%d shows, %d of them favorites' % (len(L), sum(x['fav'] for x in L)), s); assert n == 1
    L = [x for x in GAMES if x['date'][:4] == '2026'][::-1]
    s, n = re.subn(r'(<a class="row" href="([^"]*)flights/">)', lambda m: '<a class="row" href="%sgames/"><header><h3>Games</h3><p>%d games in %d stadiums</p></header><div class="tks up">%s</div></a>\n' % (m[2], len(L), len({x['venue'] for x in L}), ''.join(map(ticket, L))) + m[1], s, flags=re.S); assert n == 1
    s = re.sub(r'(id="content">Entertainment</h2>\n)<div class="mo".*?</div>\n', r'\1', s, flags=re.S)      # no row lines up with the months any more
    s = re.sub(r'<div class="mo in".*?</div>', '', s, flags=re.S)
    wr(s, T, f)
# each sport's hours by week, on its own page too (Ben: what's on the main page should be on the page about it). Lifting's own graph already is that
for k in ('Skiing', 'Running', 'Hiking', 'Biking', 'Climbing'):
    f = '2026/%s/index.html' % k.lower(); s = rd(T, f); g = '<a class="sub own">%s</a>' % re.sub(r' data-k="(\w+) (\d+)"(?: data-days="([^"]*)")?', wk, AXES[k])
    if k == 'Climbing':
        i = re.search(r'INDOOR *= *', s).end(); in_, j = json.JSONDecoder().raw_decode(s, i); in_.update({d: round(m) for d, m in late.items() if d in ON[k] and d not in out_ and d not in in_}); s = s[:i] + json.dumps(in_, separators=(',', ':')) + s[j:]      # gym days after Apple Health's export ends, from the Activities data
        s = re.sub(r'  <!--hours-->.*?<!--/hours-->\n', '', s, flags=re.S); a = '  <section class="panel" id="weeksPanel">'; assert s.count(a) == 1
        s = s.replace(a, '  <!--hours--><section class="panel" id="hoursPanel"><div class="sec-head"><h2>Hours each week</h2><span class="sec-sub">Inside and out</span></div>%s</section><!--/hours-->\n' % g + a)
        s = re.sub(r'<script src="[^"]*climbing\.js[^"]*"></script>\n', '', s).replace('</body>', '<script src="../../../trackers/assets/climbing.js"></script>\n</body>')
    else:
        a = '<!--hours %s-->' % k; assert s.count(a) == 1; s = s.replace(a, '<section class="v" data-v="2026"><h2>Hours each week</h2>%s</section>' % g)
    wr(s, T, f)
wr(rd(HERE, 'climbing.js'), T, 'assets/climbing.js'); wr(rd(T, 'assets/climbing.css').split('\n/* the same graph')[0].rstrip('\n') + OWN_CSS, T, 'assets/climbing.css')
# concerts: the row of photos from the year page, on top
s = rd(T, '2026/concerts/index.html'); s = re.sub(r'<section class="now".*?</section>\n', '', s, flags=re.S); a = '<section><h2>Night by night</h2>'; assert s.count(a) == 1
wr(s.replace(a, '<section class="now" data-v="2026" aria-label="Every show of 2026"><a class="own">%s</a></section>\n' % gigs('../../../') + a), T, '2026/concerts/index.html')
wr(rd(T, 'assets/concerts.css').split('\n/* the same graph')[0].rstrip('\n') + OWN_CSS + css_('.gigs') + '\n' + VEN_CSS + LIST_CSS, T, 'assets/concerts.css')
# skiing: each day of a season
iso = lambda t: str(dt.date(int(t[-4:]), MON.index(t.split()[0]) + 1, int(t.split()[1][:-1])))
s = rd(T, '2026/skiing/index.html'); wr(re.sub(r' title="(\w+ \d+, \d{4})"', lambda m: H(m[1], *said.get((iso(m[1]), 'Skiing'), [])), s), T, '2026/skiing/index.html')
# music
s = re.sub(r'<rect class="hit"[^>]*/>', '', rd(T, '2026/music/index.html'))
s = re.sub(r'<figure(?: data-h="[^"]*")?>(<img src="artists/[^>]*><figcaption><b>)(.*?)</b><span>([\d,]+ plays)</span><em>(.*?)</em>', lambda m: '<figure data-h="%s|%s in 2026|Most played: %s">%s%s</b><span>%s</span><em>%s</em>' % (
    m[2], m[3], m[4].replace('"', '&quot;'), m[1], m[2], m[3], m[4]), s)
def plays(m):
    name, svg, top = html.unescape(m[2]), m[3], int(re.search(r'<span(?: data-top="|>)([\d,]+)(?:"| the week)', m[4])[1].replace(',', ''))      # the biggest week, which the bars are drawn to
    out, sum_ = '', 0
    for x, h in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="[\d.]+" height="([\d.]+)"', svg):
        a = dt.date(2026, 1, 1) + dt.timedelta(round(float(x) - .8)); b = min(a + dt.timedelta(6), dt.date(2026, 12, 31))
        sum_ += round(float(h) / 40 * top)
        out += '<rect class="hit" x="%.1f" y="0" width="7" height="40" fill="none" pointer-events="all"%s/>' % (float(x) - .8, H(name, when_(a, b), many(round(float(h) / 40 * top), 'play')))
    wall = re.search(r'<figure data-h="%s\|([\d,]+) plays' % re.escape(m[2]), s); assert not wall or int(wall[1].replace(',', '')) == sum_, (name, sum_)
    return m[1] + svg.replace('</svg>', out + '</svg>') + re.sub(r'<span[^>]*>[^<]*</span></div>$', '<span data-top="%d">%s plays</span></div>' % (top, fmt(sum_)), m[4])      # the year's total (Ben), not the biggest week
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
/* the first two sections, small enough to see at once (Ben) */
main{padding-top:clamp(40px,4.5vw,60px)}.lede{max-width:none;margin-top:18px}#y2026>section:first-child,#years>section:first-child{margin-top:32px;padding-top:24px}
.wall{grid-template-columns:repeat(7,minmax(0,1fr));gap:22px 16px;margin-top:20px;align-items:stretch}
.wall figure:nth-child(n){grid-column:auto;display:flex;flex-direction:column}.wall figure:nth-child(1){grid-area:1/1/3/3}
.wall figure:nth-child(n) img,.wall .nopic{aspect-ratio:1}.wall figure:nth-child(1) img,.wall figure:nth-child(1) .nopic{flex:1 1 0;min-height:0;aspect-ratio:auto}
.wall figcaption{padding-top:8px}.wall b{font-size:18px;margin-bottom:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.wall figure:nth-child(1) b{font-size:26px}
.wall figcaption span,.wall figcaption em,.al figcaption span{font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.al{grid-template-columns:repeat(8,minmax(0,1fr));gap:20px 14px;margin-top:20px}.al figcaption{padding-top:8px}.al b{font-size:16px;margin-bottom:2px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
@media(max-width:1000px){.al{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:760px){.wall{grid-template-columns:repeat(4,minmax(0,1fr));gap:16px 10px}.wall figure:nth-child(1){grid-area:1/1/3/3}.wall b{font-size:15px}.wall figure:nth-child(1) b{font-size:22px}.wall figcaption span,.wall figcaption em,.al figcaption span{font-size:11px}.wall figure:nth-child(n+2) em{display:none}.al{gap:16px 10px}.al b{font-size:14px}}
'''
# music: the years before 2026, and All (_tools/music.js draws them from the totals music_data.py made)
MY = json.loads(rd(HERE, 'music_years.json')); art_ = lambda k: os.path.exists(os.path.join(T, '2026/music/artists', k + '.webp'))
used = {k: 1 for y in MY.values() for k in [x[1] for x in y['top'] + y['over']] + [x[2] for x in y['songs']] + [x[1] for x in (y['new'] or [0, []])[1]]}
NOPIC = {'red-september-sun', 'scars-on-45'}      # no photo that is surely theirs; a grey square instead
has_ = {k: 1 if art_(k) else 2 for k in used if art_(k) or os.path.exists(os.path.join(ROOT, 'images/trackers/artists', k + '.webp'))}; assert not set(used) - set(has_) - NOPIC, ('no photo', set(used) - set(has_) - NOPIC)
saw = {}
for x in SH: k = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', x['act'].lower().replace(' (dj set)', '')).encode('ascii', 'ignore').decode()).strip('-'); saw.setdefault(k, []).append(x['d'])
if 'id="y2026"' not in s:
    s = s.replace('<h1>Music</h1>', (use(*range(2015, 2027)), top('Music log'))[1], 1).replace('<p class="lede">', '<p class="lede" id="lede">', 1)
    i = s.index('<section>'); j = s.index('<section><h2>Eleven years of it</h2>'); k = s.index('<footer>')
    s = s[:i] + '<div id="allyears" hidden>\n' + s[j:k].rstrip() + '\n</div>\n<div id="years"></div>\n<div id="y2026">\n' + s[i:j].rstrip() + '\n</div>\n' + s[k:]
    s = re.sub(r'<p class="sub">256,\d+ plays since December 2015, with', '<p class="sub">Plays each year, with', s)
s = re.sub(r'<script>const YEARS=.*?</script>\n<script[^>]*></script>\n', '', s, flags=re.S)
AL = json.loads(rd(HERE, 'music_albums.json')); gone = [k for k in AL['names'] if not os.path.exists(os.path.join(ROOT, 'images/trackers/albums', k + '.webp'))]; assert set(gone) <= NOCOVER, ('no cover', gone)      # those aren't on Spotify: a grey square
AL['none'] = gone; s = s.replace('Artist photos from Spotify.', 'Artist photos and album covers from Spotify.')
s = s.replace('</body>', '<script>const YEARS=%s,SAW=%s,HAVE=%s,ALBUMS=%s;</script>\n<script src="../../../trackers/assets/music.js"></script>\n</body>' % tuple(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in (MY, {k: v for k, v in saw.items() if k in used}, has_, AL)))
for x in json.loads(rd(HERE, 'concerts_after.json')):      # its blue dot under When each one took over, if the artist is there
    at = '<i style="left:%.2f%%" title="Seen live, %s"></i>' % ((dt.date.fromisoformat(x['d']).timetuple().tm_yday - .5) / 365 * 100, nice(x['d']))
    s = re.sub(r'(<b>%s</b><div class="g"><svg.*?</svg>)((?:<i[^>]*></i>)*)' % re.escape(html.escape(x['act'].replace(' (DJ set)', ''))), lambda m: m[1] + (m[2] if at[:18] in m[2] else m[2] + at), s, count=1, flags=re.S)
s = re.sub(r'<section id="covers">.*?</section>\n', '', s, flags=re.S); i = s.index('</section>', s.index('<div id="y2026">')) + 10      # in place of Album of the month (Ben); music.js puts the year's top albums above it
s = s[:i] + '\n<section id="covers"><h2>Albums each month</h2><p class="sub">Ten most played. Bigger cover, more plays.</p>%s</section>\n' % month_covers('../../../') + s[i:].lstrip('\n')
s = re.sub(r'<section class="cov".*?</section>\n', '', s, flags=re.S); s = s.replace('<div id="years"></div>\n', '<div id="years"></div>\n' + ''.join('<section class="cov" data-v="%d" hidden><h2>Albums each month</h2><p class="sub">Ten most played. Bigger cover, more plays.</p>%s</section>\n' % (y, month_covers('../../../', y)) for y in (2023, 2024, 2025)), 1)      # music.js puts each in its year
wr(rd(HERE, 'music.js'), T, 'assets/music.js')
c = rd(T, 'assets/music.css').split('\n/* switch */')[0].rstrip('\n'); wr(c + '\n/* switch */\n' + SWITCH_CSS + ':root{--live:#1f6fd6}:root[data-theme="dark"]{--live:#5aa2ff}.key .k2,.g i{background:var(--live)}.g i{width:11px;height:11px;margin-left:-5.5px;top:-1px}[hidden]{display:none!important}.nopic{display:block;background:var(--s-line)}.wk .nopic{width:44px;height:44px}@media(min-width:761px){.wk{grid-template-columns:44px 170px 1fr}.ax{margin-right:0}.wk{row-gap:2px}.wk>:first-child,.wk>.g{grid-row:1/3}.wk>b{align-self:end}.wk>span:last-child{grid-column:2;grid-row:2;align-self:start;text-align:left}}.sg .nopic{width:48px;height:48px}.wall .nopic,.new .nopic{aspect-ratio:1}@media(max-width:760px){.ax span{min-width:0;letter-spacing:.04em}.ax span:nth-child(even){overflow:hidden}}\n' + ALBUM_CSS + css_('.mu') + '\n.mu{margin-top:26px}', T, 'assets/music.css')
s = re.sub(r'<section><h2>(?:What a concert does|New to me)</h2>.*?</section>\n?', '', s, flags=re.S).replace(', and what a concert does.', '.')      # Ben had these taken out
s = s.replace('<h1>Music</h1>', '<h1>Music log</h1>').replace('<h2>Who I played most</h2>', '<h2>Most played artists</h2>').replace('Saw them live', 'Seen live')      # not in first person (Ben)
assert 'What a concert does' not in s and 'New to me' not in s
wr(s, T, '2026/music/index.html')
# ---------- Movies page ----------
# Built like the other pages (Ben: the dashboard version was too wordy and too big; it is in git before Dec 26 2026). movies_2026.json is what publish.py's page held, movies_after.json what came later.
# w is where: t theater, i IMAX, x 70mm IMAX, p plane, h home, o and s elsewhere; empty when Ben hasn't said
s = rd(T, '2026/movies/index.html'); AFTER = json.loads(rd(HERE, 'movies_after.json')); PLACE = {'Cruise': 'Cruise ship', 'Banff AirBNB': 'Airbnb in Banff', 'Moab Tent': 'Tent in Moab', None: 'Someone else’s home'}
if 'const F=' in s:
    got_ = json.JSONDecoder().raw_decode(s, s.index('const F=') + 8)[0]
    kept = {f['s']: f['r'] for f in json.loads(rd(HERE, 'movies_2026.json'))} if os.path.exists(os.path.join(HERE, 'movies_2026.json')) else {}      # stars Ben changed since, like Dune: Part Three
    for f in got_: f['r'] = kept.get(f['s'], f['r'])
    wr('[\n' + ',\n'.join(json.dumps({k: f[k] for k in ('s', 't', 'y', 'd', 'r', 'a', 'm', 'dir', 'w', 'o') if k in f}, ensure_ascii=False, separators=(',', ':')) for f in got_ if f['s'] not in {x['s'] for x in AFTER}) + '\n]\n', HERE, 'movies_2026.json')
F_ = json.loads(rd(HERE, 'movies_2026.json')) + AFTER
FILMS = [dict(f, date=f['d']) for f in json.loads(rd(HERE, 'movies_past.json')) + F_]; FILMS = dated(FILMS); use(2022, 2023, 2024, 2025, 2026)
for f in FILMS:                                         # publish.py rewrites trackers/, so posters it doesn't make live in images/
    here_ = os.path.exists(os.path.join(T, '2026/movies/posters', f['s'] + '.webp')) and f['s'] not in {x['s'] for x in AFTER}
    f['src'] = ('posters/' if here_ else '../../../images/trackers/posters/') + f['s'] + '.webp'
    assert here_ or os.path.exists(os.path.join(ROOT, 'images/trackers/posters', f['s'] + '.webp')), f['s']
for f in AFTER: shutil.copy(os.path.join(ROOT, 'images/trackers/posters', f['s'] + '.webp'), os.path.join(T, '2026/movies/posters'))      # for the year page's strip
def st_(r): return '★' * int(r) + '½' * (r % 1 > 0)
def runs(m): return '%d h %d min' % divmod(m, 60) if m >= 60 else '%d min' % m
once = lambda L: list({f['s']: f for f in L}.values())  # a film seen twice counts once
def saw(f):                                             # where he watched it, 2026 only (Ben asked; who with stays out)
    if not f.get('w'): return ''
    return {'h': 'at home', 't': 'in a theater', 'p': 'on a plane', 'x': 'in 70mm IMAX', 'i': 'in IMAX'}.get(f['w']) or {'Cruise': 'on a cruise ship', 'Banff AirBNB': 'at an Airbnb in Banff', 'Moab Tent': 'in a tent in Moab', None: 'at someone else’s home'}[f.get('o')]
def film(f): return H('%s (%d)' % (f['t'], f['y']), 'Watched ' + nice(f['d']) + ', ' + f['d'][:4] + (', ' + saw(f) if saw(f) else ''), st_(f['r']) + (', Letterboxd says %.1f' % f['a'] if f.get('a') else ''), runs(f['m']) + (', directed by ' + ' and '.join(f['dir']) if f.get('dir') else ''))
def poster(f, cls=''): return '<span data-go="' + f['s'] + '" class="po%s%s"%s><img src="%s" alt="%s" loading="lazy" width="300" height="450"></span>' % (cls, ' fv' if f['r'] == 5 else '', film(f), f['src'], html.escape(f['t']))
def filmtot(v):
    L = inview(FILMS, v); n = len(once(L)); R = [f for f in L if f.get('a')]; big = max(L, key=lambda f: f['m']); h = sum(f['m'] for f in L) / 60; before = str(int(v) - 1) if v != 'all' else ''
    more = 'Since May 2022' if v in ('all', '2022') else '%d in %s' % (len(once(inview(FILMS, before))), before)
    return tot([('Films', n, more), ('Hours', fmt(h), '%.1f full days' % (h / 24)), ('Average rating', '%.1f' % (sum(f['r'] for f in L) / len(L)), 'Letterboxd says %.1f' % (sum(f['a'] for f in R) / len(R))),
                ('Longest', '%d<small class="u"> h </small>%d<small class="u"> min</small>' % divmod(big['m'], 60), html.escape(big['t']))])
def strip_(L):
    on = next((f for f in L if f['s'] == 'the-odyssey-2026'), None) if L[0]['d'][:4] == '2026' else None; on = on or max(L, key=lambda f: f['r'])
    return '<div class="slits">%s</div><p class="cap" aria-hidden="true"></p>' % ''.join('<i%s data-go="%s" data-x="%s" data-t="%s" data-d="%s" data-r="%s" style="background-image:url(%s)"></i>' % (' class="on"' if f is on else '', f['s'], html.escape('  ·  '.join([runs(f['m'])] + ([' and '.join(f['dir'])] if f.get('dir') else []) + (['Letterboxd says %.1f' % f['a']] if f.get('a') else []))), html.escape(f['t']), nice(f['d']) + (', ' + saw(f) if saw(f) else ''), st_(f['r']), f['src']) for f in L)
def every(v):
    if v == 'all': return '<h2>Every film</h2><div class="fy">%s</div>' % ''.join('<div><h3>%s <small>%d films</small></h3>%s</div>' % (y, len(once(inview(FILMS, y))), strip_(inview(FILMS, y))) for y in VIEWS[:0:-1])
    return strip_(inview(FILMS, v))
def bymonth(v):
    if v == 'all': return ''
    L = inview(FILMS, v); by = [[f for f in L if int(f['d'][5:7]) == m] for m in range(1, 13)]
    return '<section><h2>By month</h2><div class="mos">%s</div></section>' % ''.join('<div><b>%s</b><div>%s</div><em>%s</em></div>' % (len(l) or '', ''.join(map(poster, l)), MO[m]) for m, l in enumerate(by))
def rated(v):
    L = inview(FILMS, v); steps = [x / 2 for x in range(1, 11)]; c = {r: [f for f in L if f['r'] == r] for r in steps}; mx = max(map(len, c.values())); assert sum(map(len, c.values())) == len(L)
    some = lambda l: ', '.join(f['t'] for f in l[:6]) + (' and %d more' % (len(l) - 6) if len(l) > 6 else '')
    bars = ''.join('<div%s%s><b>%s</b><i style="height:%.1fpx"></i><em>%s</em></div>' % (' class="five"' if r == 5 else '', H('%s, %d film%s' % (st_(r), len(c[r]), 's' * (len(c[r]) != 1)), some(c[r])) if c[r] else '', len(c[r]) or '', 140 * len(c[r]) / mx, ('%g' % r)) for r in steps)
    best = max(f['r'] for f in L); B = once([f for f in L if f['r'] == best])
    return '<section class="two"><div><h2>My ratings</h2><div class="hist">%s</div></div><div><h2>%s</h2><div class="bests" style="--n:%d">%s</div></div></section>' % (bars, 'Five stars' if best == 5 else 'My highest, ' + st_(best), max(4, min(6, len(B))), ''.join(map(poster, B)))
def versus(v):
    L = sorted((f for f in once(inview(FILMS, v)) if f.get('a')), key=lambda f: f['a'] - f['r'])
    def row(f):
        a, b = sorted((f['r'], f['a'])); return '<div class="vs"%s><img src="%s" alt="" loading="lazy" width="300" height="450"><span>%s</span><div><u style="left:%.1f%%;width:%.1f%%"></u><i style="left:%.1f%%"></i><i class="me" style="left:%.1f%%"></i></div><b>%s%.1f</b></div>' % (
            film(f), f['src'], html.escape(f['t']), a * 20, (b - a) * 20, f['a'] * 20, f['r'] * 20, '+' if f['r'] > f['a'] else '−', b - a)
    up, dn = [f for f in L if f['r'] > f['a']][:5], [f for f in L[::-1] if f['r'] < f['a']][:5]
    return '<section class="two"><div><h2>Liked more than most</h2>%s</div><div><h2>Liked less than most</h2>%s</div><p class="note vk"><i class="me"></i>Me<i></i>Letterboxd’s average, both out of 5</p></section>' % (''.join(map(row, up)), ''.join(map(row, dn)))
CAST = {'Zendaya': ['the-drama', 'the-odyssey-2026', 'dune-2021', 'spider-man-brand-new-day', 'dune-part-two', 'dune-part-three'], 'Ryan Gosling': ['project-hail-mary', 'crazy-stupid-love', 'half-nelson', 'the-notebook'],
        'Steve Buscemi': ['fargo', 'the-only-living-pickpocket-in-new-york', 'wild-horse-nine', 'the-death-of-stalin']}      # 2026's actors with four or more
def more_(v):
    L = inview(FILMS, v); out = []; say = lambda l: [('%d films' % len(l) if len(l) > 1 else '1 film'), ', '.join(f['t'] for f in l[:7]) + (' and %d more' % (len(l) - 7) if len(l) > 7 else '')]
    bars = lambda G: barlist([(k, len(l), str(len(l)), say(l)) for k, l in G])
    if v == '2026':
        W = {}
        for f in L:
            if f['w']: W.setdefault({'h': 'Home', 't': 'Theater', 'p': 'Plane', 'x': 'IMAX', 'i': 'IMAX'}.get(f['w'], 'Elsewhere'), []).append(f)
        rows = sorted(W.items(), key=lambda p: (p[0] == 'Elsewhere', -len(p[1])))
        out.append(('Where', barlist([(k, len(l), str(len(l)), [say(l)[0], ', '.join('%s (%s)' % (f['t'], PLACE[f.get('o')]) for f in l)] if k == 'Elsewhere' else say(l)) for k, l in rows])))
    who = {}
    for f in once(L):
        for d in f.get('dir') or []: who.setdefault(d, []).append(f)
    if v == '2026':
        for k, l in CAST.items(): who[k] = [next(f for f in L if f['s'] == x) for x in l]
    top_ = sorted(((k, l) for k, l in who.items() if len(l) > 1), key=lambda p: -len(p[1]))[:7]
    if v == '2026': top_ = [p for p in top_ if len(p[1]) > 2]
    if top_: out.append(('Who I saw most' if v == '2026' else 'Directors', bars(top_)))
    dec = {}
    for f in sorted(once(L), key=lambda f: -f['y']): dec.setdefault('%ds' % (f['y'] // 10 * 10) if f['y'] >= 1970 else 'Before 1970', []).append(f)
    mx = max(map(len, dec.values()))
    out.append(('When they came out', ''.join('<div class="mt one"%s><span>%s</span><div><i style="width:%.1f%%"></i></div><b>%d</b></div>' % (H(k, *say(l)), k, 100 * len(l) / mx, len(l)) for k, l in dec.items())))
    return '<section class="tri">%s</section>' % ''.join('<div><h2>%s</h2>%s</div>' % x for x in out)
M26 = inview(FILMS, '2026'); desc = '%d films I watched in 2026, with my rating for each, and every one since 2022.' % len(once(M26))
body = f"""{top('Movie log')}
{views(filmtot, cls=' tot')}
<section class="films" aria-label="Every film">
{views(every)}</section>
{views(bymonth)}{views(rated)}{views(versus)}{views(more_)}
<p class="note src">Dates and ratings come from my Letterboxd. A star marks the films I gave five.</p>"""
wr(page('movies', 'Movies', 'movie', desc, body, '0', 'movies'), T, '2026/movies/index.html'); wr(SWITCH_JS + rd(HERE, 'movies.js'), T, 'assets/movies.js')
if os.path.exists(os.path.join(T, 'assets/movies.css')): os.remove(os.path.join(T, 'assets/movies.css'))
print('movies: %d in 2026, %d in all' % (len(once(M26)), len(once(FILMS))))
for f in ('index.html', '2026/index.html'):
    s = rd(T, f); d_ = '2026/movies/posters/' if f == 'index.html' else 'movies/posters/'
    for x in [x for x in AFTER if 'data-t="%s"' % html.escape(x['t']) not in s]: s = s.replace('</div><div class="cap" aria-hidden="true">', '<i data-t="%s" data-d="%s" data-r="%s" style="background-image:url(%s%s.webp)"></i></div><div class="cap" aria-hidden="true">' % (html.escape(x['t']), nice(x['d']), st_(x['r']), d_, x['s']), 1)
    AT = {(html.escape(x['t']), nice(x['d'])): saw(x) for x in F_}; ID_ = {(html.escape(x['t']), nice(x['d'])): x['s'] for x in F_}; tags = lambda m: (lambda t, d: '<i%sdata-go="%s" data-t="%s" data-d="%s"' % (re.sub(r'data-go="[^"]*" ', '', m[1]), ID_[html.escape(t), d], m[2], d + (', ' + AT[html.escape(t), d] if AT[html.escape(t), d] else '')))(html.unescape(m[2]), m[3].split(', ')[0])
    s, n = re.subn(r'<i\b([^>]*?)data-t="([^"]*)" data-d="([^"]*)"', tags, s); assert n == len(F_), n          # where he watched it, as on the Movies page
    s, n = re.subn(r'\d+ films in the order I watched them, \d+ hours', '%d films in the order I watched them, %d hours' % (len(F_), round(sum(x['m'] for x in F_) / 60)), s); assert n == 1 and len(re.findall(r'<i\b[^>]*data-t=', s)) == len(F_), len(re.findall(r'<i\b[^>]*data-t=', s)); wr(s, T, f)
# climbing: areas
s = rd(T, '2026/climbing/index.html')
if 'const inArea' not in s:
    a = """return '<div class="bar"><div class="l">' + esc(e[0])"""; assert s.count(a) == 1
    s = s.replace(a, """const inArea = Array.from(new Set(d.filter(function(c){ return c.Area === e[0]; }).map(function(c){ return c.Crag; })));
    return '<div class="bar" title="' + esc([e[0], e[1] + ' of ' + d.length + ' pitches', inArea.slice(0, 6).join(', ') + (inArea.length > 6 ? ' and ' + (inArea.length - 6) + ' more crags' : '')].join('|')) + '"><div class="l">' + esc(e[0])""")
    wr(s, T, '2026/climbing/index.html')
# ---------- Cube page (Ben, Dec 28 2026): every solve, the best of each day, and what he changed in his method along the way. All of it is typed from what he says into cube.json ----------
CUBE = json.loads(rd(HERE, 'cube.json')); sec_ = lambda t: int(t.split(':')[0]) * 60 + float(t.split(':')[1])
clock = lambda v: '%d:%02d' % divmod(round(v), 60)
CD = [(d, [(t, sec_(t)) for t in L]) for d, L in CUBE['days']]; assert CD == sorted(CD) and len({d for d, _ in CD}) == len(CD) and all(L for _, L in CD)
SOLVES = [(d, t, v) for d, L in CD for t, v in L]; TOP = min(SOLVES, key=lambda x: x[2]); dow = lambda d: '{0:%A}, '.format(dt.date.fromisoformat(d)) + nice(d)
CHG = sorted(CUBE['changes'], key=lambda c: (c['date'], c['after']))      # after: how many of that day's solves came before it
def cubechart(h, marks=True):                            # a column of the same width for every day, from the first to the last. The line is the best time so far; lower is faster
    d0 = dt.date.fromisoformat(min([CD[0][0]] + [c['date'] for c in CHG])); n = (dt.date.fromisoformat(CD[-1][0]) - d0).days + 1
    at = lambda d, k: 100 * ((dt.date.fromisoformat(d) - d0).days + k) / n
    hi = max(v for _, _, v in SOLVES); step = next(q for q in (10, 15, 30, 60, 120, 300) if hi / q <= 5); cap = math.ceil(hi / step) * step; y = lambda v: 100 - 100 * v / cap
    out = ''.join('<div class="g" style="top:%.2f%%"><span>%s</span></div>' % (y(q), clock(q)) for q in range(0, cap + 1, step)); best, path, dots = None, '', ''
    for d, L in CD:
        low = min(v for _, v in L)
        for j, (t, v) in enumerate(L):
            x = at(d, (j + .5) / len(L)); rec = best is None or v < best; b = v == low and all(q != low for _, q in L[:j])
            if rec: path += ('M%.1f %.1f' if best is None else 'H%.1fV%.1f') % (x * 10, y(v) * 10); best = v
            say = [dow(d), t + (', best of the day' if b and len(L) > 1 else ''), 'Solve %d of %d' % (j + 1, len(L)) if len(L) > 1 else 'The only solve that day'] + (['Personal best so far'] if rec and v == TOP[2] else [])
            dots += '<i class="s%s" style="left:%.2f%%;top:%.2f%%" data-go="%s" data-h="%s">%s</i>' % (' b' if b else '', x, y(v), d, '|'.join(say), '' if marks or not b else SMALL)
            if len(SOLVES) <= 5 or b and len(CD) <= 14: dots += '<span class="t%s" style="left:%.2f%%;top:%.2f%%" aria-hidden="true">%s</span>' % (' b' if b else '', x, y(v), t)
    path += 'H1000'
    out += '<svg viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true"><path d="%s"/></svg>' % path
    if marks: out += ''.join('<div class="c" style="left:%.2f%%" data-h="%s"><b>%d</b></div>' % (at(c['date'], c['after'] / max(1, len(dict(CD).get(c['date'], [])))), html.escape('%s|%s|%s' % (nice(c['date']), c['name'], c['what'])), i + 1) for i, c in enumerate(CHG))
    every = math.ceil(n / 6); out += dots + ''.join('<span class="d" style="left:%.2f%%">%s</span>' % (100 * (i + .5) / n, '{0:%b} {0.day}'.format(d0 + dt.timedelta(i))) for i in range(0, n, every))
    return '<div class="cu" style="--h:%dpx;--z:%dpx" role="img" aria-label="%s">%s</div>' % (h, 34 if n <= 14 else 24 if n <= 45 else 16, 'Every solve by day. Best time %s' % TOP[1], out)
# How the cube looks after each step: top, front and right side, as he holds it. Dots are pieces not done yet
CUBES = ['.w.wyw.w. ....b.... ....r....', '.w.www.w. .g..g.... .r..r....', '....y.... ....b.bbb ....r.rrr', '....y.... ...bbbbbb ...rrrrrr', '.y.yyy.y. ...bbbbbb ...rrrrrr',
         '.y.yyy.y. .b.bbbbbb .r.rrrrrr', 'yygyyyoyy ybbbbbbbb rryrrrrrr', 'wwwwwwwww ggggggggg rrrrrrrrr']
def cubepic(s, body=''):
    c, k = .866, 10; out = ''; T_, F__, R_ = s.split()
    for face, (o, a, b) in ((T_, ((0, -3), (c, .5), (-c, .5))), (F__, ((-3 * c, -1.5), (c, .5), (0, 1))), (R_, ((0, 0), (c, -.5), (0, 1)))):
        for i, q in enumerate(face):
            u, v = i % 3, i // 3; p = [(o[0] + a[0] * x + b[0] * z, o[1] + a[1] * x + b[1] * z) for x, z in ((u + .06, v + .06), (u + .94, v + .06), (u + .94, v + .94), (u + .06, v + .94))]
            out += '<path class="%s" d="M%sZ"/>' % ('x' if q == '.' else q, 'L'.join('%.1f %.1f' % (x * k, z * k) for x, z in p))
    return '<svg viewBox="-27 -31 54 62" aria-hidden="true"%s>%s</svg>' % (' class="pic%s"' % body if body else '', ('<path class="k" d="M0 -30.6L26.5 -15.3V15.3L0 30.6L-26.5 15.3V-15.3Z"/>' if body else '') + out)
# On the year page (Ben: he should see the cube somewhere) each day's best is a small solved cube, the other solves are loose stickers, and a big one goes through his eight steps (go.js)
SMALL = '<svg class="pic" viewBox="-27 -31 54 62" aria-hidden="true"><use href="#cube0"/></svg>'
def cuberow(h):
    big = ''.join(cubepic(c, ' on' if i == len(CUBES) - 1 else ' ').replace('<svg ', '<svg data-n="%d  %s" ' % (i + 1, html.escape(CUBE['steps'][i][0])), 1) for i, c in enumerate(CUBES)); i = big.rindex('<path class="k"')
    big = big[:i] + '<g id="cube0" class="pic">' + big[i:].replace('</svg>', '</g></svg>')
    return '<div class="cbx"><div class="big" data-h="How a solve goes|%s"><div class="p">%s</div><p aria-hidden="true">Solved</p></div>%s</div>' % ('|'.join('%d  %s' % (i + 1, html.escape(a)) for i, (a, _) in enumerate(CUBE['steps'])), big, cubechart(h, False))
last, n_ = CD[-1], len(SOLVES); first_ = SOLVES[0]; mean = sum(v for _, v in last[1]) / len(last[1])
body = f"""<h1>Cube log</h1>
<div class="tot three">
  <div><p>Best time</p><b>{TOP[1]}</b><span>{nice(TOP[0])}</span></div>
  <div><p>Latest average</p><b>{clock(mean)}</b><span>{len(last[1])} solve{'s' * (len(last[1]) > 1)}, {nice(last[0])}</span></div>
  <div><p>Solves</p><b>{n_}</b><span>{'The first took ' + first_[1]}</span></div>
</div>
<section><h2>Getting faster</h2>
{cubechart(340)}
<p class="key2"><span><i class="s b"></i>Best of the day</span><span><i class="s"></i>Other solves</span><span><i class="l"></i>Best so far</span><span><b>1</b>Change to the method</span></p>
<ol class="chg">{''.join('<li><b>%d</b><div><p class="lab">%s</p><h3>%s</h3><p>%s</p></div></li>' % (i + 1, nice(c['date']), html.escape(c['name']), html.escape(c['what'])) for i, c in reversed(list(enumerate(CHG))))}</ol></section>
<section><h2>Every day</h2>
<div class="days">{''.join('<div id="%s"><p>%s</p><b>%s</b><span>%s</span></div>' % (d, dow(d), min(L, key=lambda x: x[1])[0], ' · '.join(t for t, _ in L)) for d, L in reversed(CD))}</div></section>
<section><h2>The method</h2>
<ol class="how">{''.join('<li>%s<h3><span>%d</span>%s</h3><p>%s</p></li>' % (cubepic(CUBES[i]), i + 1, html.escape(a), html.escape(b)) for i, (a, b) in enumerate(CUBE['steps']))}</ol>
<dl class="alg">{''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (a, html.escape(b).replace('&#x27;', '’')) for a, b in CUBE['algs'])}</dl></section>
"""
desc = 'My Rubik’s Cube times, from %s to %s, and how the method changed along the way.' % (first_[1], TOP[1])
s = page('cube', 'Cube', 'cube', desc, body); s = s.replace('</head>', """<style>
section h2{margin-bottom:24px}.cu{margin-top:58px}h3{font:400 22px/1.2 var(--font-display)}
.key2{display:flex;flex-wrap:wrap;gap:6px 26px;font-size:13px;color:var(--s-dim)}.key2 span{display:inline-flex;align-items:center;gap:9px}.key2 .s{width:9px;height:9px;border-radius:50%;background:var(--s-faint)}.key2 .s.b{width:13px;height:13px;background:var(--cube)}.key2 .l{width:20px;border-top:2px solid var(--cube)}
.key2 b,.chg li>b{flex:none;width:22px;height:22px;border:1px solid var(--s-text);border-radius:50%;font:400 12px/20px var(--font-body);text-align:center;color:var(--s-text)}
.chg{list-style:none;margin-top:40px;display:grid;gap:22px}.chg li{display:flex;gap:18px}.chg p:last-child{font-size:15px;color:var(--s-dim)}
.days>div{display:grid;grid-template-columns:minmax(0,220px) 110px minmax(0,1fr);gap:4px 24px;align-items:baseline;padding:14px 0;border-top:1px solid var(--s-line)}.days>div:first-child{border-top:0;padding-top:0}.days b{font:300 38px/1 var(--font-display);font-variant-numeric:lining-nums;color:var(--cube)}.days span{color:var(--s-dim)}
.how{list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:44px 32px}.how svg{display:block;width:96px;height:auto;margin-bottom:18px}.how h3 span{color:var(--s-faint);margin-right:9px;font-variant-numeric:lining-nums}.how p{font-size:14px;line-height:1.5;color:var(--s-dim);margin-top:6px}
.how path{stroke:var(--s-faint);stroke-width:.35}.how .x{fill:#cfcfcd}[data-theme=dark] .how .x{fill:#3a3a3a}.how .w{fill:#fdfdfb}.how .y{fill:#e6bd3f}.how .b{fill:#3b6a9e}.how .g{fill:#4b8454}.how .r{fill:#b23f39}.how .o{fill:#d47b3a}
.alg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 48px;margin-top:52px}.alg div{display:flex;gap:20px;align-items:baseline;border-top:1px solid var(--s-line);padding:14px 0}.alg dt{flex:none;width:76px;color:var(--s-dim);font-size:14px}.alg dd{font-size:17px;letter-spacing:.06em}
@media(max-width:860px){.how{grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 24px}}@media(max-width:600px){.alg{grid-template-columns:minmax(0,1fr)}.days>div{grid-template-columns:1fr auto}.days span{grid-column:1/-1}}
</style>
</head>""", 1); os.makedirs(os.path.join(T, '2026/cube'), exist_ok=True); wr(s, T, '2026/cube/index.html')
for f in ('index.html', '2026/index.html'):
    s = rd(T, f); s, n = re.subn(r'(<a class="row" href="([^"]*)flights/">)', lambda m: '<a class="row" href="%scube/"><header><h3>Cube</h3><p>%d solves, best %s</p></header>%s</a>\n' % (m[2], n_, TOP[1], cuberow(190)) + m[1], s); assert n == 1; wr(s, T, f)
print('cube: %d solves, best %s' % (n_, TOP[1]))
for f in ['index.html', '2026/index.html'] + ['2026/%s/index.html' % k for k in os.listdir(os.path.join(T, '2026')) if os.path.isdir(os.path.join(T, '2026', k))]:
    s = re.sub(r'<script src="[^"]*(?:hover|go)\.js[^"]*"></script>\n', '', rd(T, f))
    s, n = re.subn(r'(<script src="([^"]*)theme\.js[^"]*"></script>\n)', r'\1<script src="\2hover.js"></script>\n<script src="\2go.js"></script>\n', s); assert n == 1, f
    wr(s, T, f)

# ---------- The pin maps ("Where I skied" and so on) are gone: Ben found them low-res and not informative. This clears what an older run left ----------
for k in ('climbing', 'skiing', 'running', 'hiking', 'biking'):
    f = '2026/%s/index.html' % k; wr(re.sub(r'<!--places-->.*?<!--/places-->\n?', '', rd(T, f), flags=re.S).replace('<h1>Rock log</h1>', '<h1>Climb log</h1>'), T, f)
wr(rd(T, 'assets/tracker.css').split('\n/* map of places')[0].rstrip('\n') + '\n', T, 'assets/tracker.css')
if os.path.exists(os.path.join(T, 'assets/places.js')): os.remove(os.path.join(T, 'assets/places.js'))

# ---------- The main page for 2023, 2024 and 2025 (Ben): the 2026 page with that year's numbers in every section. No Books, and no climbing feet where they were never recorded ----------
MIN = json.loads(rd(HERE, 'minutes_past.json'))          # minutes of climbing outside, and of the ski days with no moving time. See CLAUDE.md for how they were worked out
def past_hours(y):                                      # sport -> running total of hours by day
    got = {k: {} for k, _ in SPORTS}; Y = str(y)
    def add(k, d, h): got[k][d] = got[k].get(d, 0) + h
    for k, L in (('Running', RAN), ('Hiking', HIKED), ('Biking', RODE)):
        for x in inview(L, Y): add(k, x['date'], x['seconds'] / 3600)
    for x in PAST['ski']:
        if x['date'][:4] == Y: add('Skiing', x['date'], x['seconds'] / 3600)
    for x in inview(LIFTED, Y): add('Lifting', x['date'], x.get('min', 0) / 60)
    for d, m in [*GYM.items(), *MIN['climb'].items()]:
        if d[:4] == Y and m: add('Climbing', d, m / 60)
    for d, m in MIN['ski'].items():
        if d[:4] == Y: assert d not in got['Skiing'], d; add('Skiing', d, m / 60)
    for d, v in OTHERS.items():
        if d[:4] == Y: add('Other', d, sum(m or 0 for m in v.values()) / 60)
    for c in D['calendar']:                             # every sport on the calendar has its hours, apart from the two climbs that were never timed
        if c['year'] == Y:
            for k in sports_(c): assert c['date'] in got[k] or MIN['climb'].get(c['date'], 1) is None and k == 'Climbing', (c['date'], k)
    for k in got: assert set(got[k]) <= {c['date'] for c in D['calendar'] if k in sports_(c)}, (k, set(got[k]) - {c['date'] for c in D['calendar'] if k in sports_(c)})
    days = [str(dt.date(y, 1, 1) + dt.timedelta(i)) for i in range((dt.date(y, 12, 31) - dt.date(y, 1, 1)).days + 1)]; out = {}
    for k in got:
        t = 0; out[k] = []
        for d in days: t += got[k].get(d, 0); out[k].append(t)
    return got, out, days
def nice_ticks(v):                                      # two or three round lines under the top
    step = next(x for x in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000) if v / x < 4); return [step * i for i in range(1, int(v / step) + 1)]
def yearpage(y):
    Y, up, base, C_ = str(y), '../../', '../2026/', {k: cmp_[k]['y%d' % y] for k in cmp_}; got, HR, days = past_hours(y); n = tally([c for c in D['calendar'] if c['year'] == Y]); pin = dict(SPORTS)
    R, Hk, B, P = (inview(L, Y) for L in (RAN, HIKED, RODE, PITCHES_)); outside = len({d for d in out_ if d[:4] == Y})
    say = dict(Climbing='%d outdoor pitches at %d crags' % (len(P), len({x['Crag'] for x in P})) if P else '%d days outside, %d inside' % (outside, n['Climbing'] - outside),
               Hiking='%s ft climbed, %d nights backpacking' % (fmt(sum(x['ft'] for x in Hk)), C_['nights']), Running='%d miles over %d runs' % (round(sum(x['miles'] for x in R)), len(R)),
               Skiing='%s runs at %s mountains' % (C_['ski_runs'], C_['ski_resorts']), Biking='%d miles over %d rides' % (round(sum(x['miles'] for x in B)), len(B)), Lifting='%d hours' % round(HR['Lifting'][-1]))
    assert n['Climbing'] == C_['climb_days'] and n['Skiing'] == C_['ski_days'] and n['Hiking'] == C_['hike_days'] and n['Lifting'] == C_['lift_days'] and abs(sum(x['miles'] for x in Hk) - C_['hike_mi']) < .1
    subs_ = ''
    for i, (k, c) in enumerate(SPORTS[:6]):
        if not n[k]: continue                           # no regular bike rides in 2023
        L, t = [dict(date=d, h=h) for d, h in sorted(got[k].items()) if h], {}
        for x in L: x['base'] = t.get(week(x['date']), 0); t[week(x['date'])] = x['base'] + x['h']
        subs_ += '<a class="sub" href="%s%s/#%d" data-s="%d" data-c="%s" style="--c:var(%s)"><header><h3><i></i><span>%s</span></h3><p>%d of %d days</p></header><p>%s</p>%s</a>\n' % (base, k.lower(), y, i, c, c, k, n[k], len(days), say[k], axis_(k, L, t, c))
    ft, feet = {'Climbing': {}, 'Hiking': {}, 'Running': {}, 'Biking': {}}, {}
    for k, L in (('Hiking', Hk), ('Running', R), ('Biking', B)):
        for x in L: ft[k][x['date']] = ft[k].get(x['date'], 0) + (x['ft'] or 0)
    for x in P: ft['Climbing'][x['Date']] = ft['Climbing'].get(x['Date'], 0) + (x['Length'] or 0)
    assert round(sum(ft['Climbing'].values())) == (C_['climb_out_ft'] or 0)
    for k in ft:
        t = 0; feet[k] = []
        for d in days: t += ft[k].get(d, 0); feet[k].append(t)
    H_, F_t = sum(v[-1] for v in HR.values()), sum(v[-1] for v in feet.values()); T1, T2 = nice_ticks(H_), nice_ticks(F_t); shown = [(k, c) for k, c in SPORTS if n[k]]
    key = '<b></b><b>Hours</b><b>Feet</b>' + ''.join('<span><i style="background:var(%s)"></i>%s</span><em>%s</em><em>%s</em>' % (c, k if k == 'Other' else '<a href="%s%s/#%d">%s</a>' % (base, k.lower(), y, k), fmt(HR[k][-1]), fmt(feet[k][-1]) if k in feet and feet[k][-1] else '') for k, c in shown)
    hrs = '<div class="row main hrs">%s%s<div class="hk">%s</div></div><!--/main-->\n' % (stack_('Hours', '%s hours' % fmt(H_), {k: HR[k] for k, _ in shown}, 'hours', T1, lambda v: '%d%s' % (v, ' h' * (v == T1[-1])), y),
        stack_('Elevation gain', '%s feet%s' % (fmt(F_t), '' if P else ', without climbing'), {k: v for k, v in feet.items() if v[-1]}, 'feet', T2, lambda v: '%dk%s' % (v / 1000, ' ft' * (v == T2[-1])), y), key)
    S_ = [x for x in SH if x['y'] == Y]; fav = sum(x['fav'] for x in S_); G_ = [x for x in GAMES if x['date'][:4] == Y][::-1]; V_ = sorted(inview(FILMS, Y), key=lambda f: f['d']); five = sum(f['r'] == 5 for f in V_); F = [x for x in FL if x['year'] == y]
    strip = strip_(V_).replace('url(posters/', 'url(../2026/movies/posters/').replace('url(../../../images/', 'url(../../images/').replace('<p class="cap" aria-hidden="true"></p>', '<div class="cap" aria-hidden="true"></div>')
    strip = re.sub(r'data-go="([^"]*)"', r'data-go="\1@%d"' % y, strip); row = lambda k, name, line, inner: '<a class="row" href="%s%s/#%d"><header><h3>%s</h3><p>%s</p></header>%s</a>\n' % (base, k, y, name, line, inner)
    body = (head_(y, '../') + '\n<p class="lede">What I did that year, and how much.</p>\n<h2 class="cat" id="activities">Activities</h2>\n' + filled(cals_(y))
            + '<div class="subs">\n%s</div>\n<!--/subs-->\n' % subs_ + CAL_JS.replace('LAST', '366') + '\n' + hrs + '<h2 class="cat" id="content">Entertainment</h2>\n'
            + row('concerts', 'Concerts', '%d shows' % len(S_) + (', %d of them favorites' % fav if fav > 1 else ', one of them a favorite' if fav else ''), gigs(up, Y))
            + row('movies', 'Movies', '%d films in the order I watched them, %d hours' % (len(V_), round(sum(f['m'] for f in V_) / 60)) + (', %s of them 5 out of 5' % ('one' if five == 1 else five) if five else ''), strip)
            + music_row(base, up, y) + '\n' + row('games', 'Games', '%d games in %d stadiums' % (len(G_), len({x['venue'] for x in G_})), '<div class="tks up">%s</div>' % ''.join(map(ticket, G_))) + hops(base, up, F) + fly(up, F))
    body = re.sub(r' data-k="(\w+) (\d+)"(?: data-days="([^"]*)")?', lambda m: wk(m, y, HR), body)
    s = rd(T, '2026/index.html'); i, j = s.index('<main>\n') + 7, s.index('</main>'); head = s[:i]; k = head.index('<body>'); hd = head[:k].replace('music, books, cube and flights', 'music and flights').replace('2026', Y)
    os.makedirs(os.path.join(T, Y), exist_ok=True); wr(hd + head[k:] + body + s[j:], T, Y, 'index.html')
    print(y, '%d hours, %d feet, %d shows, %d films, %d games, %d flights' % (H_, F_t, len(S_), len(V_), len(G_), len(F)))
PITCHES_ = [dict(x, date=x['Date']) for x in PITCHES]
for y in (2023, 2024, 2025): yearpage(y)

# ---------- Every page: tag each stylesheet and script with its contents, so a browser never mixes a new page with an old file ----------
import glob, hashlib
MARK = re.search(r"const mark = '(.*?)';", open(os.path.join(HERE, '..', 'templates.js'), encoding='utf-8').read())[1]      # the little camera beside his name
ICONS = ''.join(re.findall(r'  <link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>\n', open(os.path.join(HERE, '..', 'index.html'), encoding='utf-8').read())); assert ICONS.count('<link') == 4      # the site's icon, same lines as every other page
for f in glob.glob(os.path.join(T, '**', 'index.html'), recursive=True):
    def tag(m):
        own = os.path.normpath(os.path.join(os.path.dirname(f), m[2]))
        if not os.path.exists(own): own = os.path.join(T, 'assets', os.path.basename(m[2]))
        return '%s"%s?v=%s"' % (m[1], m[2], hashlib.md5(open(own, 'rb').read()).hexdigest()[:8])
    s = open(f, encoding='utf-8').read()
    if 'class="mark"' not in s: s = s.replace('>Ben Sauberman</a>', '>' + MARK + 'Ben Sauberman</a>', 1)
    if 'rel="icon"' not in s: s = s.replace('</head>', ICONS + '</head>', 1)
    wr(re.sub(r'(href=|src=)"((?!https?:)[^"?]+\.(?:css|js))(?:\?v=\w+)?"', tag, s), f)
