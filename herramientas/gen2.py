import json, math

R = 14; PR = 25

def arc(cx, cy, rx, ry, a0, a1, n, skip_ends=False):
    pts = []
    rng = range(1, n) if skip_ends else range(n + 1)
    for i in rng:
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append([round(cx + rx * math.cos(a), 1), round(cy + ry * math.sin(a), 1)])
    return pts

def circle(cx, cy, r, n=28):
    return arc(cx, cy, r, r, 0, 360, n)[:-1]

def rect(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]

def rack(cx, cy, n, up=True):
    """triangle rack, apex at (cx,cy) pointing down (towards cue) when up=True"""
    out = []; row = 0
    while len(out) < n:
        for k in range(row + 1):
            if len(out) >= n: break
            x = cx - row * R + k * 2 * R
            y = cy - row * R * 1.75 if up else cy + row * R * 1.75
            out.append([round(x, 1), round(y, 1)])
        row += 1
    return out

CH = []
T = []

def table(ch, **kw):
    kw.setdefault('bumpers', []); kw.setdefault('obstacles', []); kw.setdefault('zones', [])
    kw.setdefault('friction', 1.0); kw.setdefault('wind', None)
    kw['ch'] = ch
    T.append(kw)

# ---------------- Chapter 1: Bar ----------------
CH.append(dict(id='bar', name='El bar de la esquina', place='Ciudad de Mendoza', rival='Don Tito', role='el cantinero',
    felt=[0.03, 0.30, 0.12], env='bar',
    intro=['¿Venís a jugar o a mirar? Acá la mesa es derecha, pero la clientela no.',
           'Ganame las tres mesas del bar y te recomiendo en la bodega.'],
    outro='Tenés buena mano, pibe. Andá a la bodega y decile a Doña Rosa que vas de mi parte.'))
table('bar', id='bar1', name='La de siempre', tip='Mesa derecha. Ideal para agarrarle la mano.', shots=6,
    outline=rect(90, 110, 510, 890),
    pockets=[[90, 110], [510, 110], [90, 500], [510, 500], [90, 890], [510, 890]],
    cue=[300, 760], balls=rack(300, 330, 3))
table('bar', id='bar2', name='La Ele', tip='Ojo con la esquina de adentro.', shots=9,
    outline=[[70, 90], [530, 90], [530, 520], [330, 520], [330, 910], [70, 910]],
    pockets=[[70, 90], [530, 90], [530, 520], [330, 910], [70, 910], [70, 500]],
    cue=[200, 790], balls=rack(300, 300, 6))
table('bar', id='bar3', name='La Te', tip='El desafío de Don Tito.', shots=8, boss=True,
    outline=[[70, 90], [530, 90], [530, 380], [390, 380], [390, 910], [210, 910], [210, 380], [70, 380]],
    pockets=[[70, 90], [300, 90], [530, 90], [70, 380], [530, 380], [210, 910], [390, 910]],
    bumpers=[[300, 235, 34, 'hongo']],
    cue=[300, 800], balls=[[140, 235], [460, 235], [300, 140], [300, 520], [250, 640], [350, 640]])

# ---------------- Chapter 2: Bodega ----------------
CH.append(dict(id='bodega', name='La bodega', place='Luján de Cuyo', rival='Doña Rosa', role='la enóloga',
    felt=[0.34, 0.03, 0.08], env='bodega',
    intro=['Bienvenido a la cava. Las barricas no se mueven, así que acostumbrate a rebotar.',
           'Si me ganás en la copa, te presento a la gente del dique.'],
    outro='Salud, campeón. El dique te espera; llevá abrigo que ahí el paño se moja.'))
table('bodega', id='bod1', name='Entre barricas', tip='Cuatro barricas en el medio del paño.', shots=7,
    outline=rect(80, 100, 520, 900),
    pockets=[[80, 100], [520, 100], [80, 500], [520, 500], [80, 900], [520, 900]],
    bumpers=[[190, 340, 40, 'barrica'], [410, 340, 40, 'barrica'], [190, 660, 40, 'barrica'], [410, 660, 40, 'barrica']],
    cue=[300, 800], balls=[[300, 500], [300, 230], [150, 500], [450, 500], [300, 640]])
