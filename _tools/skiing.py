#!/usr/bin/env python3
"""Adds the Skiing page and the Activities / Content grouping to trackers/.

Run from anywhere, after trackers-drafts/_src/publish.py (which deletes and rewrites trackers/):
    python3 _tools/skiing.py
Safe to run twice. Data: _tools/ski_2026.json (made from Strava recordings) plus the published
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

p = rd(T, '2026/activities/index.html')
p = sub1(p, '2026 leaves them out for the December days that only Strava recorded.',
         'Four December 2026 days are worked out from Strava instead.')
p = sub1(p, 'new days come from Strava instead, without ski runs or vertical.',
         'new days come from Strava instead. Ski runs and vertical for those days are worked out from its altitude recording.')
wr(p, T, '2026/activities/index.html')

# ---------- Shared bar: two groups ----------
GROUPS = [[('activities', 'Activities'), ('climbing', 'Climbing'), ('skiing', 'Skiing')],
          [('#content', 'Content'), ('concerts', 'Concerts'), ('movies', 'Movies'), ('music', 'Music')]]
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
/* Activities and Content groups (_tools/skiing.py) */
.tb__r{gap:34px}.tb__g{display:flex;gap:20px}
.tb__g a:first-child{color:var(--s-text)}
.tb__g+.tb__g{padding-left:34px;background:linear-gradient(var(--s-line),var(--s-line)) left center/1px 16px no-repeat}
@media(max-width:940px){
  .tb{position:static;height:auto;flex-wrap:wrap;gap:0 18px;padding-top:16px;padding-bottom:6px}
  .tb__r{width:100%;flex-wrap:wrap;gap:0 34px;overflow:visible;margin-top:8px}
  .tb__r a{padding:10px 0 8px;letter-spacing:.09em}
  .tb #theme{position:absolute;top:10px;right:clamp(16px,4vw,64px)}
}
@media(max-width:600px){.tb__g{width:100%;gap:18px}.tb__g+.tb__g{padding-left:0;background:none}}
"""
css = rd(T, 'assets/tracker.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + BAR_CSS, T, 'assets/tracker.css')

# ---------- Year page ----------
AREA = {'Eldora': 0, 'Keystone': 1, 'Arapahoe Basin': 1, 'Copper': 1, 'Breckenridge': 1,
        'Vail': 2, 'Winter Park': 2, 'Steamboat': 2, 'Banff Sunshine': 3, 'Lake Louise': 3}
AREAS = [('Eldora', '--pin3'), ('Summit County', '--pin1'), ('Elsewhere in Colorado', '--pin4'), ('Banff', '--pin2')]
yday = lambda d: dt.date.fromisoformat(d).timetuple().tm_yday - 1
top = max(d['runs'] for d in DAYS)
rects = ''.join('<rect x="%.1f" y="%.1f" width="5" height="%.1f" fill="var(%s)"/>' % (
    yday(d['date']) / 365 * 1200, 110 - d['runs'] / top * 110, d['runs'] / top * 110, AREAS[AREA[d['mountain']]][1]) for d in DAYS)
key = '<div class="key">' + ''.join('<span><i style="background:var(%s)"></i>%s</span>' % (c, n) for n, c in AREAS) + '</div>'
runs, vert, miles, days, mtns = (cmp_[k]['y2026'] for k in ('ski_runs', 'ski_vert', 'ski_mi', 'ski_days', 'ski_resorts'))
assert days == len(DAYS) and mtns == len({d['mountain'] for d in DAYS})

YEAR_CSS = """
/* Activities and Content groups (_tools/skiing.py) */
.cat{font:300 clamp(48px,7.5vw,92px)/1 var(--font-display);letter-spacing:-.01em;margin-top:clamp(64px,9vw,112px);scroll-margin-top:80px}
.cat+.mo{margin-top:28px}
.row{padding:22px 0 40px}.row header{margin-bottom:22px}
.row h3{font:300 clamp(28px,3.4vw,40px)/1 var(--font-display)}.row:hover h3{font-style:italic}
"""
css = rd(T, 'assets/year.css').split('\n/* Activities and Content groups')[0].rstrip('\n')
wr(css + '\n' + YEAR_CSS, T, 'assets/year.css')

for f, up in (('index.html', '../'), ('2026/index.html', '../../')):
    s = regroup(rd(T, f), up, None)
    base = re.search(r'<a class="row" href="([^"]*)climbing/">', s)[1]
    s = s.replace('A year of activities, climbing, concerts, movies and music', 'A year of climbing, skiing, concerts, movies and music')
    s = s.replace('content="Activities, climbing, concerts, movies and music across 2026"', 'content="Activities, climbing, skiing, concerts, movies and music across 2026"')
    if 'class="cat"' not in s:
        s = s.replace('Five trackers, January to December.', 'Six trackers, January to December.')
        mo = re.search(r'<div class="mo".*?</div>\n', s, re.S)[0]
        s = s.replace(mo, '<h2 class="cat" id="activities">Activities</h2>\n' + mo, 1)
        s = re.sub(r'(<a class="row".*?<header>)<h2>(.*?)</h2>', r'\1<h3>\2</h3>', s)
        s = s.replace('<h3>Activities</h3>', '<h3>Every sport</h3>', 1)
        i = s.index('<a class="row" href="%sconcerts/">' % base)
        s = s[:i] + '<h2 class="cat" id="content">Content</h2>\n' + mo + s[i:]
    s = re.sub(r'<a class="row" href="[^"]*skiing/">.*?</a>\n', '', s, flags=re.S)
    row = ('<a class="row" href="%sskiing/"><header><h3>Skiing</h3><p>%s runs over %s days at %s mountains</p></header>'
           '<svg viewBox="0 0 1200 110" preserveAspectRatio="none" aria-hidden="true"><path d="M0 109.5H1200" stroke="currentColor" stroke-opacity=".25" vector-effect="non-scaling-stroke"/>%s</svg>%s</a>\n'
           % (base, runs, days, mtns, rects, key))
    i = s.index('<h2 class="cat" id="content">')
    wr(s[:i] + row + s[i:], T, f)

# ---------- Skiing page ----------
fmt = lambda n: format(int(round(n)), ',')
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
bars = ''.join('<button type="button" data-i="%d" style="left:%.2f%%;height:%.1f%%;--c:var(%s)" aria-label="%s, %s, %d runs"></button>' % (
    i, yday(d['date']) / 365 * 100, d['runs'] / top * 100, AREAS[AREA[d['mountain']]][1], d['mountain'], nice(d['date']), d['runs']) for i, d in enumerate(DAYS))
months = ''.join('<span>%s</span>' % m for m in 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())
smonths = ''.join('<span style="left:%.2f%%">%s</span>' % (o / SPAN * 100, m) for o, m in ((0, 'Oct'), (31, 'Nov'), (61, 'Dec'), (92, 'Jan'), (123, 'Feb'), (151, 'Mar'), (182, 'Apr'), (212, 'May'), (243, 'Jun')))
js = json.dumps([dict(d=x['date'], m=x['mountain'], r=x['runs'], s=x['seconds'], v=x['mph'], ft=x['ft']) for x in DAYS], separators=(',', ':'))
counted = sum(d['runs'] for d in DAYS)
desc = '%s runs over %s days at %s mountains in 2026, day by day.' % (runs, days, mtns)

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ben Sauberman — Skiing, 2026</title>
  <meta name="description" content="{desc}" />
  <meta property="og:title" content="Skiing, 2026 — Ben’s Trackers" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:image" content="https://bensauberman.com/images/og-trackers-skiing.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="800" />
  <meta property="og:image:alt" content="Totals from my 2026 ski log" />
  <meta property="og:url" content="https://bensauberman.com/trackers/2026/skiing" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary_large_image" />
  <script>try{{document.documentElement.dataset.theme=localStorage.getItem('theme')==='dark'?'dark':'light'}}catch(e){{}}</script>
  <link rel="stylesheet" href="../../../trackers/assets/tracker.css" />
  <link rel="stylesheet" href="../../../trackers/assets/skiing.css" />
</head>
<body>
<nav class="tb" aria-label="Trackers"><div class="tb__l"><a class="tb__name" href="../../../">Ben Sauberman</a><a href="../../../trackers/">Trackers</a></div><div class="tb__r">{bar('../../../', 'skiing')}<button type="button" id="theme" aria-label="Switch between light and dark"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></div></nav>
<main>
<h1>Snow log</h1>
<div class="tot">
  <div><p>Runs</p><b>{runs}</b><span>{days} days on snow</span></div>
  <div><p>Vertical feet</p><b>{fmt(vert)}</b><span>≈ {vert / 29032:.1f} Everests, all downhill</span></div>
  <div><p>Miles</p><b>{fmt(miles)}</b><span>{fmt(hours)} hours out, lifts included</span></div>
  <div><p>Mountains</p><b>{mtns}</b><span>8 in Colorado, 2 in Banff</span></div>
</div>

<section id="day" aria-label="One ski day at a time">
  <div class="dh"><div aria-live="polite"><p class="lab" id="dDate"></p><h2 id="dName"></h2></div><p id="dSum"></p></div>
  <svg id="prof" viewBox="0 0 1080 260" preserveAspectRatio="none" role="img" aria-label="Elevation through the day"></svg>
  <div class="ax"><span id="dHi"></span><span><i></i>Run<i class="lift"></i>Lift</span></div>
  <div class="nav"><button type="button" id="prev" aria-label="Previous ski day">‹</button><input type="range" id="range" min="0" max="{len(DAYS) - 1}" value="{len(DAYS) - 1}" aria-label="Ski day"><button type="button" id="next" aria-label="Next ski day">›</button><span id="pos"></span></div>
</section>

<section>
  <h2>Days on snow</h2>
  <div class="bars">{bars}</div>
  <div class="mo" aria-hidden="true">{months}</div>
  {key}
  <p class="note">Bar height is runs that day. Select a bar to see the day above.</p>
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

<p class="note src">Totals come from Slopes, plus four December days worked out from Strava. The daily profiles, run counts and speeds come from Strava’s GPS, so the days add up to {counted} runs instead of {runs}.</p>
</main>
<script src="../../../trackers/assets/theme.js"></script>
<script>const DAYS={js};</script>
<script src="../../../trackers/assets/skiing.js"></script>
</body>
</html>
'''
wr(page, T, '2026/skiing/index.html')
wr(rd(HERE, 'skiing.css'), T, 'assets/skiing.css')
wr(rd(HERE, 'skiing.js'), T, 'assets/skiing.js')
print('skiing: %s runs, %s ft, %s mi, %s days; daily bars add up to %s runs' % (runs, fmt(vert), miles, days, counted))
