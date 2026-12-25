#!/usr/bin/env python3
"""Draws the map behind each run, hike, ride and ski day on the sport pages.

Input:  _tools/tracks_2026.json and tracks_past.json (2023 to 2025), encoded polylines by outing. Home is already cut out of it: never add raw Strava tracks.
Output: images/trackers/maps/<outing>.webp and _tools/maps_2026.json, maps_past.json (the route in the image's own coordinates).
Needs:  python3 -m pip install --user numpy pillow polyline pyarrow shapely, plus network.
Run:    python3 _tools/maps.py            only outings without an image
        python3 _tools/maps.py --all      redraw everything
Sources: terrain from the public elevation tiles on AWS; roads, trails and water from Overture Maps (OpenStreetMap).
"""
import io, json, math, os, re, sys, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np, polyline, requests, shapely
import pyarrow.parquet as pq
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'images', 'trackers', 'maps')
W, H, SS = 1080, 540, 2                       # route units; images are drawn at W*1.5 from a 2x canvas
IW, IH = 1620, 810
DEM = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'
OV = 'https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
S = requests.Session(); S.mount('https://', requests.adapters.HTTPAdapter(pool_maxsize=64, max_retries=4))

# ---------- frames (Web Mercator, whole world = 1) ----------
merc = lambda la, lo: ((lo + 180) / 360, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2)
def frame(parts):
    p = [merc(*q) for s in parts for q in s]; xs, ys = zip(*p); la = parts[0][0][0]
    unit = 40075017 * math.cos(math.radians(la))                           # metres per world width here
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = max((max(xs) - min(xs)) / 700, (max(ys) - min(ys)) / 440, 900 / unit / W)   # route stays inside the middle 700 x 440
    return cx - s * W / 2, cy - s * H / 2, s, unit
def lonlat(x, y): return x * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y))))
def box(f): a, b = lonlat(f[0], f[1] + f[2] * H), lonlat(f[0] + f[2] * W, f[1]); return a + b

# ---------- terrain ----------
tiles, lock = {}, threading.Lock()
def tile(z, x, y):
    k = (z, x, y)
    if k not in tiles:
        r = S.get(DEM % k, timeout=60); r.raise_for_status()
        a = np.asarray(Image.open(io.BytesIO(r.content)).convert('RGB')).astype(np.float32)
        with lock: tiles[k] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return tiles[k]
def height(f, w, h, cuts=False):
    s = f[2] * W / w; z = max(3, min(14, round(-math.log2(s * 256)))); n = 2 ** z * 256
    x0, y0, x1, y1 = f[0] * n, f[1] * n, (f[0] + s * w) * n, (f[1] + s * h) * n
    a, b, c, d = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    g = np.block([[tile(z, x, y) for x in range(a, c + 1)] for y in range(b, d + 1)])
    e = np.asarray(Image.fromarray(g).transform((w, h), Image.AFFINE, ((x1 - x0) / w, 0, x0 - a * 256, 0, (y1 - y0) / h, y0 - b * 256), Image.BICUBIC))
    return (e, [seams(g, 1, x0 - a * 256, (x1 - x0) / w, w), seams(g, 0, y0 - b * 256, (y1 - y0) / h, h)]) if cuts else e
def seams(g, ax, start, per, size):                  # columns (or rows) where two surveys meet with a step between them
    d = np.median(np.abs(np.diff(g, axis=ax)), axis=1 - ax); n = len(d)
    near = np.array([np.median(d[max(0, i - 25):i + 26]) for i in range(n)])
    r = math.ceil(4 / per) + 7
    return [(int(max(1, c - r)), int(min(size - 2, c + r))) for c in ((i + 1 - start) / per for i in np.nonzero(d > 5 * near + 2)[0]) if 0 < c < size]
def blur(a, r):
    k = np.exp(-np.arange(-3 * r, 3 * r + 1) ** 2 / (2 * r * r)); k /= k.sum(); m = len(k) // 2
    for ax in (0, 1):
        p = np.pad(a, [(m, m) if i == ax else (0, 0) for i in (0, 1)], 'edge')
        a = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), ax, p)
    return a
