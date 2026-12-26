"""Makes the map of Visakhapatnam that src/assets/vizag.js draws.
Input: b.pq, road.pq, water.pq, use.pq (Overture Maps, release 2026-12-16, area 83.16,17.62,83.44,17.86) in the current folder, and public elevation tiles.
Output: src/assets/vizag-1.js (ground, roads, main buildings) and vizag-2.js (all other buildings). Usage: python vizag.py <output folder>
Few buildings in the source carry a height. The others are estimated from the size of the building."""
import pyarrow.parquet as pq, numpy as np, shapely, math, json, urllib.request, io, base64, sys, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
LON, LAT, KX, KY = 83.30, 17.73, 14400, 12400                       # centre, and half the width and height in metres
MX, MY = 111320 * math.cos(math.radians(LAT)), 110600
CORE = (1500, 900, 3000)                                            # the detailed square: centre and half the side
OUT = sys.argv[1]; rng = np.random.default_rng(7)

def load(f):
    t = pq.read_table(f); g = shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))
    return t, shapely.transform(g, lambda a: np.c_[(a[:, 0] - LON) * MX, -(a[:, 1] - LAT) * MY])   # x east, y south

def elevation(w, h):
    if os.path.exists('elev2.npy'): return np.load('elev2.npy')
    n = 2 ** 13; tx = lambda lo: (lo + 180) / 360 * n; ty = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / math.pi) / 2 * n
    lo = LON + np.linspace(-KX, KX, w) / MX; la = LAT - np.linspace(-KY, KY, h) / MY; X, Y = tx(lo), ty(la)
    x0, x1, y0, y1 = int(X.min()), int(X.max()), int(Y.min()), int(Y.max()); M = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), 'float32')
    def tile(p):
        q = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{p[0]}/{p[1]}.png', timeout=40).read())).convert('RGB')).astype('float32')
        M[(p[1] - y0) * 256:(p[1] - y0 + 1) * 256, (p[0] - x0) * 256:(p[0] - x0 + 1) * 256] = q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768
    with ThreadPoolExecutor(16) as ex: list(ex.map(tile, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
    E = M[np.ix_(((Y - y0) * 256).astype(int), ((X - x0) * 256).astype(int))]; np.save('elev2.npy', E); return E

class Sheet:
    """A picture of a part of the map."""
    def __init__(s, x0, y0, x1, y1, w):
        s.o, s.k, s.size = (x0, y0), w / (x1 - x0), (w, round(w * (y1 - y0) / (x1 - x0))); s.box = shapely.box(x0 - 300, y0 - 300, x1 + 300, y1 + 300)
    def pts(s, c, dx=0, dy=0): return [tuple(p) for p in ((c + [dx - s.o[0], dy - s.o[1]]) * s.k)]
    def fill(s, d, g, v, dx=0, dy=0):
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon' and not q.is_empty:
                d.polygon(s.pts(shapely.get_coordinates(q.exterior), dx, dy), fill=v)
    def water(s, geoms):
        """distance to the shore: 128 is the shore, above is land"""
        im = Image.new('L', s.size, 255); d = ImageDraw.Draw(im)
        for g in geoms:
            for q in shapely.get_parts(shapely.intersection(g, s.box)):
                if q.geom_type == 'Polygon' and not q.is_empty:
                    d.polygon(s.pts(shapely.get_coordinates(q.exterior)), fill=0)
                    for r in q.interiors: d.polygon(s.pts(shapely.get_coordinates(r)), fill=255)
        return np.asarray(im) > 127

def distance(m, px):
    """distance in pixels to the nearest True, in two sweeps along each axis (good enough for a soft shore)"""
    D = np.where(m, 0, 1e6).astype('float32')
    for _ in range(2):
        for ax in (0, 1):
            for rev in (0, 1):
                A = np.moveaxis(D, ax, 0); A = A[::-1] if rev else A
                for i in range(1, len(A)):
                    a = np.minimum(A[i], A[i - 1] + 1); l = np.r_[1e6, A[i - 1][:-1]]; r = np.r_[A[i - 1][1:], 1e6]; A[i] = np.minimum(a, np.minimum(l, r) + 1.41421)
    return D * px

def webp(im, q):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

b, bg = load('b.pq'); c = shapely.get_coordinates(shapely.centroid(bg)); area = shapely.area(bg)
fl = b['num_floors'].to_numpy(zero_copy_only=False).astype(float); ht = b['height'].to_numpy(zero_copy_only=False).astype(float); cls = np.array([v or '' for v in b['class'].to_pylist()])
near = np.hypot(c[:, 0] - 1700, c[:, 1] - 600); keep = (abs(c[:, 0]) < KX) & (abs(c[:, 1]) < KY) & (area > np.where(near < 4500, 32, 62))
bg, c, area, fl, ht, near, cls = (v[keep] for v in (bg, c, area, fl, ht, near, cls)); print('buildings', len(bg))
env = shapely.oriented_envelope(bg); ec = np.array([shapely.get_coordinates(e)[:4] if e.geom_type == 'Polygon' else np.zeros((4, 2)) for e in env])
u, v = ec[:, 1] - ec[:, 0], ec[:, 2] - ec[:, 1]; w, d = np.hypot(*u.T), np.hypot(*v.T); ang = np.arctan2(u[:, 1], u[:, 0]) % math.pi; mid = ec.mean(1)
full = np.clip(area / np.maximum(w * d, 1), .3, 1) ** .5; w, d = np.maximum(w * full, 4), np.maximum(d * full, 4)      # the box keeps the real floor area
# floors: known, or estimated from the size of the building
z = rng.random(len(bg)); est = np.where(area < 90, 1 + 2 * z, np.where(area < 220, 2 + 3 * z, np.where(area < 700, 3 + 3.2 * z + (z > .93) * 5, np.where(area < 2500, 2.5 + 4 * z + (z > .9) * 6, 2 + 2 * z))))
est = np.where(near > 6000, est * .85, est); est = np.where(np.isin(cls, ['industrial', 'warehouse', 'hangar', 'factory']), 2.6, est); floors = np.where(np.isfinite(fl), fl, est); h = np.where(np.isfinite(ht), ht, floors * 3.2 + .8); h = np.clip(h, 3, 120)

W, R = [load(f) for f in ('water.pq', 'road.pq')]; seas = [g for g in W[1] if g.geom_type in ('Polygon', 'MultiPolygon') and shapely.area(g) > 9000]
use, ug = load('use.pq'); uc = np.array([x or '' for x in use['class'].to_pylist()]); us = np.array([x or '' for x in use['subtype'].to_pylist()])
rc = np.array([x or '' for x in R[0]['class'].to_pylist()]); rs = np.array([x or '' for x in R[0]['subtype'].to_pylist()])
green = np.isin(us, ['park', 'golf', 'horticulture', 'recreation', 'protected', 'cemetery']) | np.isin(uc, ['park', 'garden', 'pitch', 'stadium', 'zoo', 'forest', 'grass', 'golf_course', 'theme_park']); works = np.isin(uc, ['industrial', 'railway', 'port', 'quarry', 'airfield', 'aerodrome'])

def shore(sheet, reach):
    land = sheet.water(seas); px = 1 / sheet.k; a, e = distance(~land, px), distance(land, px); s = np.where(land, a - px / 2, -(e - px / 2)); return land, Image.fromarray((128 + np.clip(s / reach, -1, 1) * 127).astype('uint8'))
def ground(sheet, detail):
    """colour of the land: parks, works, streets, and the shadows of the buildings"""
    S = 2 if detail else 1; im = Image.new('RGB', sheet.size, '#fbfdfe'); dr = ImageDraw.Draw(im)
    for g in ug[works]: sheet.fill(dr, g, '#eef4f7')
    for g in ug[green]: sheet.fill(dr, g, '#e2f4e8')
    if not detail:                                                  # the whole city: built-up land is a little darker
        m = Image.new('L', sheet.size, 0); q = ImageDraw.Draw(m)
        for g in bg: sheet.fill(q, g, 255)
        m = m.filter(ImageFilter.GaussianBlur(2.2)); im = Image.composite(Image.new('RGB', sheet.size, '#d3e3ea'), im, m.point(lambda v: v * .75))
    dr = ImageDraw.Draw(im); wide = {'residential': 6, 'living_street': 5, 'unclassified': 6, 'service': 4, 'tertiary': 11, 'secondary': 15, 'primary': 20, 'trunk': 24, 'motorway': 24}
    sel = [(g, wide[k]) for g, k in zip(R[1], rc) if k in wide and (detail or k not in ('service', 'living_street')) and g.intersects(sheet.box)]
    for tone, extra in (('#dfe9ee', 0),) if detail else (('#d5e3ea', 0),):
        for g, k in sel:
            for q in shapely.get_parts(g): dr.line(sheet.pts(shapely.get_coordinates(q)), fill=tone, width=max(1, round((k + extra) * sheet.k)), joint='curve')
    if detail:
        m = Image.new('L', sheet.size, 0); q = ImageDraw.Draw(m)
        for i in np.nonzero(shapely.intersects(bg, sheet.box))[0]:
            for t in (0, .33, .66, 1): sheet.fill(q, bg[i], 255, h[i] * .6 * t, h[i] * .4 * t)
        im = Image.composite(Image.new('RGB', sheet.size, '#a9c3cf'), im, m.filter(ImageFilter.GaussianBlur(.8)).point(lambda v: v * .62))
    return im

NX, NY = 289, 249; E = elevation(NX * 4, NY * 4); E = E.reshape(NY, 4, NX, 4).mean((1, 3))
for _ in range(2): P = np.pad(E, 1, 'edge'); E = (P[1:-1, 1:-1] * 2 + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 6
E = np.clip(E - 9, 0, 560) * np.clip((E - 9) / 26, 0, 1)
all_ = Sheet(-KX, -KY, KX, KY, 2304); core = Sheet(CORE[0] - CORE[2], CORE[1] - CORE[2], CORE[0] + CORE[2], CORE[1] + CORE[2], 2048)
land, s1 = shore(Sheet(-KX, -KY, KX, KY, 2304), 700); _, s2 = shore(Sheet(CORE[0] - CORE[2], CORE[1] - CORE[2], CORE[0] + CORE[2], CORE[1] + CORE[2], 1024), 240)
low = np.asarray(Image.fromarray((land * 255).astype('uint8')).resize((NX, NY), Image.BOX)) / 255; E = E * np.clip(low * 1.6 - .6, 0, 1)
pics = {'shore': webp(s1.convert('L'), 82), 'shoreCore': webp(s2.convert('L'), 82), 'land': webp(ground(all_, False), 74), 'landCore': webp(ground(core, True), 74)}

def b64(a): return base64.b64encode(a.tobytes()).decode()
def lines(kinds, tol, sub='road'):
    """polylines as pairs of 16-bit points; streets with the same name and class are joined first, so that light can travel along them"""
    g = shapely.line_merge(shapely.union_all(shapely.intersection(R[1][np.isin(rc, kinds) if sub == 'road' else rs == 'rail'], shapely.box(-KX, -KY, KX, KY)))); out = []; n = 0
    for q in shapely.get_parts(g):
        q = shapely.simplify(q, tol)
        if q.length < 40: continue
        p = shapely.get_coordinates(q); out.append(np.r_[[[65535, 0]], np.c_[(p[:, 0] + KX) / (2 * KX) * 65000, (p[:, 1] + KY) / (2 * KY) * 65000]]); n += len(p)
    print(kinds, len(out), n); return b64(np.concatenate(out).round().astype('<u2'))
roads = {'main': lines(['motorway', 'trunk', 'primary'], 5), 'second': lines(['secondary', 'tertiary'], 7), 'rail': lines([], 8, 'rail')}

big = np.sqrt(area) * np.where(near < 3300, 6, 1) * np.where(near < 2200, 4, 1) + rng.random(len(bg)) * 6; order = np.argsort(-big); FIRST = 42000
f = lambda v, m: np.clip(np.sqrt(v / m) * 255, 1, 255)
rec = np.zeros(len(bg), dtype=[('x', '<u2'), ('y', '<u2'), ('w', 'u1'), ('d', 'u1'), ('a', 'u1'), ('h', 'u1')])
rec['x'] = (mid[:, 0] + KX) / (2 * KX) * 65000; rec['y'] = (mid[:, 1] + KY) / (2 * KY) * 65000; rec['w'], rec['d'], rec['a'], rec['h'] = f(w, 400), f(d, 400), ang / math.pi * 255, f(h, 130)
rec = rec[order]; first, rest = rec[:FIRST], rec[FIRST:]
data = {'kx': KX, 'ky': KY, 'core': CORE, 'nx': NX, 'ny': NY, 'elev': b64((np.sqrt(E / 560) * 255).round().astype('u1')), 'pics': pics, 'roads': roads, 'homes': b64(first)}
open(f'{OUT}/vizag-1.js', 'w').write('/* Visakhapatnam. © OpenStreetMap contributors, Overture Maps Foundation. Made by tools/vizag.py */\nwindow.VIZAG=' + json.dumps(data, separators=(',', ':')))
open(f'{OUT}/vizag-2.js', 'w').write('/* Visakhapatnam, all other buildings. © OpenStreetMap contributors, Overture Maps Foundation. Made by tools/vizag.py */\nwindow.VIZAG2="' + b64(rest) + '"')
print({k: len(x) // 1024 for k, x in {**pics, **roads, 'homes': data['homes'], 'rest': b64(rest)}.items()}, 'h pct', np.percentile(h, [10, 50, 90, 99]))