table('bodega', id='bod2', name='La botella', tip='El cuello es angosto: entrá derecho.', shots=7,
    outline=[[230, 90], [370, 90], [370, 280], [490, 410], [490, 910], [110, 910], [110, 410], [230, 280]],
    pockets=[[230, 90], [370, 90], [110, 910], [490, 910], [110, 650], [490, 650]],
    bumpers=[[300, 560, 42, 'barrica']],
    cue=[300, 830], balls=[[300, 200], [300, 400], [200, 700], [400, 700], [300, 690]])
bowlR = []
for i in range(13):
    a = math.radians(i * 90 / 12)
    bowlR.append([round(330 + 190 * math.cos(a), 1), round(100 + 420 * math.sin(a), 1)])
# bowlR goes from (520,100) down to (330,520)
right_bowl = bowlR  # rim -> stem
left_bowl = [[600 - x, y] for x, y in reversed(bowlR)]  # stem -> rim on the left
table('bodega', id='bod3', name='La copa', tip='El desafío de Doña Rosa: pasá por el tallo.', shots=8, boss=True,
    outline=[[80, 100], [520, 100]] + right_bowl[1:] + [[330, 760], [490, 760], [490, 910], [110, 910], [110, 760], [270, 760]] + left_bowl[:-1],
    pockets=[[80, 100], [300, 100], [520, 100], [110, 760], [490, 760], [110, 910], [490, 910]],
    cue=[300, 420], balls=[[200, 220], [400, 220], [300, 300], [200, 840], [400, 840]])

# ---------------- Chapter 3: Dique ----------------
CH.append(dict(id='dique', name='El dique', place='Potrerillos', rival='Facu', role='el kayakista',
    felt=[0.05, 0.30, 0.14], env='dique',
    intro=['Acá jugamos arriba del muelle. Donde el paño está mojado, la bola frena en seco.',
           'Medí bien la fuerza o te quedás a mitad de camino.'],
    outro='¡Qué remada! Seguí ruta arriba, pero agarrate: ahí sopla el Zonda.'))
table('dique', id='diq1', name='El muelle', tip='La franja de agua frena todo lo que cruza.', shots=7,
    outline=rect(80, 100, 520, 900),
    pockets=[[80, 100], [520, 100], [80, 500], [520, 500], [80, 900], [520, 900]],
    zones=[dict(kind='agua', poly=rect(80, 430, 520, 570))],
    cue=[300, 780], balls=[[300, 640], [200, 300], [400, 300], [300, 200], [150, 700]])
table('dique', id='diq2', name='Las islas', tip='Dos lagunas con piedras en el medio.', shots=8,
    outline=[[190, 90], [410, 90], [530, 250], [530, 750], [410, 910], [190, 910], [70, 750], [70, 250]],
    pockets=[[190, 90], [410, 90], [530, 250], [530, 750], [410, 910], [190, 910], [70, 750], [70, 250]],
    zones=[dict(kind='agua', poly=circle(300, 320, 105)), dict(kind='agua', poly=circle(300, 680, 105))],
    bumpers=[[300, 320, 34, 'roca'], [300, 680, 34, 'roca']],
    cue=[300, 860], balls=[[150, 500], [450, 500], [300, 500], [160, 230], [440, 230], [300, 150]])
table('dique', id='diq3', name='La represa', tip='El desafío de Facu: un canal seco entre el agua.', shots=8, boss=True,
    outline=[[70, 90], [530, 90], [440, 910], [160, 910]],
    pockets=[[70, 90], [300, 90], [530, 90], [160, 910], [300, 910], [440, 910]],
    zones=[dict(kind='agua', poly=[[118, 520], [262, 520], [262, 910], [160, 910]]),
           dict(kind='agua', poly=[[338, 520], [482, 520], [440, 910], [338, 910]])],
    bumpers=[[160, 300, 32, 'roca'], [440, 300, 32, 'roca']],
    cue=[300, 400], balls=[[300, 180], [200, 200], [400, 200], [300, 700], [200, 620], [400, 620]])

