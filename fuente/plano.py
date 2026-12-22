"""Genera basemap.js (el plano dibujado del artefacto) a partir del callejero oficial.

Datos: calles_once.json, recorte del callejero del GCBA (Buenos Aires Data, «Calles»,
CC BY 2.5 AR), tomado de github.com/annatchijova/perimetro-reproducible.
Uso: python3 plano.py   (necesita shapely)
"""
import json, math, pathlib
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union, polygonize, linemerge

HERE = pathlib.Path(__file__).resolve().parent
L0, L1, T0, T1 = -58.4165, -58.3890, -34.5950, -34.6175
K, KY = 82300, 100000
W, H = round((L1 - L0) * K), round((T0 - T1) * KY)
X = lambda l: (l - L0) * K
Y = lambda l: (T0 - l) * KY
f = lambda v: f'{v:.0f}'

NOM = {
 'AV. CORRIENTES': 'Av. Corrientes', 'AV. CORDOBA': 'Av. Córdoba', 'AV. RIVADAVIA': 'Av. Rivadavia',
 'AV. PUEYRREDON': 'Av. Pueyrredón', 'AV. CALLAO': 'Av. Callao', 'AV. HIPOLITO YRIGOYEN': 'Av. H. Yrigoyen',
 'HIPOLITO YRIGOYEN': 'H. Yrigoyen', 'AV. JUJUY': 'Av. Jujuy', 'AV. ENTRE RIOS': 'Av. Entre Ríos',
 'AV.BELGRANO': 'Av. Belgrano', 'AV.DIAZ VELEZ': 'Av. Díaz Vélez', 'AV. SANTA FE': 'Av. Santa Fe',
 'TTE.GENERAL JUAN DOMINGO PERON': 'Perón', 'PRES.JOSE E. URIBURU': 'Uriburu', 'BARTOLOME MITRE': 'Bartolomé Mitre',
 'VALENTIN GOMEZ': 'Valentín Gómez', 'TUCUMAN': 'Tucumán', 'AZCUENAGA': 'Azcuénaga', 'JUNIN': 'Junín',
 'DR. TOMAS MANUEL DE ANCHORENA': 'Anchorena', 'AGUERO': 'Agüero', 'JEAN JAURES': 'Jean Jaurès',
 'REP. BOLIVARIANA DE VENEZUELA': 'Venezuela', 'GRAL. URQUIZA': 'Urquiza', 'SANCHEZ DE LORIA': 'Sánchez de Loria',
 'SANCHEZ DE BUSTAMANTE': 'Sánchez de Bustamante', 'MARCELO T.DE ALVEAR': 'M. T. de Alvear',
 'RODRIGUEZ PEÑA': 'Rodríguez Peña', 'DEAN FUNES': 'Deán Funes', 'ENRIQUE SANTOS DISCEPOLO': 'E. S. Discépolo',
 'GENERAL LUCIO NORBERTO MANSILLA': 'Mansilla', 'DR.NORBERTO QUIRNO COSTA': 'Quirno Costa', 'MEXICO': 'México',
 'RINCON': 'Rincón', 'SOLIS': 'Solís', 'SARANDI': 'Sarandí', 'ADOLFO ALSINA': 'Alsina', 'LUIS DELLEPIANE': 'Dellepiane',
 'JOSE A. CABRERA': 'Cabrera', 'CARLOS AMBROSIO COLOMBO': 'Colombo', 'ARTURO CAPDEVILA': 'Capdevila',
 '10 DE DICIEMBRE DE 1983': '10 de Diciembre',
}
def nombre(n):
    if n in NOM: return NOM[n]
    t = n.title()
    for a, b in ((' De ', ' de '), (' Del ', ' del '), (' Los ', ' los '), (' La ', ' la ')): t = t.replace(a, b)
    return t
AV = lambda n: n.startswith('AV') or n == 'HIPOLITO YRIGOYEN'
# calles que cruzan Once: llevan nombre más grande y más repeticiones
CENTRO = {'AV. CORRIENTES', 'AV. RIVADAVIA', 'AV. PUEYRREDON', 'AV. CORDOBA', 'AV. CALLAO', 'AV. HIPOLITO YRIGOYEN'}

S = json.load(open(HERE / 'calles_once.json', encoding='utf-8'))
frame = box(-60, -60, W + 60, H + 60)
lines = []
for n, pts in S:
    g = LineString([(X(x), Y(y)) for x, y in pts]).intersection(frame)
    if not g.is_empty: lines.append((n, g))

def lm_(g):
    u=unary_union(g) if isinstance(g,list) else g
    return linemerge(u) if u.geom_type=='MultiLineString' else u
def parts(g):
    return [g] if g.geom_type == 'LineString' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'LineString']

