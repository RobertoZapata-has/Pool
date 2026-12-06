import json, math, random
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

src = open('gen2.py').read()
partA = src[:src.index('# ---------- validation ----------')]
partB = src[src.index('# ---------- validation ----------'):src.index('SHOTS = dict(')]
ns = {}
exec(partA, ns)
CH, T, table, arc, rect, circle, R, PR = ns['CH'], ns['T'], ns['table'], ns['arc'], ns['rect'], ns['circle'], ns['R'], ns['PR']

for c in CH:
    c['intro'] = [l.replace('Ganame las tres mesas del bar', 'Ganame las mesas del bar') for l in c['intro']]

DROP = {'bod1', 'diq1', 'zon1', 'aco1'}
T[:] = [t for t in T if t['id'] not in DROP]

def P(poly, tol=0.6):
    """shapely polygon -> list of [x,y] (screen coords)"""
    if poly.geom_type != 'Polygon':
        poly = max(poly.geoms, key=lambda g: g.area)
    poly = poly.simplify(tol)
    c = list(poly.exterior.coords)[:-1]
    return [[round(x, 1), round(y, 1)] for x, y in c]

def snap(outline, guess):
    """nearest point on the outline boundary to a guess"""
    ring = Polygon(outline).exterior
    p = ring.interpolate(ring.project(Point(guess)))
    return [round(p.x, 1), round(p.y, 1)]

def ell(cx, cy, rx, ry, n=64):
    return Polygon([(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)])

NEW = []
def new(ch, **kw):
    kw.setdefault('auto', None)
    NEW.append((ch, kw))

# ---------- Bar ----------
Z = [[70, 90], [530, 90], [530, 300], [330, 700], [530, 700], [530, 910], [70, 910], [70, 700], [270, 300], [70, 300]]
new('bar', id='bar_z', name='La Zeta', tip='Una diagonal que corta la mesa en dos.', outline=Z,
    pockets=[[70, 90], [530, 90], [70, 300], [530, 700], [70, 910], [530, 910]],
    cue=[430, 820], auto=dict(n=5, seed=3))
U = [[70, 90], [230, 90], [230, 600], [370, 600], [370, 90], [530, 90], [530, 910], [70, 910]]
new('bar', id='bar_u', name='La herradura', tip='Dos brazos largos y un fondo ancho.', outline=U,
    pockets=[[70, 90], [230, 90], [370, 90], [530, 90], [70, 910], [300, 910], [530, 910]],
    cue=[300, 790], auto=dict(n=5, seed=4))

# ---------- Bodega ----------
ton = P(ell(300, 500, 230, 410))
new('bodega', id='bod_tonel', name='El tonel', tip='Mesa ovalada con tres barricas.', outline=ton,
    pockets=[snap(ton, p) for p in [(300, 90), (300, 910), (90, 280), (510, 280), (90, 720), (510, 720)]],
    bumpers=[[300, 330, 40, 'barrica'], [300, 670, 40, 'barrica']],
    cue=[300, 820], auto=dict(n=5, seed=5))
dama = unary_union([Point(300, 650).buffer(225, 48), box(240, 100, 360, 470)])
dama = P(dama)
new('bodega', id='bod_dama', name='La damajuana', tip='Panza redonda y pico finito.', outline=dama,
    pockets=[[240, 100], [360, 100], snap(dama, (75, 650)), snap(dama, (525, 650)), snap(dama, (300, 880)), snap(dama, (140, 810)), snap(dama, (460, 810))],
    bumpers=[[300, 640, 40, 'barrica']],
    cue=[300, 800], auto=dict(n=5, seed=6))
saca = LineString([(190, 150), (410, 330), (190, 510), (410, 690), (210, 860)]).buffer(105, cap_style=2, join_style=2, mitre_limit=2.5)
saca = P(saca.intersection(box(65, 85, 535, 920)))
new('bodega', id='bod_saca', name='El sacacorchos', tip='Un pasillo en zigzag de punta a punta.', outline=saca,
    pockets=None, cue=[220, 820], auto=dict(n=5, seed=7))