# ---------------- Chapter 4: Zonda ----------------
CH.append(dict(id='zonda', name='Viento Zonda', place='Precordillera', rival='Don Ramón', role='el arriero',
    felt=[0.45, 0.20, 0.06], env='zonda',
    intro=['Cuando sopla el Zonda, hasta las bolas se van para el este.',
           'Apuntá un poco contra el viento, como hacemos con las mulas.'],
    outro='Te la bancaste, che. Si querés más, subí al Aconcagua: allá la mesa está en bajada.'))
table('zonda', id='zon1', name='Ráfaga', tip='El viento empuja hacia la derecha.', shots=6,
    outline=rect(80, 100, 520, 900),
    pockets=[[80, 100], [520, 100], [80, 500], [520, 500], [80, 900], [520, 900]],
    wind=dict(ang=0, base=55, gust=0.4, swing=0),
    cue=[300, 780], balls=[[300, 300], [200, 500], [400, 600], [300, 160]])
table('zonda', id='zon2', name='El rombo', tip='Jarillas en el camino y viento racheado.', shots=7,
    outline=[[300, 90], [530, 500], [300, 910], [70, 500]],
    pockets=[[300, 90], [530, 500], [300, 910], [70, 500], [415, 295], [415, 705], [185, 705], [185, 295]],
    bumpers=[[200, 500, 32, 'jarilla'], [400, 500, 32, 'jarilla']],
    wind=dict(ang=0, base=60, gust=0.6, swing=0),
    cue=[300, 800], balls=[[300, 500], [300, 300], [300, 640], [230, 400], [370, 400]])
table('zonda', id='zon3', name='Tormenta de tierra', tip='El desafío de Don Ramón: el viento cambia de dirección.', shots=8, boss=True,
    outline=[[200, 90], [400, 90], [400, 400], [530, 400], [530, 600], [400, 600], [400, 910], [200, 910], [200, 600], [70, 600], [70, 400], [200, 400]],
    pockets=[[200, 90], [400, 90], [530, 400], [530, 600], [400, 910], [200, 910], [70, 600], [70, 400]],
    obstacles=[[[300, 455], [345, 500], [300, 545], [255, 500]]],
    wind=dict(ang=0, base=65, gust=0.5, swing=55),
    cue=[300, 820], balls=[[300, 660], [120, 500], [480, 500], [300, 300], [300, 180]])

# ---------------- Chapter 5: Aconcagua ----------------
CH.append(dict(id='aconcagua', name='Aconcagua', place='Alta montaña', rival='Vale', role='la andinista',
    felt=[0.20, 0.30, 0.42], env='nieve',
    intro=['A esta altura la mesa está en bajada: todo rueda hacia abajo.',
           'Y donde hay hielo, la bola no frena nunca. Bienvenido al techo de América.'],
    outro='Hiciste cumbre. Ahora bajá, que en la Vendimia te espera el campeón.'))
table('aconcagua', id='aco1', name='Campo base', tip='La pendiente tira todo hacia abajo.', shots=6,
    outline=rect(80, 100, 520, 900),
    pockets=[[80, 100], [520, 100], [80, 500], [520, 500], [80, 900], [520, 900]],
    wind=dict(ang=90, base=45, gust=0, swing=0, slope=True),
    cue=[300, 760], balls=[[300, 300], [180, 220], [420, 220], [300, 500]])
table('aconcagua', id='aco2', name='Glaciar', tip='Paño de hielo: casi no frena.', shots=7,
    outline=[[300, 90], [530, 280], [530, 720], [300, 910], [70, 720], [70, 280]],
    pockets=[[300, 90], [530, 280], [530, 720], [300, 910], [70, 720], [70, 280]],
    zones=[dict(kind='hielo', poly=[[300, 90], [530, 280], [530, 720], [300, 910], [70, 720], [70, 280]])],
    bumpers=[[300, 500, 42, 'roca']],
    cue=[300, 800], balls=[[300, 640], [190, 420], [410, 420], [300, 300], [300, 200]])