def relief(e, cuts, metres):
    e = blur(e, 2); gy, gx = np.gradient(e, metres); slope = np.percentile(np.hypot(gx, gy), 90)
    ex = min(5, max(.8, .55 / (slope + 1e-6))); gx, gy = gx * ex, gy * ex
    n = np.sqrt(gx * gx + gy * gy + 1); out = 0
    for az, wt in ((315, .6), (270, .2), (0, .2)):
        a = math.radians(az); lx, ly, lz = math.sin(a) * .7, -math.cos(a) * .7, .71
        out = out + wt * np.clip((-gx * lx - gy * ly + lz) / n, 0, 1)
    tone = np.clip(228 + (out - .71) * 150, 120, 250)
    span = np.percentile(e, 98) - np.percentile(e, 2)
    step = next(k for k in (5, 10, 20, 50, 100, 200, 500) if span / k < 22)
    q = np.floor(e / step); edge = np.zeros(e.shape, bool)
    edge[:, 1:] |= q[:, 1:] != q[:, :-1]; edge[1:] |= q[1:] != q[:-1]
    tone = tone - edge * 13
    for a, b in cuts[0]: t = np.linspace(0, 1, b - a + 1); tone[:, a:b + 1] = tone[:, [a]] * (1 - t) + tone[:, [b]] * t
    for a, b in cuts[1]: t = np.linspace(0, 1, b - a + 1)[:, None]; tone[a:b + 1] = tone[[a]] * (1 - t) + tone[[b]] * t
    return tone

# ---------- roads, trails, water ----------
def ls(pre):
    out, tok = [], ''
    while True:
        t = S.get(OV, params={'list-type': 2, 'prefix': pre, **({'continuation-token': tok} if tok else {})}).text
        out += [(k, int(n)) for k, n in re.findall(r'<Key>(.*?)</Key>.*?<Size>(\d+)</Size>', t, re.S)]
        m = re.search(r'<NextContinuationToken>(.*?)<', t)
        if not m: return out
        tok = m[1]
class Remote(io.RawIOBase):
    def __init__(s, k, n): s.k, s.n, s.p = k, n, 0
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = {0: o, 1: s.p + o, 2: s.n + o}[w]; return s.p
    def read(s, n=-1):
        n = s.n - s.p if n < 0 else n
        if not n: return b''
        r = S.get(OV + s.k, headers={'Range': 'bytes=%d-%d' % (s.p, s.p + n - 1)}, timeout=120); r.raise_for_status()
        s.p += len(r.content); return r.content
def overture(boxes):
    B = np.array(boxes)
    hit = lambda b: ((b[0] < B[:, 2]) & (B[:, 0] < b[2]) & (b[1] < B[:, 3]) & (B[:, 1] < b[3])).any()
    def one(job):
        f = pq.ParquetFile(Remote(*job)); m = f.metadata; out = []
        names = [m.row_group(0).column(i).path_in_schema for i in range(m.num_columns)]
        ix = [names.index('bbox.' + k) for k in ('xmin', 'ymin', 'xmax', 'ymax')]
        for g in range(m.num_row_groups):
            st = [m.row_group(g).column(i).statistics for i in ix]
            if not hit((st[0].min, st[1].min, st[2].max, st[3].max)): continue
            for d in f.read_row_group(g, columns=['geometry', 'bbox', 'subtype', 'class']).to_pylist():
                b = tuple(d['bbox'][k] for k in ('xmin', 'ymin', 'xmax', 'ymax'))
                if hit(b): out.append((b, d['subtype'], d['class'], d['geometry']))
        return out
    rel = sorted(re.findall(r'<Prefix>(release/[\d.-]+/)</Prefix>', S.get(OV, params={'list-type': 2, 'prefix': 'release/', 'delimiter': '/'}).text))[-1]
    res = []
    for t in ('theme=transportation/type=segment/', 'theme=base/type=water/'):
        with ThreadPoolExecutor(24) as ex: res.append([r for o in ex.map(one, ls(rel + t)) for r in o])
    return res
BIG, MID = {'motorway', 'trunk', 'primary'}, {'secondary', 'tertiary'}
SMALL = {'residential', 'unclassified', 'living_street', 'pedestrian'}
TRAIL = {'path', 'track', 'footway', 'cycleway', 'bridleway', 'steps'}