# ---------- Dique ----------
d, Rk = 272, 492
lens = Point(572, 500).buffer(Rk, 128).intersection(Point(28, 500).buffer(Rk, 128))
lens = P(lens)
new('dique', id='diq_kayak', name='El kayak', tip='Forma de kayak, con agua en el medio.', outline=lens,
    pockets=[snap(lens, p) for p in [(300, 92), (300, 908), (80, 500), (520, 500), (115, 290), (485, 710)]],
    zones=[dict(kind='agua', poly=rect(60, 440, 540, 560))],
    cue=[300, 800], auto=dict(n=5, seed=8))
ola = []
for i in range(41):
    y = 90 + i * 820 / 40; ola.append([round(492 - 38 * math.sin((y - 90) / 820 * 4 * math.pi), 1), round(y, 1)])
for i in range(41):
    y = 910 - i * 820 / 40; ola.append([round(108 + 38 * math.sin((y - 90) / 820 * 4 * math.pi), 1), round(y, 1)])
new('dique', id='diq_ola', name='La ola', tip='Bandas onduladas y charcos en los huecos.', outline=ola,
    pockets=[[snap(ola, p)[0], snap(ola, p)[1]] for p in [(530, 92), (70, 92), (530, 908), (70, 908), (110, 295), (490, 705)]],
    zones=[dict(kind='agua', poly=P(Point(400, 295).buffer(80, 32))), dict(kind='agua', poly=P(Point(200, 705).buffer(80, 32)))],
    cue=[300, 840], auto=dict(n=6, seed=9))
reloj = [[70, 90], [530, 90], [350, 500], [530, 910], [70, 910], [250, 500]]
new('dique', id='diq_reloj', name='El reloj de arena', tip='El cuello está mojado: pasá con fuerza.', outline=reloj,
    pockets=[[70, 90], [300, 90], [530, 90], [70, 910], [300, 910], [530, 910]],
    zones=[dict(kind='agua', poly=rect(60, 410, 540, 590))],
    cue=[300, 830], auto=dict(n=5, seed=10))

# ---------- Zonda ----------
para = [[170, 90], [530, 90], [430, 910], [70, 910]]
new('zonda', id='zon_rafaga', name='Ráfaga', tip='Mesa torcida y viento hacia la derecha.', outline=para,
    pockets=[[170, 90], [530, 90], [430, 910], [70, 910], [120, 500], [480, 500]],
    wind=dict(ang=0, base=55, gust=0.4, swing=0),
    cue=[260, 800], auto=dict(n=4, seed=11))
L_ = [(70, 90), (180, 250), (100, 420), (210, 600), (120, 760), (200, 910)]
R_ = [(530, 90), (420, 260), (500, 430), (390, 610), (480, 770), (400, 910)]
queb = [list(p) for p in L_[::-1]][::-1]
queb = [list(p) for p in [L_[0]] + [R_[0]] + R_[1:] + [L_[-1]] + L_[1:-1][::-1]]
new('zonda', id='zon_quebrada', name='La quebrada', tip='Paredes de roca y viento que va y viene.', outline=queb,
    pockets=[[70, 90], [530, 90], [400, 910], [200, 910], [100, 420], [500, 430], [120, 760], [480, 770]],
    bumpers=[[300, 330, 30, 'jarilla']],
    wind=dict(ang=0, base=60, gust=0.5, swing=30),
    cue=[300, 830], auto=dict(n=5, seed=12))
duna = ell(250, 500, 290, 415).difference(ell(40, 500, 190, 330)).intersection(box(70, 85, 535, 915))
duna = P(duna)
new('zonda', id='zon_duna', name='La duna', tip='Media luna de arena con el viento en contra.', outline=duna,
    pockets=[snap(duna, p) for p in [(250, 85), (250, 915), (540, 280), (540, 720), (232, 500)]], bumpers=[[300, 500, 30, 'jarilla']],
    wind=dict(ang=180, base=50, gust=0.5, swing=0),
    cue=[400, 760], auto=dict(n=5, seed=13))

