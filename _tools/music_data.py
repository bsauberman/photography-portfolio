"""Totals per year for the Music page, from a Last.fm export. Only totals are written: never commit the export itself (the play log).
python3 _tools/music_data.py path/to/lastfm.csv names.json   (names.json: Last.fm's spelling of an artist -> how they write it)"""
import collections as C, csv, datetime as dt, json, os, re, sys, unicodedata, zoneinfo
HERE = os.path.dirname(os.path.abspath(__file__)); Z = zoneinfo.ZoneInfo('America/Denver')
names = json.load(open(sys.argv[2])); nm = lambda a: names.get(a, a)
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip('-')
R = sorted((dt.datetime.fromtimestamp(int(r['uts']), Z), r['artist'], r['track']) for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')))
first = {}
for t, a, _ in R: first.setdefault(a, t)
def year(L, y):
    c, s, songs = C.Counter(a for _, a, _ in L), C.Counter((a, k) for _, a, k in L), {}
    for (a, k), n in s.most_common(): songs.setdefault(a, k)
    top = c.most_common(11); over = c.most_common(10); bars = {a: [0] * (52 if y else 12) for a, _ in over}
    for t, a, _ in L:
        if a in bars: bars[a][min(51, (t.timetuple().tm_yday - 1) // 7) if y else t.year - 2015] += 1
    new = [a for a in c if first[a].year == y]
    return dict(plays=len(L), artists=len(c), days=len({t.date() for t, _, _ in L}), top=[[nm(a), slug(a), n, songs[a]] for a, n in top],
                over=[[nm(a), slug(a), bars[a]] for a, _ in over], songs=[[k, nm(a), slug(a), n] for (a, k), n in s.most_common(10)],
                new=[len(new), [[nm(a), slug(a), c[a], str(first[a].date())] for a in sorted(new, key=lambda a: -c[a])[:3]]] if y and y > 2016 else None)
out = {str(y): year([r for r in R if r[0].year == y], y) for y in range(2015, R[-1][0].year)}; out['all'] = year(R, None)
json.dump(out, open(os.path.join(HERE, 'music_years.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print({k: (v['plays'], v['artists'], v['days']) for k, v in out.items()}, '2026:', sum(r[0].year == 2026 for r in R))

now = R[-1][0].year; M = {a for t, a, _ in R if t.year == now}

# Albums. Deluxe, expanded and remastered editions count as the album itself. A single isn't an album: at least FOUR different songs played from it, ever.
# A sitting is SIX or more different songs from one album in a row, with nothing else between them and no gap over an hour.
FOUR, SIX, GAP = 4, 6, 3600
JOINT = {'9 months & 50 hours': 'Fred again..'}      # one record, but Last.fm files each song under whoever is named first
SAME = {'9 months and 50 hours': '9 months & 50 hours', 'Portal (The Otherside)': 'Portal', 'The Great Divide: The Last of the Bugs': 'The Great Divide', 'PRATTS & PAIN (It Ain\'t Over Til It Ends Edition)': 'Pratts & Pain',
        'OK Computer OKNOTOK 1997 2017': 'OK Computer', 'Pure Heroine (Extended)': 'Pure Heroine', 'Dream Your Life Away - Deluxe Edition': 'Dream Your Life Away'}      # later editions with a name of their own, checked by their songs
ed = lambda t: re.sub(r'\s*[(\[][^)\]]*(?:deluxe|expanded|remaster|bonus|anniversary|special edition|extended edition)[^)\]]*[)\]]', '', SAME.get(t, t), flags=re.I).strip() or t
P = sorted((int(r['uts']), JOINT.get(ed(r['album']), r['artist']), ed(r['album']), r['track']) for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')))
has = C.defaultdict(set)
for _, a, t, k in P: has[a, t].add(k)
real = {k for k, v in has.items() if k[1] and len(v) >= FOUR}
sat, i = [], 0
while i < len(P):
    j = i + 1
    while j < len(P) and P[j][1:3] == P[i][1:3] and P[j][0] - P[j - 1][0] <= GAP: j += 1
    if P[i][1:3] in real and len({p[3] for p in P[i:j]}) >= SIX: sat.append((dt.datetime.fromtimestamp(P[i][0], Z).year, P[i][1:3], j - i))
    i = j
A = {}
def aid(k):      # every album named once, by its cover's file name
    s = slug(k[0] + ' ' + k[1])[:70].strip('-'); assert A.setdefault(s, [k[1], nm(k[0])]) == [k[1], nm(k[0])], s; return s
def albums(y):
    L = [(dt.datetime.fromtimestamp(u, Z), (a, t)) for u, a, t, _ in P]; L = [x for x in L if not y or x[0].year == y]
    c, s = C.Counter(k for _, k in L if k in real), [x for x in sat if not y or x[0] == y]; T = C.defaultdict(C.Counter)
    for t, k in L:
        if k in real: T[t.month - 1 if y else t.year - 2015][k] += 1
    top = lambda q: min(q.items(), key=lambda x: (-x[1], x[0]))
    return dict(top=[[aid(k), n] for k, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:8]], by=[[aid(top(T[m])[0]), top(T[m])[1]] if T[m] else None for m in range(12)],
                sat=[len(s), round(100 * sum(x[2] for x in s) / len(L))], full=[[aid(k), n] for k, n in sorted(C.Counter(x[1] for x in s).items(), key=lambda x: (-x[1], x[0]))[:8]])
al = {str(y): albums(y) for y in range(2015, now + 1)}; al['all'] = albums(None)
# The year pages' Music row, 2023 on: each month's ten most played albums, repeats and all
def monthly(y):
    c, T, L = C.Counter(), [C.Counter() for _ in range(12)], [r for r in R if r[0].year == y]
    for u, a, t, _ in P:
        d = dt.datetime.fromtimestamp(u, Z)
        if d.year == y and (a, t) in real: c[a, t] += 1; T[d.month - 1][a, t] += 1
    return dict(year=y, plays=len(L), artists=len({r[1] for r in L}), by=[sum(r[0].month == m for r in L) for m in range(1, 13)], through=str(L[-1][0].date()), months=[[[aid(k), n, c[k]] for k, n in sorted(q.items(), key=lambda x: (-x[1], x[0]))[:10]] for q in T])
row = monthly(now); rows = {str(y): monthly(y) for y in range(2023, now)}
json.dump(dict(names=A, years=al, row=row, rows=rows), open(os.path.join(HERE, 'music_albums.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(A), 'covers needed in images/trackers/albums/', {k: v['sat'] for k, v in al.items()})