def draw(key, parts, segs, water):
    f = frame(parts); w, h = W * SS, H * SS; k = 1 / f[2] * SS
    px = lambda g: [((lo + 180) / 360 * 1 / f[2] * SS - f[0] * k, (merc(la, 0)[1] - f[1]) * k) for lo, la in g.coords]
    mpp = f[2] * f[3]                                                       # metres per route unit
    im = Image.fromarray(relief(*height(f, w, h, True), mpp / SS).astype(np.uint8)); d = ImageDraw.Draw(im)
    b = box(f); near = lambda q: q[0] < b[2] and b[0] < q[2] and q[1] < b[3] and b[1] < q[3]
    clip = shapely.box(b[0] - .01, b[1] - .01, b[2] + .01, b[3] + .01)
    def geoms(g):
        g = shapely.from_wkb(g)
        if not g.is_valid: g = shapely.make_valid(g)
        g = g.intersection(clip); return list(getattr(g, 'geoms', [g]))
    mask = Image.new('L', im.size, 0); md = ImageDraw.Draw(mask)
    for q, sub, cls, g in water:
        if not near(q): continue
        for s in geoms(g):
            if s.geom_type == 'Polygon' and not s.is_empty:
                md.polygon(px(s.exterior), fill=255)
                for r in s.interiors: md.polygon(px(r), fill=0)
            elif s.geom_type == 'LineString' and not s.is_empty and mpp < 22 and sub in ('river', 'stream', 'canal'):
                md.line(px(s), fill=255 if sub == 'river' else 130, width=4 if sub == 'river' else 2)
    im.paste(198, mask=mask); d = ImageDraw.Draw(im)
    todo = {0: [], 1: [], 2: [], 3: []}
    for q, sub, cls, g in segs:
        if sub != 'road' or not near(q): continue
        c = 3 if cls in BIG else 2 if cls in MID else 1 if cls in SMALL else 0 if cls in TRAIL else None
        if c is None or (c == 0 and mpp > 16) or (c == 1 and mpp > 28): continue
        todo[c] += [px(s) for s in geoms(g) if s.geom_type == 'LineString' and not s.is_empty]
    fine = max(.6, min(1.5, 9 / mpp))
    for l in todo[0]: d.line(l, fill=178, width=max(1, round(1.6 * fine)))
    for c, wd in ((1, 3.2), (2, 5), (3, 7)):
        ws = max(2, round(wd * fine))
        if c > 1:
            for l in todo[c]: d.line(l, fill=196, width=ws + 3, joint='curve')
        for l in todo[c]: d.line(l, fill=255, width=ws, joint='curve')
    im.resize((IW, IH), Image.LANCZOS).save(os.path.join(OUT, key + '.webp'), 'WEBP', quality=62, method=6)
    route = lambda p: [tuple(round(v, 1) for v in ((x - f[0]) / f[2], (y - f[1]) / f[2])) for x, y in (merc(*q) for q in p)]
    path = lambda p: 'M' + 'L'.join('%g %g' % q for q in p)
    if not key.startswith('ski'): return {'d': ''.join(path(route(p)) for p in parts)}
    e = height(f, W, H); up = down = ''                                    # ski: a stretch that climbs is a lift
    at = lambda q: float(e[min(H - 1, max(0, int(q[1]))), min(W - 1, max(0, int(q[0])))])
    for p in parts:
        r = route(p)
        for a, c in zip(r, r[1:]):
            m = math.dist(a, c) * mpp; bit = 'M%g %gL%g %g' % (a + c)
            if m > 150 and at(c) - at(a) > .08 * m: up += bit
            else: down += ('L%g %g' % c if down.endswith('%g %g' % a) else bit)
    return {'d': down, 'up': up}

if __name__ == '__main__':
    sets = {n: json.load(open(os.path.join(HERE, 'tracks_%s.json' % n))) for n in ('2026', 'past')}      # past is 2023 to 2025
    T = {k: [polyline.decode(s) for s in v] for d in sets.values() for k, v in d.items()}
    os.makedirs(OUT, exist_ok=True); M = {}
    for n in sets:
        mj = os.path.join(HERE, 'maps_%s.json' % n)
        if os.path.exists(mj): M.update(json.load(open(mj)))
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    todo = [k for k in T if (k in only if only else '--all' in sys.argv or k not in M or not os.path.exists(os.path.join(OUT, k + '.webp')))]
    if not todo: sys.exit('nothing to draw')
    segs, water = overture([box(frame(T[k])) for k in todo]); print(len(todo), 'maps;', len(segs), 'roads and trails,', len(water), 'waters', flush=True)
    with ThreadPoolExecutor(4) as ex:
        for k, r in zip(todo, ex.map(lambda k: draw(k, T[k], segs, water), todo)): M[k] = r
    for n, d in sets.items(): json.dump({k: M[k] for k in d if k in M}, open(os.path.join(HERE, 'maps_%s.json' % n), 'w'), indent=0)
    print('%.1f MB of images' % (sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) / 1e6))