table('aconcagua', id='aco3', name='La cumbre', tip='El desafío de Vale: tirá cuesta arriba.', shots=9, boss=True,
    outline=[[300, 90], [380, 240], [440, 200], [530, 520], [530, 910], [70, 910], [70, 600], [160, 320], [220, 380]],
    pockets=[[300, 90], [440, 200], [530, 520], [530, 910], [70, 910], [70, 600], [160, 320]],
    bumpers=[[220, 680, 30, 'roca'], [400, 620, 30, 'roca']],
    wind=dict(ang=90, base=40, gust=0, swing=0, slope=True),
    cue=[300, 830], balls=[[300, 230], [400, 400], [200, 470], [300, 520], [150, 800], [450, 800]])

# ---------------- Chapter 6: Vendimia ----------------
CH.append(dict(id='vendimia', name='La Vendimia', place='Teatro Griego', rival='El Campeón', role='de la Vendimia',
    felt=[0.22, 0.04, 0.34], env='vendimia',
    intro=['Llegaste a la fiesta grande. Nadie me ganó en diez vendimias.',
           'Mesas curvas, racimos y una estrella. Si las limpiás, la corona es tuya.'],
    outro='Me ganaste en mi propia fiesta. ¡Sos el nuevo campeón de la Vendimia!'))
r = 225; dy = 190; wx = math.sqrt(r * r - dy * dy); aw = math.degrees(math.atan2(dy, wx))
top = arc(300, 310, r, r, aw, aw - 360 + (180 - 2 * aw), 40)
bot = arc(300, 690, r, r, 180 + aw, -aw, 40, skip_ends=True)
d45 = r * math.cos(math.radians(45))
table('vendimia', id='ven1', name='El ocho', tip='Bandas curvas y dos hongos que rebotan.', shots=9,
    outline=top + bot,
    pockets=[[300, 85], [300, 915], [round(300 - d45, 1), round(310 - d45, 1)], [round(300 + d45, 1), round(310 - d45, 1)],
             [round(300 - d45, 1), round(690 + d45, 1)], [round(300 + d45, 1), round(690 + d45, 1)]],
    bumpers=[[300, 310, 38, 'hongo'], [300, 690, 38, 'hongo']],
    cue=[250, 810], balls=[[190, 690], [410, 690], [300, 440], [190, 300], [410, 300], [300, 175]])
# Racimo: inverted triangle with scalloped sides
A = (90, 150); Bp = (510, 150); C = (300, 900)
def scallop(p, q, bumps, depth):
    pts = []
    for b in range(bumps):
        for k in range(8):
            t = (b + k / 8) / bumps
            x = p[0] + (q[0] - p[0]) * t; y = p[1] + (q[1] - p[1]) * t
            lt = (k / 8)
            bulge = math.sin(math.pi * lt) * depth
            dx = q[0] - p[0]; dy_ = q[1] - p[1]; L = math.hypot(dx, dy_)
            nx, ny = dy_ / L, -dx / L
            pts.append([round(x + nx * bulge, 1), round(y + ny * bulge, 1)])
    return pts
# polygon order A -> B -> C (screen coords, clockwise visually); outward normal of p->q for this order is (dy,-dx)
rac = scallop(A, Bp, 3, 28) + scallop(Bp, C, 4, 30) + scallop(C, A, 4, 30)
table('vendimia', id='ven2', name='El racimo', tip='Uvas gigantes por todos lados.', shots=8,
    outline=rac,
    pockets=[[90, 150], [510, 150], [300, 900], [230, 150], [370, 150]],
    bumpers=[[220, 330, 24, 'uva'], [380, 330, 24, 'uva'], [300, 470, 24, 'uva'], [300, 230, 24, 'uva']],
    cue=[300, 760], balls=[[300, 380], [180, 230], [420, 230], [240, 560], [360, 560], [300, 640]])