# ---------- Aconcagua ----------
carpa = [[300, 90], [530, 330], [530, 910], [70, 910], [70, 330]]
new('aconcagua', id='aco_carpa', name='La carpa', tip='La pendiente tira todo hacia abajo.', outline=carpa,
    pockets=[[300, 90], [530, 330], [70, 330], [530, 910], [70, 910], [530, 620], [70, 620]],
    wind=dict(ang=90, base=45, gust=0, swing=0, slope=True),
    cue=[300, 790], auto=dict(n=5, seed=14))
kite = [[110, 90], [530, 180], [470, 910], [70, 780]]
new('aconcagua', id='aco_grieta', name='La grieta', tip='Una grieta de hielo cruza la mesa.', outline=kite,
    pockets=[[110, 90], [530, 180], [470, 910], [70, 780], [90, 435], [500, 545]],
    obstacles=[P(LineString([(170, 580), (410, 400)]).buffer(16, cap_style=1, join_style=1, resolution=6))],
    zones=[dict(kind='hielo', poly=P(LineString([(130, 620), (450, 370)]).buffer(70, cap_style=2)))],
    wind=dict(ang=90, base=35, gust=0, swing=0, slope=True),
    cue=[300, 800], auto=dict(n=5, seed=27))
refu = [[300, 90], [530, 520], [530, 910], [400, 910], [400, 680], [300, 500], [200, 680], [200, 910], [70, 910], [70, 520]]
new('aconcagua', id='aco_refugio', name='El refugio', tip='Techo en punta y dos patas en bajada.', outline=refu,
    pockets=[[300, 90], [530, 520], [70, 520], [530, 910], [400, 910], [200, 910], [70, 910]],
    bumpers=[[300, 330, 30, 'roca']],
    wind=dict(ang=90, base=40, gust=0, swing=0, slope=True),
    cue=[300, 420], auto=dict(n=5, seed=16))

# ---------- Vendimia ----------
gui = unary_union([Point(300, 700).buffer(205, 48), Point(300, 420).buffer(150, 48), box(215, 430, 385, 690), box(262, 95, 338, 300)])
gui = P(gui)
new('vendimia', id='ven_guitarra', name='La guitarra', tip='Del mango hasta la caja, con la boca en el medio.', outline=gui,
    pockets=[[262, 95], [338, 95], snap(gui, (95, 700)), snap(gui, (505, 700)), snap(gui, (300, 905)), snap(gui, (152, 420)), snap(gui, (448, 420))],
    bumpers=[[300, 560, 36, 'hongo']],
    cue=[300, 820], auto=dict(n=6, seed=17))
cor = [[90, 910], [90, 330], [150, 170], [225, 370], [300, 110], [375, 370], [450, 170], [510, 330], [510, 910]]
new('vendimia', id='ven_corona', name='La corona', tip='Tres puntas para coronarte.', outline=cor,
    pockets=[[150, 170], [300, 110], [450, 170], [90, 330], [510, 330], [90, 910], [510, 910]],
    bumpers=[[200, 620, 22, 'uva'], [400, 620, 22, 'uva']],
    cue=[300, 830], auto=dict(n=6, seed=18))

# ---------- assemble in order ----------
ORDER = dict(
    bar=['bar1', 'bar2', 'bar_z', 'bar_u', 'bar3'],
    bodega=['bod_tonel', 'bod2', 'bod_dama', 'bod_saca', 'bod3'],
    dique=['diq_kayak', 'diq2', 'diq_ola', 'diq_reloj', 'diq3'],
    zonda=['zon_rafaga', 'zon2', 'zon_quebrada', 'zon_duna', 'zon3'],
    aconcagua=['aco_carpa', 'aco2', 'aco_grieta', 'aco_refugio', 'aco3'],
    vendimia=['ven1', 'ven2', 'ven_guitarra', 'ven_corona', 'ven3'])

pip, free = None, None
exec(partB.split('for t in T:')[0], ns)  # defines pip, segd, free
pip, free = ns['pip'], ns['free']