# ---------- manzanas ----------
net = unary_union([g for _, g in lines] + [frame.exterior])
blocks = [p for p in polygonize(net) if p.area > 400]
def path(poly):
    if poly.is_empty: return ''
    ps = [poly] if poly.geom_type == 'Polygon' else list(poly.geoms)
    out = ''
    for p in ps:
        c = list(p.exterior.coords)
        out += 'M' + ' '.join(f'{f(x)} {f(y)}' for x, y in c[:-1]) + 'Z'
    return out
def lpath(g):
    return ''.join('M' + ' '.join(f'{f(x)} {f(y)}' for x, y in p.simplify(0.6).coords) for p in parts(g))
def blk_at(la, lo):
    pt = Point(X(lo), Y(la))
    for b in blocks:
        if b.contains(pt): return b
    return None

SPECIAL = {  # manzanas con uso propio: clase y punto dentro
 'plaza': [(-34.60967, -58.40738), (-34.61130, -58.39806)],
 'stn': [(-34.60838, -58.40701)],
 'bld': [(-34.60388, -58.41099), (-34.59840, -58.39984), (-34.59987, -58.39766)],
}
special = {k: [blk_at(*p) for p in v] for k, v in SPECIAL.items()}
used = {id(b) for v in special.values() for b in v if b is not None}
shrink = lambda b: b.buffer(-6.5, join_style=2).buffer(2.5, join_style=1, quad_segs=2).simplify(0.6)
bk = ''.join(path(shrink(b)) for b in blocks if id(b) not in used)

base = f'<rect width="{W}" height="{H}" class="st"/><path class="bk" d="{bk}"/>'
for k, cls in (('bld', 'bld'), ('stn', 'stn'), ('plaza', 'plaza')):
    for b in special[k]:
        if b is not None: base += f'<path class="{cls}" d="{path(shrink(b))}"/>'
# avenidas: más anchas, tapan el borde de las manzanas
avs = ''.join(lpath(g) for n, g in lines if AV(n))
base += f'<path class="av" d="{avs}" fill="none" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>'

# árboles en las plazas
import random
random.seed(7)
for b in special['plaza']:
    if b is None: continue
    inner = b.buffer(-18); x0, y0, x1, y1 = inner.bounds; n = 0; tries = 0
    while n < int(inner.area / 1500) and tries < 400:
        tries += 1
        p = Point(random.uniform(x0, x1), random.uniform(y0, y1))
        if inner.contains(p): base += f'<circle class="tree" cx="{f(p.x)}" cy="{f(p.y)}" r="{random.choice((6,7,8,9,10))}"/>'; n += 1

# vías del tren Sarmiento dentro de la estación
st = special['stn'][0]
if st is not None:
    x0, y0, x1, y1 = st.buffer(-14).bounds
    for i in range(4):
        yy = y0 + 10 + i * (y1 - y0 - 20) / 3
        base += f'<line class="rail" x1="{f(x0)}" y1="{f(yy)}" x2="{f(x1 - 80)}" y2="{f(yy)}"/>'

# ---------- subte (punteado sobre la avenida) ----------
def sub(color, name, lo0, lo1, la0=None, la1=None):
    segs = []
    for n, g in lines:
        if n != name: continue
        for p in parts(g):
            segs.append(p)
    m = lm_(segs)
    if la0 is None:
        clip = box(X(lo0), -100, X(lo1), H + 100)
    else:
        clip = box(-100, Y(la0), W + 100, Y(la1))
    g = m.intersection(clip)
    return f'<path d="{lpath(g)}" fill="none" stroke="{color}" stroke-width="6" stroke-dasharray="16 8" opacity=".9"/>'
base += sub('#18a5d6', 'AV. RIVADAVIA', L0, L1)
base += sub('#e03a3e', 'AV. CORRIENTES', L0, L1)
base += sub('#f2c200', 'AV. PUEYRREDON', 0, 0, T0, T1)

# ---------- nombres de calles ----------
def ang(a):
    a = math.degrees(a)
    while a > 90: a -= 180
    while a <= -90: a += 180
    return a
labels = ''; placed = []
names = {}
for n, g in lines: names.setdefault(n, []).extend(parts(g))
order = sorted(names, key=lambda n: (not AV(n), n))
for n in order:
    m = lm_(names[n])
    for p in parts(m):
        L = p.length
        if L < 110: continue
        step = 420 if n in CENTRO else 520
        d = min(160, L / 2)
        while d < L - 40:
            a, b = p.interpolate(max(0, d - 25)), p.interpolate(min(L, d + 25))
            c = p.interpolate(d)
            if 90 < c.x < W - 90 and 40 < c.y < H - 40 and all(math.hypot(c.x - x, c.y - y) > 150 for x, y in placed):
                r = ang(math.atan2(b.y - a.y, b.x - a.x))
                cls = 'sn av' if AV(n) else 'sn'
                labels += f'<text class="{cls}" transform="translate({f(c.x)} {f(c.y)}) rotate({r:.0f})" dy="4" text-anchor="middle">{nombre(n)}</text>'
                placed.append((c.x, c.y))
            d += step