star = []
for i in range(10):
    a = math.radians(-90 + i * 36)
    rr = 250 if i % 2 == 0 else 118
    star.append([round(300 + rr * math.cos(a) * 1.0, 1), round(520 + rr * math.sin(a) * 1.55, 1)])
spk = []
for i in range(0, 10, 2):
    a = math.radians(-90 + i * 36)
    rr = 250 - 52
    spk.append([round(300 + rr * math.cos(a), 1), round(520 + rr * math.sin(a) * 1.55, 1)])
table('vendimia', id='ven3', name='La estrella', tip='El desafío final: cinco puntas, cinco troneras.', shots=10, boss=True,
    outline=star, pockets=spk,
    bumpers=[[300, 520, 40, 'hongo']],
    cue=[300, 615], balls=[[300, 360], [200, 470], [400, 470], [215, 640], [385, 640], [300, 250], [365, 715]])

# ---------- validation ----------
def pip(x, y, poly):
    c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c
def segd(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)
def free(t, x, y, m=0):
    if not pip(x, y, t['outline']): return False
    segs = [(p[i], p[(i + 1) % len(p)]) for p in [t['outline']] + t['obstacles'] for i in range(len(p))]
    if min(segd(x, y, a, b) for a, b in segs) < R + m: return False
    for o in t['obstacles']:
        if pip(x, y, o): return False
    for b in t['bumpers']:
        if math.hypot(x - b[0], y - b[1]) < R + b[2] + m: return False
    return True
for t in T:
    newp = []
    for pk in t['pockets']:
        best = None; bd = 1e9
        for gx in range(int(pk[0]) - 70, int(pk[0]) + 71, 2):
            for gy in range(int(pk[1]) - 70, int(pk[1]) + 71, 2):
                if free(t, gx, gy):
                    d = math.hypot(gx - pk[0], gy - pk[1])
                    if d < bd: bd = d; best = (gx, gy)
        if bd > PR - 7:
            mv = bd - (PR - 9)
            ux, uy = (best[0] - pk[0]) / bd, (best[1] - pk[1]) / bd
            print('moved pocket', t['id'], pk, '->', end=' ')
            pk = [round(pk[0] + ux * mv, 1), round(pk[1] + uy * mv, 1)]
            print(pk)
        newp.append(pk)
    t['pockets'] = newp
ok = True
for t in T:
    probs = []
    for p in [t['cue']] + t['balls']:
        if not free(t, p[0], p[1], 1): probs.append(('blocked ball', p))
        for pk in t['pockets']:
            if math.hypot(p[0] - pk[0], p[1] - pk[1]) < PR + 6: probs.append(('ball near pocket', p))
    allb = [t['cue']] + t['balls']
    for i in range(len(allb)):
        for j in range(i + 1, len(allb)):
            if math.hypot(allb[i][0] - allb[j][0], allb[i][1] - allb[j][1]) < 2 * R - 0.5: probs.append(('overlap', allb[i], allb[j]))
    # pocket reachability: sample grid
    for pk in t['pockets']:
        best = 1e9
        for gx in range(int(pk[0]) - 40, int(pk[0]) + 41, 2):
            for gy in range(int(pk[1]) - 40, int(pk[1]) + 41, 2):
                if free(t, gx, gy):
                    best = min(best, math.hypot(gx - pk[0], gy - pk[1]))
        if best > PR - 2: probs.append(('pocket unreachable', pk, round(best, 1)))
    xs = [p[0] for p in t['outline']]; ys = [p[1] for p in t['outline']]
    if min(xs) < 60 or max(xs) > 540 or min(ys) < 75 or max(ys) > 925: probs.append(('outline out of frame', min(xs), max(xs), min(ys), max(ys)))
    if probs:
        ok = False; print(t['id'], probs)
print('ok' if ok else 'PROBLEMS', len(T), 'tables')
SHOTS = dict(diq3=9, aco3=7, ven1=7, ven2=7, ven3=8, zon2=5, aco2=5, aco1=5)
for t in T:
    t['shots'] = SHOTS.get(t['id'], t['shots'])
json.dump(dict(chapters=CH, tables=T), open('game.json', 'w'), ensure_ascii=False)
