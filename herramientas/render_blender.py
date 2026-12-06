import bpy, bmesh, math, json
from mathutils import Vector, Matrix

OUT = r"C:\Users\User\generated-assets\pool-lunar"
SCN = 'PoolRender'

def B(p):
    return ((p[0] - 300) / 100.0, (500 - p[1]) / 100.0)

def get_scene():
    sc = bpy.data.scenes.get(SCN) or bpy.data.scenes.new(SCN)
    return sc

def clear(sc):
    for o in list(sc.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0 and m.name.startswith('pool_'):
            bpy.data.meshes.remove(m)

def sarea(poly):
    a = 0
    for i in range(len(poly)):
        x1, y1 = poly[i - 1]; x2, y2 = poly[i]
        a += x1 * y2 - x2 * y1
    return a / 2

def ccw(poly):
    return poly if sarea(poly) > 0 else list(reversed(poly))

def offset(poly, d):
    """poly CCW (y up); d>0 grows outward, d<0 shrinks."""
    n = len(poly); res = []
    for i in range(n):
        p0 = Vector(poly[i - 1]); p1 = Vector(poly[i]); p2 = Vector(poly[(i + 1) % n])
        e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized()
        n1 = Vector((e1.y, -e1.x)); n2 = Vector((e2.y, -e2.x))
        k = 1 + n1.dot(n2)
        m = n1 + n2
        if k < 0.05:
            m = n1; k = 1
        q = p1 + m * (d / k)
        res.append((q.x, q.y))
    return res

# ---------- materials ----------
def mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        b = N.new('ShaderNodeBsdfPrincipled')
    o = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
    if o is None:
        o = N.new('ShaderNodeOutputMaterial')
    if not o.inputs['Surface'].is_linked:
        L.new(b.outputs['BSDF'], o.inputs['Surface'])
    return m, N, L, b

def set_in(bsdf, key, val):
    if key in bsdf.inputs:
        bsdf.inputs[key].default_value = val

def felt_mat(name, col, dark=1.0):
    m, N, L, b = mat(name)
    c = [x * dark for x in col]
    noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 900; noise.inputs['Detail'].default_value = 4
    big = N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 3; big.inputs['Detail'].default_value = 2
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (c[0] * 0.8, c[1] * 0.8, c[2] * 0.8, 1)
    ramp.color_ramp.elements[1].color = (c[0] * 1.15, c[1] * 1.15, c[2] * 1.15, 1)
    L.new(big.outputs['Fac'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.002
    L.new(noise.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], b.inputs['Normal'])
    set_in(b, 'Roughness', 0.92)
    set_in(b, 'Sheen Weight', 0.3)
    set_in(b, 'Sheen Tint', (min(1, c[0] * 2.5 + .1), min(1, c[1] * 2.5 + .1), min(1, c[2] * 2.5 + .1), 1))
    set_in(b, 'Specular IOR Level', 0.2)
    return m

def wood_mat():
    m, N, L, b = mat('pool_wood')
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 6, 1)
    wave = N.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 3.5
    wave.inputs['Distortion'].default_value = 6; wave.inputs['Detail'].default_value = 3
    noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 40
    mix = N.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = 0.7
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.055, 0.018, 0.006, 1)
    ramp.color_ramp.elements[1].color = (0.25, 0.09, 0.03, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], wave.inputs['Vector'])
    L.new(wave.outputs['Fac'], mix.inputs[0]); L.new(noise.outputs['Fac'], mix.inputs[2])
    L.new(mix.outputs['Value'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    set_in(b, 'Roughness', 0.32)
    set_in(b, 'Coat Weight', 0.35); set_in(b, 'Coat Roughness', 0.2)
    return m

def simple_mat(name, col, rough=0.5, metal=0.0, coat=0.0):
    m, N, L, b = mat(name)
    b.inputs['Base Color'].default_value = (*col, 1)
    set_in(b, 'Roughness', rough); set_in(b, 'Metallic', metal); set_in(b, 'Coat Weight', coat)
    return m

def floor_mat():
    m, N, L, b = mat('pool_floor')
    noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 60
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.012, 0.01, 0.014, 1)
    ramp.color_ramp.elements[1].color = (0.03, 0.022, 0.028, 1)
    L.new(noise.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    set_in(b, 'Roughness', 0.95)
    return m

# ---------- geometry ----------
def link(sc, ob):
    sc.collection.objects.link(ob); return ob

def mesh_obj(sc, name, verts, faces, m):
    me = bpy.data.meshes.new('pool_' + name)
    me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new('pool_' + name, me)
    ob.data.materials.append(m)
    return link(sc, ob)

def add_mods(ob, thick, bevel=0.0):
    s = ob.modifiers.new('sol', 'SOLIDIFY'); s.thickness = thick; s.offset = -1; s.use_even_offset = True
    if bevel > 0:
        bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
        bv.harden_normals = False
    for p in ob.data.polygons:
        p.use_smooth = False

def ngon(sc, name, poly, z, m, thick=0.05, bevel=0.0):
    verts = [(x, y, z) for x, y in poly]
    ob = mesh_obj(sc, name, verts, [list(range(len(poly)))], m)
    add_mods(ob, thick, bevel); return ob

def ring(sc, name, inner, outer, z, m, thick, bevel=0.0):
    n = len(inner)
    verts = [(x, y, z) for x, y in inner] + [(x, y, z) for x, y in outer]
    faces = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    ob = mesh_obj(sc, name, verts, faces, m)
    if ob.data.polygons[0].normal.z < 0:
        ob.data.flip_normals()
    add_mods(ob, thick, bevel); return ob

def bm_obj(sc, name, bm, m, smooth=False):
    me = bpy.data.meshes.new('pool_' + name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    ob = bpy.data.objects.new('pool_' + name, me)
    ob.data.materials.append(m)
    return link(sc, ob)

def cyl(sc, name, x, y, r, z, depth, m, verts=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=depth,
                          matrix=Matrix.Translation((x, y, z - depth / 2)))
    return bm_obj(sc, name, bm, m)

def torus(sc, name, x, y, R, r, z, m, nu=64, nv=16):
    verts = []; faces = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rr = R + r * math.cos(b)
            verts.append((x + rr * math.cos(a), y + rr * math.sin(a), z + r * math.sin(b)))
    for i in range(nu):
        for j in range(nv):
            i2 = (i + 1) % nu; j2 = (j + 1) % nv
            faces.append([i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2])
    ob = mesh_obj(sc, name, verts, faces, m)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def sphere(sc, name, x, y, z, r, m):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r, matrix=Matrix.Translation((x, y, z)))
    return bm_obj(sc, name, bm, m, True)

def setup_render(sc, w, h, transparent=False):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    try:
        sc.eevee.taa_render_samples = 64
        sc.eevee.use_raytracing = True
        sc.eevee.use_shadows = True
    except Exception as e:
        print('eevee opt', e)
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e:
        print('look', e)

def camera(sc, scale, z=10):
    cd = bpy.data.cameras.new('pool_cam'); cd.type = 'ORTHO'; cd.ortho_scale = scale
    cd.clip_end = 100
    ob = bpy.data.objects.new('pool_cam', cd); ob.location = (0, 0, z)
    link(sc, ob); sc.camera = ob

def area_light(sc, name, loc, sx, sy, power, col=(1, 0.95, 0.85)):
    ld = bpy.data.lights.new('pool_' + name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy
    ld.energy = power; ld.color = col
    if name == 'lamp': ld.specular_factor = 0.2
    ob = bpy.data.objects.new('pool_' + name, ld); ob.location = loc
    return link(sc, ob)

def render_to(sc, path, fmt='JPEG'):
    sc.render.image_settings.file_format = fmt
    if fmt == 'JPEG':
        sc.render.image_settings.quality = 88
    else:
        sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = path
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        win.scene = prev

# ---------- table ----------

# ================= v2: environments, zones, bumper kinds =================
import random
from mathutils import noise as mnoise

POCKET_R = 0.27

def pip(x, y, poly):
    c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c

def segdist(px, py, poly):
    best = 1e9; n = len(poly)
    for i in range(n):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best

def scatter(rng, avoid, n, rad, xr=(-3.2, 3.2), yr=(-5.3, 5.3), tries=4000, gap=0.0):
    pts = []
    for _ in range(tries):
        if len(pts) >= n: break
        x = rng.uniform(*xr); y = rng.uniform(*yr)
        if pip(x, y, avoid) or segdist(x, y, avoid) < rad + 0.05: continue
        if any(math.hypot(x - p[0], y - p[1]) < rad + p[2] + gap for p in pts): continue
        pts.append((x, y, rad))
    return pts

# ---------- extra materials ----------
def tex_mat(name, kind, c0, c1, scale, rough=0.6, bump=0.2, coat=0.0, extra=None):
    m, N, L, b = mat(name)
    if kind == 'brick':
        t = N.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = scale
        t.inputs['Color1'].default_value = (*c0, 1); t.inputs['Color2'].default_value = (*c1, 1)
        t.inputs['Mortar'].default_value = (c0[0] * .4, c0[1] * .4, c0[2] * .4, 1)
        t.inputs['Mortar Size'].default_value = extra.get('mortar', 0.01) if extra else 0.01
        if extra and 'brick_w' in extra:
            t.inputs['Brick Width'].default_value = extra['brick_w']; t.inputs['Row Height'].default_value = extra['row_h']
        L.new(t.outputs['Color'], b.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        L.new(t.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    else:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8
        ramp = N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*c1, 1)
        ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.7
        L.new(t.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        L.new(t.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    set_in(b, 'Roughness', rough); set_in(b, 'Coat Weight', coat)
    return m

def water_mat(name='pool_water', col=(0.02, 0.16, 0.2)):
    m, N, L, b = mat(name)
    b.inputs['Base Color'].default_value = (*col, 1)
    set_in(b, 'Roughness', 0.04); set_in(b, 'Coat Weight', 1.0); set_in(b, 'Specular IOR Level', 0.8)
    w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 2.5; w.inputs['Distortion'].default_value = 9; w.inputs['Detail'].default_value = 4
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6
    mx = N.new('ShaderNodeMath'); mx.operation = 'ADD'
    L.new(w.outputs['Fac'], mx.inputs[0]); L.new(nz.outputs['Fac'], mx.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.02
    L.new(mx.outputs['Value'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def ice_mat():
    m, N, L, b = mat('pool_ice')
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 3.5
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.55, 0.7, 0.85, 1); ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].color = (0.32, 0.5, 0.68, 1); ramp.color_ramp.elements[1].position = 0.06
    L.new(v.outputs['Distance'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    set_in(b, 'Roughness', 0.08); set_in(b, 'Coat Weight', 1.0)
    return m

def emit_mat(name, col, strength):
    m, N, L, b = mat(name)
    b.inputs['Base Color'].default_value = (*col, 1)
    set_in(b, 'Emission Color', (*col, 1)); set_in(b, 'Emission Strength', strength)
    return m

def rock_mesh(sc, name, x, y, r, z, m, seed=0, flat=0.55):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    for v in bm.verts:
        d = 1 + 0.28 * mnoise.noise(v.co * (2.2 / max(r, 0.05)) + off)
        v.co = Vector((v.co.x * d, v.co.y * d, v.co.z * d * flat))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z))
    return bm_obj(sc, name, bm, m, True)

def sun(sc, name, rot, strength, col=(1, .95, .85), angle=0.05):
    ld = bpy.data.lights.new('pool_' + name, 'SUN'); ld.energy = strength; ld.color = col; ld.angle = angle
    ob = bpy.data.objects.new('pool_' + name, ld); ob.rotation_euler = rot
    return link(sc, ob)

def point(sc, name, loc, power, col, r=0.1):
    ld = bpy.data.lights.new('pool_' + name, 'POINT'); ld.energy = power; ld.color = col; ld.shadow_soft_size = r
    ob = bpy.data.objects.new('pool_' + name, ld); ob.location = loc
    return link(sc, ob)

def world(sc, col, strength):
    if not sc.world:
        sc.world = bpy.data.worlds.new('pool_world')
    w_ = sc.world; w_.use_nodes = True
    WN = w_.node_tree.nodes
    bg = next((n for n in WN if n.type == 'BACKGROUND'), None) or WN.new('ShaderNodeBackground')
    wo = next((n for n in WN if n.type == 'OUTPUT_WORLD'), None) or WN.new('ShaderNodeOutputWorld')
    if not wo.inputs['Surface'].is_linked:
        w_.node_tree.links.new(bg.outputs['Background'], wo.inputs['Surface'])
    bg.inputs['Color'].default_value = (*col, 1); bg.inputs['Strength'].default_value = strength

# ---------- bumpers ----------
def bumper(sc, j, x, y, r, kind, M):
    if kind == 'barrica':
        cyl(sc, 'barr%d' % j, x, y, r, 0.3, 0.6, M['barrel'])
        torus(sc, 'barh%d' % j, x, y, r - 0.012, 0.016, 0.3, M['iron'])
        torus(sc, 'barh2%d' % j, x, y, r * 0.55, 0.008, 0.302, M['iron'])
    elif kind == 'roca':
        rock_mesh(sc, 'rock%d' % j, x, y, r * 1.02, 0.02, M['rock'], j + 1, 0.7)
    elif kind == 'jarilla':
        rng = random.Random(j + 7)
        for k in range(11):
            a = k * 2.4; d = r * (0.18 + 0.42 * ((k * 0.37) % 1))
            if k == 0: d = 0
            rock_mesh(sc, 'jar%d_%d' % (j, k), x + math.cos(a) * d, y + math.sin(a) * d, r * rng.uniform(0.42, 0.55), 0.12, M['bush'], k + j * 10, 0.9)
    elif kind == 'uva':
        sphere(sc, 'uva%d' % j, x, y, 0.0, r, M['grape'])
        cyl(sc, 'uvas%d' % j, x + r * 0.25, y + r * 0.35, 0.012, r + 0.03, 0.06, M['stem'], 12)
    else:  # hongo
        cyl(sc, 'bump_rub%d' % j, x, y, r, 0.07, 0.07, M['cush'])
        cyl(sc, 'bump_top%d' % j, x, y, r - 0.07, 0.11, 0.05, M['brass'])
        cyl(sc, 'bump_cap%d' % j, x, y, (r - 0.07) * 0.45, 0.12, 0.02, M['chrome'])

# ---------- environments ----------
def env_build(sc, env, avoid, persp=False):
    rng = random.Random(hash(env) % 1000)
    big = 40 if persp else 7
    A = dict(xr=(-11, 11), yr=(-5, 13)) if persp else {}
    K = 3 if persp else 1
    sq = [(-big, -big), (big, -big), (big, big), (-big, big)]
    if env == 'bar':
        floor = tex_mat('pool_floorw', 'brick', (0.13, 0.06, 0.025), (0.09, 0.04, 0.018), 2.2, 0.5, 0.1, 0.3, dict(brick_w=1.6, row_h=0.18, mortar=0.004))
        ngon(sc, 'floor', sq, -0.6, floor, 0.05)
        seat = simple_mat('pool_seat', (0.35, 0.03, 0.02), 0.35, 0, 0.6)
        chrome = simple_mat('pool_chr2', (0.8, 0.8, 0.82), 0.15, 1.0)
        for i, (x, y, r) in enumerate(scatter(rng, avoid, 10, 0.24, gap=0.4)):
            cyl(sc, 'stool%d' % i, x, y, 0.24, 0.15, 0.12, seat)
            torus(sc, 'stoolr%d' % i, x, y, 0.24, 0.025, 0.1, chrome)
        area_light(sc, 'lamp', (0, 0, 4.0), 3.0, 5.0, 320)
        area_light(sc, 'fill', (0, 0, 9.0), 10, 14, 40, (0.8, 0.85, 1.0))
        world(sc, (0.4, 0.3, 0.2), 0.03)
    elif env == 'bodega':
        floor = tex_mat('pool_floors', 'brick', (0.22, 0.17, 0.12), (0.16, 0.12, 0.09), 1.2, 0.85, 0.4, 0, dict(brick_w=0.6, row_h=0.6, mortar=0.02))
        ngon(sc, 'floor', sq, -0.6, floor, 0.05)
        barrel = M_['barrel']; iron = M_['iron']
        for i, (x, y, r) in enumerate(scatter(rng, avoid, 12, 0.45, gap=0.15)):
            rot = rng.uniform(0, 3.14)
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.38, radius2=0.38, depth=1.0)
            for v in bm.verts:
                k = 1 - abs(v.co.z) * 0.25
                v.co.x *= k; v.co.y *= k
            ob = bm_obj(sc, 'barrel%d' % i, bm, barrel, True)
            ob.rotation_euler = (math.pi / 2, 0, rot); ob.location = (x, y, -0.22)
            for k, hz in enumerate((-0.38, -0.12, 0.12, 0.38)):
                hb = bmesh.new()
                bmesh.ops.create_cone(hb, cap_ends=False, segments=32, radius1=0.385 * (1 - abs(hz) * 0.25), radius2=0.385 * (1 - abs(hz) * 0.25), depth=0.05)
                ho = bm_obj(sc, 'hoop%d_%d' % (i, k), hb, iron, True)
                ho.rotation_euler = (math.pi / 2, 0, rot)
                ho.location = (x + hz * math.sin(rot), y - hz * math.cos(rot), -0.22)
        area_light(sc, 'lamp', (0, 0, 4.0), 3.0, 5.0, 300, (1, 0.85, 0.65))
        area_light(sc, 'fill', (0, 0, 9.0), 10, 14, 30, (1, 0.8, 0.6))
        world(sc, (0.5, 0.35, 0.2), 0.03)
    elif env == 'dique':
        ngon(sc, 'floor', sq, -0.45, water_mat(), 0.05)
        deck = tex_mat('pool_deck', 'brick', (0.3, 0.2, 0.12), (0.24, 0.16, 0.09), 1.8, 0.7, 0.2, 0, dict(brick_w=2.5, row_h=0.22, mortar=0.006))
        ngon(sc, 'deck', DECK_[0], -0.25, deck, 0.2)
        rockm = tex_mat('pool_rockw', 'noise', (0.06, 0.055, 0.05), (0.18, 0.16, 0.14), 4, 0.8, 0.5)
        for i, (x, y, r) in enumerate(scatter(rng, DECK_[0], 9 * K, 0.3, gap=0.3, **A)):
            rr = r * rng.uniform(0.6, 1.4)
            rock_mesh(sc, 'wrock%d' % i, x, y, rr, -0.45, rockm, i + 3, 0.8)
        sun(sc, 'sun', (math.radians(35), math.radians(-20), math.radians(30)), 3.2)
        world(sc, (0.55, 0.7, 0.95), 0.6)
    elif env == 'zonda':
        earth = tex_mat('pool_earth', 'noise', (0.36, 0.22, 0.12), (0.55, 0.38, 0.22), 3, 0.95, 0.6)
        ngon(sc, 'floor', sq, -0.6, earth, 0.05)
        bush = M_['bush']; rockm = M_['rock']
        for i, (x, y, r) in enumerate(scatter(rng, avoid, 14 * K, 0.3, gap=0.25, **A)):
            if i % 3 == 2:
                rock_mesh(sc, 'zrock%d' % i, x, y, r * 0.7, -0.6, rockm, i, 0.6)
            else:
                for k in range(6):
                    a = rng.uniform(0, 6.28); d = rng.uniform(0, r * 0.5)
                    rock_mesh(sc, 'zb%d_%d' % (i, k), x + math.cos(a) * d, y + math.sin(a) * d, r * rng.uniform(0.35, 0.5), -0.5, bush, k + i * 10, 0.9)
        sun(sc, 'sun', (math.radians(50), math.radians(25), math.radians(-40)), 3.8, (1, 0.82, 0.6))
        world(sc, (0.9, 0.6, 0.35), 0.5)
    elif env == 'nieve':
        snow = tex_mat('pool_snow', 'noise', (0.78, 0.82, 0.9), (0.95, 0.96, 1.0), 2.5, 0.6, 0.35)
        ngon(sc, 'floor', sq, -0.6, snow, 0.05)
        rockm = M_['rock']
        for i, (x, y, r) in enumerate(scatter(rng, avoid, 10 * K, 0.32, gap=0.4, **A)):
            rock_mesh(sc, 'srock%d' % i, x, y, r * rng.uniform(0.6, 1.3), -0.6, rockm, i + 11, 0.6)
        sun(sc, 'sun', (math.radians(40), math.radians(-25), math.radians(20)), 3.6, (0.95, 0.97, 1.0))
        world(sc, (0.5, 0.65, 0.95), 0.7)
    elif env == 'vendimia':
        stage = tex_mat('pool_stage', 'brick', (0.05, 0.035, 0.05), (0.035, 0.025, 0.04), 2.0, 0.45, 0.1, 0.4, dict(brick_w=2.0, row_h=0.2, mortar=0.004))
        ngon(sc, 'floor', sq, -0.6, stage, 0.05)
        cols = [(1, 0.25, 0.5), (1, 0.8, 0.2), (0.3, 0.6, 1), (0.7, 0.3, 1)]
        cm = [simple_mat('pool_conf%d' % i, c, 0.4) for i, c in enumerate(cols)]
        for ci in range(4):
            verts = []; faces = []
            for (x, y, r) in scatter(rng, avoid, 120, 0.03, tries=6000):
                a = rng.uniform(0, 6.28); s = 0.035
                base = len(verts)
                for k in range(4):
                    aa = a + k * math.pi / 2
                    verts.append((x + math.cos(aa) * s, y + math.sin(aa) * s, -0.54))
                faces.append([base, base + 1, base + 2, base + 3])
            mesh_obj(sc, 'conf%d' % ci, verts, faces, cm[ci])
        bulbs = [emit_mat('pool_bulb%d' % i, c, 12) for i, c in enumerate(cols)]
        for i, (x, y, r) in enumerate(scatter(rng, avoid, 26, 0.07, gap=0.5)):
            sphere(sc, 'bulb%d' % i, x, y, -0.3, 0.06, bulbs[i % 4])
        area_light(sc, 'lamp', (0, 0, 4.0), 3.0, 5.0, 300, (1, 0.9, 0.95))
        point(sc, 'pk1', (-3.5, 3, 2), 400, (1, 0.3, 0.6)); point(sc, 'pk2', (3.5, -3, 2), 400, (0.4, 0.5, 1))
        world(sc, (0.15, 0.1, 0.3), 0.05)

def backdrop(sc, env):
    """extra scenery for the perspective chapter shot (placed far behind, +y)"""
    rng = random.Random(5)
    if env in ('dique', 'zonda', 'nieve'):
        col = {'dique': ((0.22, 0.2, 0.2), (0.45, 0.4, 0.36)), 'zonda': ((0.4, 0.25, 0.15), (0.65, 0.45, 0.3)), 'nieve': ((0.3, 0.3, 0.33), (0.95, 0.96, 1.0))}[env]
        mm = tex_mat('pool_mount', 'noise', col[0], col[1], 1.5, 0.9, 0.8)
        for k in range(7):
            x = -36 + k * 12 + rng.uniform(-3, 3)
            h = rng.uniform(10, 16) if env != 'nieve' else (28 if k == 3 else rng.uniform(11, 17))
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=rng.uniform(10, 14), radius2=0.3, depth=h)
            off = Vector((k * 5.0, 1, 2))
            for v in bm.verts:
                v.co += Vector((0, 0, 0)) + v.co.normalized() * 1.4 * mnoise.noise(v.co * 0.25 + off)
            ob = bm_obj(sc, 'mount%d' % k, bm, mm, True)
            ob.location = (x, 30 + rng.uniform(-3, 3), h / 2 - 1.0)
    elif env in ('bar', 'bodega'):
        wallm = tex_mat('pool_wall', 'brick', (0.32, 0.12, 0.07), (0.25, 0.09, 0.05), 3.0, 0.9, 0.3) if env == 'bar' else \
            tex_mat('pool_wall', 'brick', (0.36, 0.3, 0.22), (0.28, 0.23, 0.17), 1.5, 0.9, 0.4, 0, dict(brick_w=0.8, row_h=0.4, mortar=0.03))
        verts = [(-15, 7.5, -0.6), (15, 7.5, -0.6), (15, 7.5, 7), (-15, 7.5, 7)]
        mesh_obj(sc, 'wall', verts, [[0, 1, 2, 3]], wallm)
        if env == 'bar':
            ctr = M_['wood']
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            ob = bm_obj(sc, 'counter', bm, ctr); ob.scale = (9, 0.9, 1.3); ob.location = (0, 6.6, 0.05)
            cols = [(0.1, 0.35, 0.1), (0.4, 0.15, 0.05), (0.6, 0.5, 0.1), (0.15, 0.1, 0.3)]
            for k in range(26):
                c = cols[k % 4]; mm = simple_mat('pool_bot%d' % k, c, 0.1, 0, 1.0)
                h = rng.uniform(0.45, 0.7)
                cyl(sc, 'bottle%d' % k, -5 + k * 0.4, 7.3, 0.09, 1.6 + h, h, mm, 16)
            for k in range(3):
                point(sc, 'pend%d' % k, (-3 + k * 3, 5.5, 3.2), 120, (1, 0.75, 0.45), 0.2)
        else:
            barrel = M_['barrel']
            for row in range(2):
                for k in range(14):
                    bm = bmesh.new()
                    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.45, radius2=0.45, depth=1.1)
                    ob = bm_obj(sc, 'bb%d_%d' % (row, k), bm, barrel, True)
                    ob.rotation_euler = (math.pi / 2, 0, 0); ob.location = (-6.5 + k * 1.0, 6.8, -0.15 + row * 0.85)
            for k in range(3):
                point(sc, 'pend%d' % k, (-3 + k * 3, 5, 3), 150, (1, 0.7, 0.4), 0.2)
    elif env == 'vendimia':
        cols = [(1, 0.25, 0.5), (1, 0.8, 0.2), (0.3, 0.6, 1), (0.7, 0.3, 1)]
        bulbs = [emit_mat('pool_bulbb%d' % i, c, 15) for i, c in enumerate(cols)]
        for arcn in range(4):
            R_ = 6 + arcn * 2.2
            for k in range(30):
                a = math.pi * k / 29
                sphere(sc, 'ab%d_%d' % (arcn, k), math.cos(a) * R_, 9 + arcn * 2, math.sin(a) * R_ * 0.7 - 0.6, 0.09, bulbs[(k + arcn) % 4])
        stg = tex_mat('pool_steps', 'brick', (0.5, 0.48, 0.45), (0.42, 0.4, 0.38), 1.0, 0.9, 0.2)
        for s in range(6):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            ob = bm_obj(sc, 'step%d' % s, bm, stg); ob.scale = (30, 1.2, 0.5 + s * 0.6); ob.location = (0, 14 + s * 1.2, -0.6 + (0.5 + s * 0.6) / 2)

def make_mats(t, ch):
    global M_
    M_ = dict(
        felt=felt_mat('pool_felt', ch['felt']), cush=felt_mat('pool_cush', ch['felt'], 0.75), wood=wood_mat(),
        black=simple_mat('pool_hole', (0.0, 0.0, 0.0), 1.0), leather=simple_mat('pool_leather', (0.03, 0.015, 0.008), 0.45, 0, 0.4),
        brass=simple_mat('pool_brass', (0.85, 0.62, 0.28), 0.25, 1.0), chrome=simple_mat('pool_chrome', (0.9, 0.9, 0.92), 0.12, 1.0),
        pearl=simple_mat('pool_pearl', (0.9, 0.88, 0.8), 0.25, 0, 1.0),
        iron=simple_mat('pool_iron', (0.06, 0.06, 0.065), 0.4, 1.0),
        rock=tex_mat('pool_rock', 'noise', (0.05, 0.045, 0.04), (0.16, 0.15, 0.135), 5, 0.85, 0.6),
        bush=tex_mat('pool_bush', 'noise', (0.12, 0.16, 0.04), (0.28, 0.32, 0.1), 9, 0.9, 0.6),
        grape=simple_mat('pool_grape', (0.12, 0.02, 0.2), 0.18, 0, 1.0), stem=simple_mat('pool_stem', (0.2, 0.14, 0.05), 0.8),
    )
    bm_ = mat('pool_barrel'); m, N, L, b = bm_
    w = N.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.inputs['Scale'].default_value = 4; w.inputs['Distortion'].default_value = 3
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.16, 0.06, 0.02, 1); ramp.color_ramp.elements[1].color = (0.36, 0.16, 0.06, 1)
    L.new(w.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    set_in(b, 'Roughness', 0.6)
    M_['barrel'] = m
    M_['agua'] = water_mat('pool_zwater', (0.005, 0.05, 0.12)); M_['foam'] = simple_mat('pool_foam', (0.75, 0.85, 0.9), 0.5); M_['hielo'] = ice_mat()
    return M_

def cut(sc, name, outer, inner, ztop, thick, m, bevel=0.0):
    ob = mesh_obj(sc, name, [(x, y, ztop) for x, y in outer], [list(range(len(outer)))], m)
    if ob.data.polygons[0].normal.z < 0: ob.data.flip_normals()
    s_ = ob.modifiers.new('sol', 'SOLIDIFY'); s_.thickness = thick; s_.offset = -1
    cutter = mesh_obj(sc, name + '_cut', [(x, y, 2.0) for x, y in inner], [list(range(len(inner)))], m)
    if cutter.data.polygons[0].normal.z < 0: cutter.data.flip_normals()
    s2 = cutter.modifiers.new('sol', 'SOLIDIFY'); s2.thickness = 4.0; s2.offset = -1
    cutter.hide_render = True; cutter.hide_viewport = True
    bo = ob.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cutter
    try: bo.solver = 'EXACT'
    except Exception: pass
    if bevel > 0:
        bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    return ob

def build_table2(sc, t, ch, persp=False):
    clear(sc)
    M = make_mats(t, ch)
    g = t['geo']
    global DECK_
    DECK_ = [g['deck']]
    outline = [tuple(p) for p in g['outline']]
    w_out = [tuple(p) for p in g['w_out']]
    env_build(sc, ch['env'], w_out, persp)
    ngon(sc, 'felt', g['felt'], 0.0, M['felt'], 0.3)
    for j, z in enumerate(t['zones']):
        zp = ccw([B(p) for p in z['poly']])
        ngon(sc, 'zone%d' % j, zp, 0.004, M[z['kind']], 0.004)
        if z['kind'] == 'agua':
            ring(sc, 'zfoam%d' % j, zp, offset(zp, 0.025), 0.007, M['foam'], 0.005)
    cut(sc, 'cushion', g['c_out'], outline, 0.065, 0.2, M['cush'], 0.02)
    cut(sc, 'rail', w_out, g['c_out'], 0.095, 0.38, M['wood'], 0.025)
    mid = g['mid']
    pk = [Vector(B(p)) for p in t['pockets']]
    n = len(mid); sights = []
    total = sum((Vector(mid[(i + 1) % n]) - Vector(mid[i])).length for i in range(n))
    cnt = max(1, round(total / 0.9)); step = total / cnt; d_next = step / 2; run = 0.0
    for i in range(n):
        a = Vector(mid[i]); b_ = Vector(mid[(i + 1) % n]); L = (b_ - a).length
        while d_next <= run + L:
            q = a + (b_ - a) * ((d_next - run) / max(L, 1e-6))
            if min((q - p).length for p in pk) > 0.55: sights.append(q)
            d_next += step
        run += L
    for j, q in enumerate(sights):
        cyl(sc, 'sight%d' % j, q.x, q.y, 0.028, 0.1, 0.01, M['pearl'], 24)
    for j, p in enumerate(pk):
        cyl(sc, 'pocket%d' % j, p.x, p.y, POCKET_R, 0.11, 0.4, M['black'])
        torus(sc, 'pring%d' % j, p.x, p.y, POCKET_R + 0.02, 0.035, 0.11, M['leather'])
    for j, bmp in enumerate(t['bumpers']):
        x, y = B(bmp[:2]); bumper(sc, j, x, y, bmp[2] / 100.0, bmp[3], M)
    for j, (poly, inner) in enumerate(g['obs']):
        cut(sc, 'ob_cush%d' % j, poly, inner, 0.065, 0.2, M['cush'], 0.015)
        ngon(sc, 'ob_top%d' % j, inner, 0.095, M['wood'], 0.2, 0.02)

def render_table2(t, ch):
    sc = get_scene()
    build_table2(sc, t, ch)
    camera(sc, 10.0)
    setup_render(sc, 900, 1500)
    keep_world(sc)
    p = OUT + '\\mesa_' + t['id'] + '.jpg'
    render_to(sc, p); return p

def keep_world(sc):
    pass

def render_scene2(t, ch):
    sc = get_scene()
    build_table2(sc, t, ch, persp=True)
    backdrop(sc, ch['env'])
    cd = bpy.data.cameras.new('pool_pcam'); cd.lens = 30; cd.clip_end = 300
    ob = bpy.data.objects.new('pool_pcam', cd); ob.location = (0, -11.5, 4.4)
    tgt = Vector((0, 2.0, 0.4)); d = tgt - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    link(sc, ob); sc.camera = ob
    setup_render(sc, 1200, 700)
    p = OUT + '\\lugar_' + ch['id'] + '.jpg'
    render_to(sc, p); return p

def cleanup():
    sc = bpy.data.scenes.get(SCN)
    if sc:
        clear(sc)
        w = sc.world
        bpy.data.scenes.remove(sc)
        if w and w.name.startswith('pool_') and w.users == 0:
            bpy.data.worlds.remove(w)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.worlds):
        for d in list(coll):
            if d.name.startswith('pool_') and d.users == 0:
                coll.remove(d)