base += labels

# ---------- lugares de referencia ----------
def lm(txt, la, lo, cls='lm', dy=0):
    return f'<text class="{cls}" x="{f(X(lo))}" y="{f(Y(la) + dy)}" text-anchor="middle">{txt}</text>'
base += lm('PLAZA MISERERE', -34.60967, -58.40738, dy=7)
base += lm('PLAZA 1.° DE MAYO', -34.61130, -58.39806, dy=6)
if st is not None:
    cx, cy = st.centroid.x, st.centroid.y
    base += f'<rect x="{f(cx + 10)}" y="{f(cy - 26)}" width="104" height="52" rx="3" fill="#222"/><text class="stt" x="{f(cx + 62)}" y="{f(cy - 4)}" text-anchor="middle">ESTACIÓN</text><text class="stt" x="{f(cx + 62)}" y="{f(cy + 15)}" text-anchor="middle">ONCE</text>'
base += lm('ABASTO', -34.60388, -58.41099, 'lb', 6)
base += lm('HOSPITAL', -34.59835, -58.39984, 'lb', -2) + lm('DE CLÍNICAS', -34.59835, -58.39984, 'lb', 16)
base += lm('FAC. DE', -34.59987, -58.39766, 'lb', -2) + lm('ECONÓMICAS', -34.59987, -58.39766, 'lb', 16)

# puntos con nombre (cuadradito + texto)
POIS = [('AMIA', -34.60184, -58.39966, 'e'), ('Iglesia de Balvanera', -34.60835, -58.40073, 'e'), ('Templo Paso', -34.60418, -58.40329, 'e')]
SUBS = [('A', 'Plaza Miserere', '#18a5d6', -34.60971, -58.40635, 's'), ('A', 'Alberti', '#18a5d6', -34.60992, -58.40098, 's'),
        ('A', 'Pasco', '#18a5d6', -34.60955, -58.39838, 's'), ('B', 'Pasteur-AMIA', '#e03a3e', -34.60454, -58.39958, 'n'),
        ('B', 'Pueyrredón', '#e03a3e', -34.60455, -58.40543, 'n'), ('B', 'Carlos Gardel', '#e03a3e', -34.60415, -58.41157, 's'),
        ('H', 'Córdoba', '#f2c200', -34.59874, -58.40396, 'w'), ('H', 'Corrientes', '#f2c200', -34.60469, -58.40569, 'w'),
        ('H', 'Once', '#f2c200', -34.60905, -58.40605, 'w'), ('H', 'Venezuela', '#f2c200', -34.61552, -58.40467, 'w')]
marks = ''
for L, n, c, la, lo, side in SUBS:
    x, y = X(lo), Y(la)
    if not (0 < x < W and 0 < y < H): continue
    dk = c == '#f2c200'
    lx = x - 20 if side == 'w' else x; ly = y - 22 if side == 'n' else y + 32 if side == 's' else y + 5
    an = 'end' if side == 'w' else 'middle'
    marks += f'<g class="ref"><circle cx="{f(x)}" cy="{f(y)}" r="12" fill="{c}" stroke="#111" stroke-width="3"/><text x="{f(x)}" y="{f(y + 5)}" text-anchor="middle" class="sl" fill="{"#111" if dk else "#fff"}">{L}</text><text class="rn" x="{f(lx)}" y="{f(ly)}" text-anchor="{an}">{n}</text></g>'
for n, la, lo, side in POIS:
    x, y = X(lo), Y(la)
    marks += f'<g class="ref"><rect x="{f(x - 7)}" y="{f(y - 7)}" width="14" height="14" fill="#fff" stroke="#111" stroke-width="3"/><text class="rn" x="{f(x + 13)}" y="{f(y + 5)}">{n}</text></g>'
base += f'<g id="refs">{marks}</g>'
base += f'<text class="cr" x="{W - 10}" y="{H - 10}" text-anchor="end">Calles: GCBA, Buenos Aires Data (CC BY 2.5 AR)</text>'

js = ('const BM=(()=>{\n'
      f' const L0={L0},T0={T0},K={K},KY={KY},W={W},H={H},X=l=>(l-L0)*K,Y=l=>(T0-l)*KY;\n'
      f' const base={json.dumps(base, ensure_ascii=False)};\n'
      ' return{W,H,X,Y,base};\n})();\n')
(HERE / 'basemap.js').write_text(js, encoding='utf-8')
print('basemap.js', len(js), 'bytes ·', len(blocks), 'manzanas ·', len(placed), 'nombres')
