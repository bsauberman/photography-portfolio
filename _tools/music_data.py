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

# The year page's Music row: who peaked in each month, by their biggest month, so nobody appears twice
now = R[-1][0].year; M = C.defaultdict(C.Counter); peak = [[] for _ in range(12)]
for t, a, _ in R:
    if t.year == now: M[a][t.month] += 1
for a, c in M.items():
    m, n = c.most_common(1)[0]; peak[m - 1].append([nm(a), slug(a), n, sum(c.values())])
json.dump(dict(year=now, plays=sum(sum(c.values()) for c in M.values()), artists=len(M), peaks=[sorted(p, key=lambda x: (-x[2], x[0]))[:3] for p in peak]), open(os.path.join(HERE, 'music_peaks.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