def convex_pockets(outline, maxn=7, spacing=150):
    n = len(outline); cand = []
    poly = Polygon(outline); sgn = 1 if poly.exterior.is_ccw else -1
    for i in range(n):
        a = outline[i - 1]; b = outline[i]; c = outline[(i + 1) % n]
        v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
        cr = v1[0] * v2[1] - v1[1] * v2[0]
        ang = abs(math.degrees(math.atan2(cr, v1[0] * v2[0] + v1[1] * v2[1])))
        convex = (cr * sgn) > 0
        if convex and ang > 25: cand.append((ang, b))
    cand.sort(key=lambda x: -x[0]); out = []
    for ang, b in cand:
        if all(math.hypot(b[0] - o[0], b[1] - o[1]) > spacing for o in out): out.append(b)
        if len(out) >= maxn: break
    return out

for ch, kw in NEW:
    auto = kw.pop('auto')
    if kw.get('pockets') is None:
        kw['pockets'] = convex_pockets(kw['outline'])
    kw['shots'] = 9; kw['balls'] = []
    # clip zones to the table
    tp = Polygon(kw['outline'])
    for z in kw.get('zones', []):
        z['poly'] = P(Polygon(z['poly']).intersection(tp))
    table(ch, **kw)
    t = T[-1]
    rng = random.Random(auto['seed']); balls = []
    xs = [p[0] for p in t['outline']]; ys = [p[1] for p in t['outline']]
    for _ in range(20000):
        if len(balls) >= auto['n']: break
        x = rng.uniform(min(xs), max(xs)); y = rng.uniform(min(ys), max(ys))
        if not free(t, x, y, 6): continue
        if any(math.hypot(x - p[0], y - p[1]) < 70 for p in t['pockets']): continue
        if any(math.hypot(x - b[0], y - b[1]) < 70 for b in balls): continue
        if math.hypot(x - t['cue'][0], y - t['cue'][1]) < 110: continue
        balls.append([round(x), round(y)])
    t['balls'] = balls
    if len(balls) < auto['n']: print('WARN few balls', t['id'], len(balls))

byid = {t['id']: t for t in T}
T[:] = [byid[i] for c in CH for i in ORDER[c['id']]]
for t in T:
    t['boss'] = (ORDER[t['ch']][-1] == t['id'])
    if not t['boss']: t.pop('boss', None)

exec(partB, ns | {'T': T})
SH = json.load(open('shots.json')) if __import__('os').path.exists('shots.json') else {}
for t in T:
    if t['id'] in SH: t['shots'] = SH[t['id']]
json.dump(dict(chapters=CH, tables=T), open('game.json', 'w'), ensure_ascii=False)

# geometry for Blender
def B(p): return ((p[0] - 300) / 100.0, (500 - p[1]) / 100.0)
from shapely.geometry.polygon import orient
def coords(poly):
    poly = orient(poly.simplify(0.002), 1.0)
    return [[round(x, 4), round(y, 4)] for x, y in list(poly.exterior.coords)[:-1]]
for t in T:
    Pp = Polygon([B(p) for p in t['outline']])
    assert Pp.is_valid, t['id']
    g = dict(felt=coords(Pp.buffer(0.08, join_style=2, mitre_limit=3)), outline=coords(Pp),
             c_out=coords(Pp.buffer(0.13, join_style=2, mitre_limit=3)), w_out=coords(Pp.buffer(0.5, join_style=2, mitre_limit=3)),
             mid=coords(Pp.buffer(0.32, join_style=2, mitre_limit=3)), deck=coords(Pp.buffer(0.95, join_style=2, mitre_limit=3)), obs=[])
    for o in t['obstacles']:
        O = Polygon([B(p) for p in o]); g['obs'].append([coords(O), coords(O.buffer(-0.09, join_style=2))])
    t['geo'] = g
json.dump(dict(chapters=CH, tables=T), open('game_blender.json', 'w'), ensure_ascii=False)
print('tables', len(T), [t['id'] for t in T])
