# Blender 5.x scene builder: "What if all animals were as intelligent as humans?"
# Low-poly flat-shaded farm + town, 8 shots matched to smart_timeline.json (30 fps, 1080x1920).
import bpy, math, random
from mathutils import Vector
OUT_DIR = r"C:\Users\soroj\Documents\animals-intelligent"
FPS = 30
BOUNDS = [0, 9.541, 18.881, 27.346, 36.643, 46.453, 57.819, 66.583, 76.503]
FR = [int(round(b * FPS)) + 1 for b in BOUNDS]; FR[-1] = int(round(BOUNDS[-1] * FPS))
LINES = [[(0.35, 3.16), (3.71, 5.33)], [(9.54, 5.59), (15.33, 3.05)], [(18.88, 3.82), (22.9, 3.95)], [(27.35, 5.57), (33.11, 3.03)],
         [(36.64, 5.12), (41.96, 3.99)], [(46.45, 4.82), (51.47, 5.84)], [(57.82, 4.05), (62.07, 4.01)], [(66.58, 4.18), (70.97, 2.54)]]
f_ = lambda s: int(round(s * FPS)) + 1
rnd = random.Random(7)

# ---------------------------------------------------------------- reset
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    for d in list(blk): blk.remove(d)
sc = bpy.context.scene
col = bpy.data.collections.new("WhatIf"); sc.collection.children.link(col)

# ---------------------------------------------------------------- primitives
def mk_mesh(name, verts, faces):
    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); m.update(); return m
CUBE = mk_mesh("UCube", [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)],
               [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def cone_mesh(n=6):
    v = [(math.cos(i / n * 6.2832) * .5, math.sin(i / n * 6.2832) * .5, -.5) for i in range(n)] + [(0, 0, .5), (0, 0, -.5)]
    f = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]
    return mk_mesh("UCone%d" % n, v, f)
CONE = cone_mesh(6); CONE4 = cone_mesh(4)
def cyl_mesh(n=8):
    v = [(math.cos(i / n * 6.2832) * .5, math.sin(i / n * 6.2832) * .5, z) for z in (-.5, .5) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return mk_mesh("UCyl", v, f)
CYL = cyl_mesh(8)
def ico_mesh():
    t = (1 + 5 ** .5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    s = 1 / math.sqrt(1 + t * t) * .5; v = [(a * s, b * s, c * s) for a, b, c in v]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return mk_mesh("UIco", v, f)
ICO = ico_mesh()
MATS = {}
def mat(hexc, emit=0.0):
    key = (hexc, emit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new("m%06x_%g" % (hexc, emit)); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    r, g, bl = ((hexc >> 16) & 255) / 255, ((hexc >> 8) & 255) / 255, (hexc & 255) / 255
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    rgba = (lin(r), lin(g), lin(bl), 1)
    b.inputs["Base Color"].default_value = rgba; b.inputs["Roughness"].default_value = .9
    if emit:
        b.inputs["Emission Color"].default_value = rgba; b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m; return m
def obj(mesh, size, loc, color, parent=None, rot=(0, 0, 0), name="o", emit=0.0):
    o = bpy.data.objects.new(name, mesh); col.objects.link(o)
    o.scale = size; o.location = loc; o.rotation_euler = rot
    o.data.materials.clear() if False else None
    if len(o.material_slots) == 0: o.data.materials.append(None) if len(mesh.materials) == 0 else None
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat(color, emit)
    if parent: o.parent = parent
    return o
for m in (CUBE, CONE, CONE4, CYL, ICO): m.materials.append(None)
def box(size, loc, color, parent=None, rot=(0, 0, 0), name="box", emit=0.0): return obj(CUBE, size, loc, color, parent, rot, name, emit)
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.location = loc; e.rotation_euler = rot; e.empty_display_size = .3
    if parent: e.parent = parent
    return e
def text(body, size, color, parent=None, loc=(0, 0, 0), name="txt", emit=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .01
    o = bpy.data.objects.new(name, cu); col.objects.link(o); o.location = loc
    cu.materials.append(mat(color, emit))
    if parent: o.parent = parent
    return o

# ---------------------------------------------------------------- keyframe helpers
def key(o, path, f, val=None, interp='BEZIER'):
    if val is not None:
        setattr(o, path, val) if not isinstance(val, (int, float)) or path in ("hide_render", "hide_viewport") else None
    o.keyframe_insert(data_path=path, frame=f)
def kloc(o, f, v): o.location = v; o.keyframe_insert("location", frame=f)
def krot(o, f, v): o.rotation_euler = v; o.keyframe_insert("rotation_euler", frame=f)
def kscl(o, f, v): o.scale = v; o.keyframe_insert("scale", frame=f)
def vis(o, ranges, end=None):
    """show object only inside frame ranges [(a,b),...]"""
    objs = [o] + list(o.children_recursive)
    for x in objs:
        x.hide_render = True; x.hide_viewport = False; x.keyframe_insert("hide_render", frame=0)
        for a, b in ranges:
            x.hide_render = False; x.keyframe_insert("hide_render", frame=a)
            x.hide_render = True; x.keyframe_insert("hide_render", frame=b + 1)
        if x.animation_data and x.animation_data.action:
            for fc in fcurves_of(x):
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
def fcurves_of(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out
def bob(o, a, b, amp=.05, period=20, axis=2, phase=0):
    base = list(o.location); n = 0
    for f in range(a, b + 1, max(2, period // 4)):
        v = list(base); v[axis] = base[axis] + amp * math.sin((f + phase) / period * 6.2832); kloc(o, f, v)
def wobble(o, a, b, amp=.15, period=40, axis=2, phase=0):
    base = list(o.rotation_euler)
    for f in range(a, b + 1, max(2, period // 4)):
        v = list(base); v[axis] = base[axis] + amp * math.sin((f + phase) / period * 6.2832); krot(o, f, v)

# ---------------------------------------------------------------- characters
def eyes(head, hx, hy, hz, fwd):  # head local half sizes; eyes on +X face
    for s in (-1, 1):
        box((.04, .07, .07), (fwd, s * hy * .45, hz * .25), 0x111111, head)
def animal_base(name, loc, rotz):
    r = empty(name, loc, rot=(0, 0, rotz)); return r
def legs4(r, xs, ys, h, w, color):
    L = []
    for x in xs:
        for y in ys:
            hip = empty("hip", (x, y, h), r); box((w, w, h), (0, 0, -h / 2), color, hip); L.append(hip)
    return L
def cow(loc, rotz=0, c=0xf6f2ea, spot=0x2a2522):
    r = animal_base("cow", loc, rotz)
    box((1.8, .8, .8), (0, 0, 1.15), c, r); box((.6, .82, .5), (.2, 0, 1.25), spot, r); box((.5, .5, .4), (-.5, .2, 1.3), spot, r)
    head = empty("head", (1.0, 0, 1.45), r); box((.5, .48, .5), (.12, 0, 0), c, head); box((.14, .44, .26), (.42, 0, -.14), 0xe8a0a0, head)
    for s in (-1, 1): box((.08, .2, .08), (0, s * .3, .28), 0xe8e0c8, head); box((.06, .16, .1), (.1, s * .3, .12), spot, head)
    for s in (-1, 1): box((.04, .07, .07), (.38, s * .14, .08), 0x111111, head)
    r["head"] = head.name; r["legs"] = [h.name for h in legs4(r, (-.7, .7), (-.28, .28), .78, .18, c)]
    box((.06, .06, .6), (-.92, 0, 1.05), c, r, rot=(0, .3, 0)); return r
def pig(loc, rotz=0, c=0xf2a7b0):
    r = animal_base("pig", loc, rotz)
    box((1.0, .6, .55), (0, 0, .6), c, r); head = empty("head", (.6, 0, .7), r); box((.42, .46, .44), (0, 0, 0), c, head)
    box((.1, .26, .18), (.25, 0, -.06), 0xe08890, head); box((.03, .05, .05), (.31, .06, -.06), 0x6a3040, head); box((.03, .05, .05), (.31, -.06, -.06), 0x6a3040, head)
    for s in (-1, 1): box((.12, .14, .04), (.05, s * .18, .25), c, head, rot=(s * .4, 0, 0)); box((.04, .07, .07), (.22, s * .12, .08), 0x111111, head)
    r["head"] = head.name; legs4(r, (-.32, .32), (-.18, .18), .34, .13, c); return r
def chicken(loc, rotz=0, c=0xf6f2ea, rooster=False):
    r = animal_base("chicken", loc, rotz)
    box((.42, .32, .36), (0, 0, .42), c, r); head = empty("head", (.2, 0, .68), r); box((.18, .16, .2), (0, 0, 0), c, head)
    obj(CONE, (.08, .08, .14), (.14, 0, -.02), 0xefc14d, head, rot=(0, 1.5708, 0)); box((.12, .04, .12 if rooster else .07), (0, 0, .14), 0xd63a3a, head)
    box((.03, .04, .1), (.08, 0, -.12), 0xd63a3a, head)
    for s in (-1, 1): box((.03, .05, .05), (.08, s * .07, .04), 0x111111, head)
    if rooster:
        for i, cc in enumerate((0x2a4a3a, 0xb8603a, 0x1a2a2a)): box((.06, .05, .34), (-.24 - i * .03, (i - 1) * .06, .62), cc, r, rot=(0, -.5 - i * .15, 0))
    for s in (-1, 1): box((.03, .03, .24), (0, s * .08, .12), 0xefc14d, r)
    r["head"] = head.name; return r
def sheep(loc, rotz=0):
    r = animal_base("sheep", loc, rotz)
    obj(ICO, (1.2, .8, .78), (0, 0, .8), 0xf2efe6, r); head = empty("head", (.62, 0, .95), r); box((.3, .26, .3), (0, 0, 0), 0x2a2522, head)
    for s in (-1, 1): box((.04, .06, .06), (.15, s * .08, .05), 0xffffff, head)
    legs4(r, (-.3, .3), (-.18, .18), .5, .1, 0x2a2522); r["head"] = head.name; return r
def dog(loc, rotz=0, c=0xc8904a):
    r = animal_base("dog", loc, rotz)
    box((.9, .38, .38), (0, 0, .62), c, r); head = empty("head", (.52, 0, .92), r); box((.36, .32, .32), (0, 0, 0), c, head)
    box((.16, .2, .14), (.24, 0, -.06), 0xe8c8a0, head); box((.05, .08, .06), (.33, 0, -.02), 0x1a1a1a, head)
    for s in (-1, 1): box((.08, .08, .22), (-.06, s * .17, .06), 0x7a5020, head); box((.04, .07, .07), (.18, s * .09, .06), 0x111111, head)
    legs4(r, (-.32, .32), (-.13, .13), .44, .11, c); tail = box((.06, .06, .36), (-.5, 0, .78), c, r, rot=(0, -.6, 0)); r["head"] = head.name; r["tail"] = tail.name; return r
def cat(loc, rotz=0, c=0xf09a4a):
    r = animal_base("cat", loc, rotz)
    box((.55, .25, .25), (0, 0, .34), c, r); head = empty("head", (.32, 0, .52), r); box((.26, .26, .24), (0, 0, 0), c, head)
    for s in (-1, 1): obj(CONE4, (.1, .1, .14), (0, s * .08, .17), c, head); box((.03, .07, .05), (.13, s * .06, .03), 0x2a6a2a, head)
    legs4(r, (-.2, .2), (-.08, .08), .22, .07, c); box((.05, .05, .4), (-.3, 0, .55), c, r, rot=(0, -.2, 0)); r["head"] = head.name; return r
def bird(loc, rotz=0, c=0x1a1a22, beak=0x3a3a3a, headc=None, scale=1):
    r = animal_base("bird", loc, rotz); r.scale = (scale, scale, scale)
    box((.3, .16, .16), (0, 0, .2), c, r); head = empty("head", (.16, 0, .32), r); box((.14, .13, .13), (0, 0, 0), headc or c, head)
    obj(CONE, (.06, .06, .12), (.11, 0, -.01), beak, head, rot=(0, 1.5708, 0))
    for s in (-1, 1): box((.03, .04, .04), (.05, s * .06, .02), 0xffffff, head)
    for s in (-1, 1): box((.26, .04, .12), (-.02, s * .1, .22), c, r)
    box((.16, .1, .03), (-.2, 0, .2), c, r, rot=(0, .3, 0)); r["head"] = head.name; return r
def horse(loc, rotz=0, c=0x8a5a32):
    r = animal_base("horse", loc, rotz)
    box((1.9, .7, .8), (0, 0, 1.45), c, r); neck = box((.4, .36, .9), (.9, 0, 1.95), c, r, rot=(0, .5, 0))
    head = empty("head", (1.25, 0, 2.35), r); box((.62, .32, .34), (.12, 0, 0), c, head); box((.5, .1, .2), (-.3, 0, .16), 0x2a1a10, head)
    for s in (-1, 1): box((.04, .07, .07), (.12, s * .17, .06), 0x111111, head); obj(CONE4, (.08, .08, .14), (-.1, s * .1, .22), c, head)
    box((.12, .1, .9), (.75, 0, 2.05), 0x2a1a10, r, rot=(0, .5, 0)); legs4(r, (-.72, .72), (-.24, .24), 1.05, .17, c)
    box((.1, .1, .8), (-1.0, 0, 1.2), 0x2a1a10, r, rot=(0, .3, 0)); r["head"] = head.name; return r
def goat(loc, rotz=0, c=0xd8d4cc):
    r = animal_base("goat", loc, rotz)
    box((1.0, .44, .48), (0, 0, .82), c, r); head = empty("head", (.56, 0, 1.12), r); box((.36, .26, .3), (.06, 0, 0), c, head)
    box((.06, .06, .18), (.18, 0, -.22), 0x8a8478, head)
    for s in (-1, 1): box((.05, .05, .26), (-.06, s * .07, .2), 0x6a6458, head, rot=(0, -.5, 0)); box((.04, .07, .07), (.2, s * .1, .06), 0x111111, head)
    legs4(r, (-.34, .34), (-.15, .15), .58, .1, c); r["head"] = head.name; return r
def goose(loc, rotz=0):
    r = animal_base("goose", loc, rotz)
    box((.6, .36, .36), (0, 0, .45), 0xf6f6f2, r); box((.12, .12, .5), (.26, 0, .8), 0xf6f6f2, r)
    head = empty("head", (.3, 0, 1.08), r); box((.18, .14, .14), (0, 0, 0), 0xf6f6f2, head); box((.16, .08, .06), (.15, 0, -.02), 0xf09a30, head)
    for s in (-1, 1): box((.03, .04, .04), (.04, s * .07, .03), 0x111111, head)
    for s in (-1, 1): box((.04, .04, .26), (0, s * .1, .13), 0xf09a30, r)
    r["head"] = head.name; return r
def human(loc, rotz=0, shirt=0x3f78c4, pants=0x3a3f49, skin=0xd9a27a, hair=0x3a2418, hat=None):
    r = animal_base("human", loc, rotz)
    for s in (-1, 1): box((.2, .2, .85), (0, s * .13, .43), pants, r)
    box((.32, .56, .75), (0, 0, 1.22), shirt, r)
    arms = []
    for s in (-1, 1):
        sh = empty("arm", (0, s * .36, 1.52), r); box((.16, .16, .7), (0, 0, -.33), shirt, sh); box((.14, .14, .14), (0, 0, -.72), skin, sh); arms.append(sh)
    head = empty("head", (0, 0, 1.82), r); box((.36, .36, .38), (0, 0, 0), skin, head); box((.38, .38, .12), (-.01, 0, .18), hair, head)
    for s in (-1, 1): box((.03, .06, .06), (.18, s * .08, .03), 0x111111, head)
    box((.03, .1, .03), (.18, 0, -.09), 0x6a3a30, head)
    if hat: box((.6, .6, .05), (0, 0, .24), hat, head); box((.38, .38, .16), (0, 0, .32), hat, head)
    r["head"] = head.name; r["arms"] = [a.name for a in arms]; return r
def H(r): return bpy.data.objects[r["head"]]
def ARMS(r): return [bpy.data.objects[n] for n in r["arms"]]
def LEGS(r): return [bpy.data.objects[n] for n in r.get("legs", [])]

def bubble(body, loc, w=2.0, h=.6, size=.26, color=0x1a1a1e, bg=0xffffff, name="bubble"):
    e = empty(name, loc); c = e.constraints.new('TRACK_TO'); c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'; e["cam_track"] = 1
    box((w, h, .02), (0, 0, 0), bg, e, emit=.25); t = text(body, size, color, e, (0, 0, .03), name + "_t")
    obj(CONE4, (.24, .24, .28), (0, -h / 2 - .1, 0), bg, e, rot=(3.1416, 0, 0))
    return e
def sign(body, size, loc, rot, w, h, bg=0xffffff, fg=0x1a1a1e, parent=None, name="sign"):
    e = empty(name, loc, parent, rot); box((w, .06, h), (0, 0, 0), bg, e); t = text(body, size, fg, e, (0, -.04, 0), name + "_t"); t.rotation_euler = (1.5708, 0, 0); return e

# ---------------------------------------------------------------- world
box((600, 600, .1), (0, 0, -.05), 0x8ab85a, name="ground")
box((140, 4, .04), (30, 0, .02), 0xc8a878, name="road_dirt")
box((60, 7, .05), (62, 0, .03), 0x5a5c62, name="street"); box((60, 2.4, .2), (62, 4.6, .1), 0xd8d0c4); box((60, 2.4, .2), (62, -4.6, .1), 0xd8d0c4)
def tree(x, y, s=1, c=0x4f8a3a):
    box((.35 * s, .35 * s, 2.2 * s), (x, y, 1.1 * s), 0x6b4a33); obj(ICO, (2.6 * s, 2.6 * s, 2.4 * s), (x, y, 2.9 * s), c); obj(ICO, (1.6 * s, 1.6 * s, 1.5 * s), (x + .5 * s, y + .3 * s, 3.8 * s), 0x5a9a48)
for i in range(40):
    x, y = rnd.uniform(-90, 100), rnd.uniform(25, 90); tree(x, y, rnd.uniform(.8, 1.5), rnd.choice([0x4f8a3a, 0x3f7a38, 0x5a9a48]))
for i in range(14):
    x, y = rnd.uniform(-60, 90), rnd.uniform(-60, -25); tree(x, y, rnd.uniform(.8, 1.4))
# forest nation (west)
for i in range(30):
    tree(rnd.uniform(-75, -40), rnd.uniform(-5, 30), rnd.uniform(1, 1.6), rnd.choice([0x2f6a3a, 0x3f7a38]))
for (x, y, c) in [(-48, 8, 0xd64f4f), (-60, 18, 0x3f78c4), (-52, -2, 0xefc14d)]:
    box((.12, .12, 5), (x, y, 2.5), 0x6b6458); box((.04, 1.4, .9), (x, .75 + y, 4.5), c, emit=.1)
# barn
barn = empty("barn", (-11, 13, 0))
box((8, 10, 6), (0, 0, 3), 0xb8403a, barn); box((3, .1, 4), (0, -5.02, 2), 0x3a2a22, barn)
for s in (-1, 1): box((5.4, 10.6, .3), (s * 2.2, 0, 7.45), 0x5a5f6a, barn, rot=(0, s * .62, 0))
for k in range(6): box((7.6 - k * 1.3, 9.9, .5), (0, 0, 6.25 + k * .5), 0xb8403a, barn)
# farmhouse + porch
fh = empty("farmhouse", (7, 15, 0))
box((8, 6, 4), (0, 0, 2), 0xf2e6c8, fh)
for s in (-1, 1): box((4.8, 6.6, .25), (s * 2.1, 0, 5.15), 0x9a4f3a, fh, rot=(0, s * .55, 0))
for k in range(4): box((7.6 - k * 1.9, 5.9, .5), (0, 0, 4.25 + k * .5), 0xf2e6c8, fh)
box((1.2, .1, 2.2), (0, -3.02, 1.1), 0x6b4a33, fh); box((1.4, .1, 1), (-2.6, -3.02, 2.2), 0x9fd0e8, fh); box((1.4, .1, 1), (2.6, -3.02, 2.2), 0x9fd0e8, fh)
box((9, 3, .3), (0, -4.5, .15), 0xb8884a, fh)
for x in (-4.3, 4.3): box((.18, .18, 3), (x, -5.8, 1.5), 0xf2e6c8, fh)
box((9.2, 3.2, .2), (0, -4.5, 3.05), 0x9a4f3a, fh); box((9, .1, .1), (0, -5.85, 1), 0xf2e6c8, fh)
# pen fences
def fence(x0, y0, x1, y1, n):
    for i in range(n + 1):
        t = i / n; box((.14, .14, 1.2), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .6), 0xe8dcc0)
    L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0)
    for z in (.45, .95): box((L, .08, .1), ((x0 + x1) / 2, (y0 + y1) / 2, z), 0xe8dcc0, rot=(0, 0, a))
fence(-17, 0, -2, 0, 8); fence(-17, 0, -17, 8, 4); fence(-2, 0, -2, 5, 3)
# crops
for i in range(10):
    for j in range(16): obj(CONE, (.5, .5, .9), (-40 + j * 1.2, -18 + i * 1.4, .45), 0xd8b850)
# town: town hall, butcher, street sign, houses
th = empty("townhall", (62, 15, 0))
box((16, 10, 8), (0, 2, 4), 0xf2efe6, th); box((17, 11, .6), (0, 2, 8.3), 0xd8d4cc, th)
for i in range(6): obj(CYL, (.8, .8, 7), (-6.5 + i * 2.6, -3.6, 3.9), 0xf6f4f0, th)
for k in range(3): box((15 - k, 2.4 - k * .6, .3), (0, -4.6 - k * .0, .15 + k * .3), 0xd8d4cc, th).location = (0, -5.4 + k * .6, .15 + k * .3)
box((16.4, 1.6, .5), (0, -3.6, 7.6), 0xd8d4cc, th)
s_th = sign("TOWN HALL", .9, (0, -4.45, 7.6), (0, 0, 0), 6, 1.0, 0xd8d4cc, 0x2a2c32, th, "townhallsign")
pod = box((1.4, .9, 1.2), (62, 8.4, 1.5), 0x6b4a33, name="podium")
bt = empty("butcher", (46, 11, 0)); box((8, 6, 4.5), (0, 0, 2.25), 0xf0a79d, bt); box((8.4, 1.8, .2), (0, -3.6, 3.2), 0xd64f4f, bt, rot=(.25, 0, 0))
box((1.3, .1, 2.2), (1.6, -3.02, 1.1), 0x6b4a33, bt); box((3, .1, 1.4), (-1.8, -3.02, 1.8), 0x9fd0e8, bt)
sign("BUTCHER", .6, (0, -3.1, 4.0), (0, 0, 0), 4, .8, 0xffffff, 0xb8303a, bt, "butchersign")
closed = sign("CLOSED", .32, (1.6, -3.12, 1.6), (0, 0, 0), 1.2, .45, 0xd64f4f, 0xffffff, bt, "closedsign")
ss_ = empty("streetsign", (42, 3.6, 0)); obj(CYL, (.14, .14, 3.4), (0, 0, 1.7), 0x6a6e78, ss_); sign("MAIN ST", .32, (0, 0, 3.2), (0, 0, 0), 1.8, .45, 0x2a8a4a, 0xffffff, ss_, "mainst")
for i, (x, c) in enumerate([(72, 0xa9b4d8), (80, 0xeaa985), (88, 0xd8e4ec), (52, 0xf6b172)]):
    h = empty("house", (x, -13 if i < 3 else 13 + 6, 0), rot=(0, 0, 3.1416 if i < 3 else 0)); box((6, 6, 4), (0, 0, 2), c, h)
    for s in (-1, 1): box((3.6, 6.6, .25), (s * 1.6, 0, 4.95), 0x6b4a3a, h, rot=(0, s * .6, 0))
    for k in range(3): box((5.6 - k * 1.8, 5.9, .5), (0, 0, 4.25 + k * .5), c, h)
# feast table
tb = empty("table", (22, -8, 0)); box((10, 1.6, .1), (0, 0, .85), 0xf6f2ea, tb); box((10, 1.6, .05), (0, 0, .82), 0x9a6b42, tb)
for x in (-4.6, 4.6):
    for y in (-.6, .6): box((.12, .12, .8), (x, y, .4), 0x6b4a33, tb)
for i in range(9):
    obj(CYL, (.4, .4, .03), (-4 + i, 0, .92), 0xffffff, tb); obj(ICO, (.3, .3, .2), (-4 + i, 0, 1.0), [0xd64f4f, 0x7fbf4f, 0xefc14d][i % 3], tb)
box((1.6, 1, .8), (-6, -8, .4), 0xc8a070, name="haybench")

# ---------------------------------------------------------------- cast
ROO = chicken((-2, 0, 1.2), rotz=-1.5708, rooster=True)  # on fence post top, faces -Y (camera side)
hens = [chicken((-6 + i * .9, -2 - (i % 2) * .7, 0), rotz=rnd.uniform(-3, 3)) for i in range(5)]
cows = [cow((-14 + i * 3.2, 4.5, 0), rotz=-1.5708) for i in range(3)]
farmer = human((-8.5, -3.5, 0), rotz=1.5708, shirt=0x6a8a4a, pants=0x3a4a6a, hat=0xd8b878)
contract = sign("CONTRACT", .34, (0, -.0, 0), (0, 0, 0), 1.8, .9, 0xf6f2ea, 0x1a1a1e, None, "contract")
contract.parent = cows[1]; contract.location = (1.75, 0, 1.95); contract.rotation_euler = (0, 0, 1.5708)
dogo = dog((5.5, 9.8, .3), rotz=-1.9); owner = human((7.6, 7.3, 0), rotz=1.9, shirt=0xd86a5a, pants=0x4a3a2a, skin=0xb8805a, hair=0x2a1a12)
cato = cat((.8, 9.2, 1.06), rotz=-.4)
perch = empty("perch", (-5.5, 5.5, 0)); obj(CYL, (.1, .1, 1.6), (0, 0, .8), 0x6b4a33, perch); box((.7, .08, .08), (0, 0, 1.6), 0x6b4a33, perch)
parrot = bird((-5.5, 5.5, 1.6), rotz=-1.5708, c=0x3f9a48, beak=0x2a2a2a, headc=0xd64f4f, scale=1.3)
pig1 = pig((-6.9, 5.0, 0), rotz=-.6); vis_h = human((-4.2, 5.0, 0), rotz=3.1416 + .4, shirt=0x4fa28f)
crows = [bird((41.6 + i * .4, 3.6, 3.45), rotz=-1.5708 + (i - 1) * .2) for i in range(3)]
crow_ground = bird((43.3, 2.6, 0), rotz=2.4)
pig2 = pig((46.4, 6.0, 0), rotz=-1.5708); notdinner = sign("NOT DINNER", .26, (0, 0, 0), (0, 0, 0), 1.6, .5, 0xffffff, 0xd64f4f, None, "notdinner")
notdinner.parent = pig2; notdinner.location = (.9, 0, 1.3); notdinner.rotation_euler = (0, 0, 1.5708)
argue = [human((44.2, 5.0, 0), rotz=.2, shirt=0x3f78c4), human((48.6, 5.0, 0), rotz=2.9, shirt=0xefc14d, pants=0x5a4a3a, skin=0x8a5a3a, hair=0x1a1a1a)]
horse1 = horse((60.4, 9.6, .6), rotz=-1.5708); goat1 = goat((63.2, 9.6, .6), rotz=-1.5708); goose1 = goose((62, 8.6, 2.1), rotz=-1.5708)
crowd = []
pal = [0x3f78c4, 0xd64f4f, 0x4fa28f, 0xefc14d, 0xb8a2e6]
for i in range(6): crowd.append(human((56 + i * 2.2, 3 + (i % 2) * 1.2, 0), rotz=1.5708, shirt=pal[i % 5], skin=[0xd9a27a, 0x8a5a3a, 0xe8c09a][i % 3]))
crowd += [sheep((57.5, 1.4, 0), rotz=1.5708), cow((65, 1.2, 0), rotz=1.5708), pig((60.2, 1.4, 0), rotz=1.5708), dog((63, 2.6, 0), rotz=1.5708), sheep((67, 3, 0), rotz=1.5708)]
flock = [sheep((-30 + rnd.uniform(-6, 6), 2 + rnd.uniform(-5, 5), 0), rotz=0) for i in range(10)]
herd = [cow((-50 + i * 3, -10 + (i % 2) * 2, 0), rotz=0) for i in range(4)]
feast = [human((19, -9.4, 0), rotz=1.5708, shirt=0x6a8a4a, hat=0xd8b878), cow((21.2, -10.1, 0), rotz=1.5708), pig((23.4, -9.6, 0), rotz=1.5708),
         dog((25, -9.5, .2), rotz=1.5708), human((19.6, -6.6, 0), rotz=-1.5708, shirt=0xd86a5a, skin=0xb8805a), horse((22.6, -5.9, 0), rotz=-1.5708),
         goat((25.4, -6.6, 0), rotz=-1.5708), goose((17.4, -8, .8), rotz=0), cat((26.8, -8, .9), rotz=3.14)]
bubbles = {}
def B(key_, body, loc, w=2.2, size=.26): bubbles[key_] = bubble(body, loc, w=w, size=size, name="b_" + key_); return bubbles[key_]
B("rooster", "What day is it?", (-2, 0, 2.6), 2.4)
B("cow", "We want a contract.", (-7.8, 4.5, 3.2), 3.0)
B("dog", "I HATE the vet.", (5.5, 9.8, 1.9), 2.2)
B("cat", "...", (.8, 9.2, 1.9), .9, .4)
B("pig1", "OINK OINK", (-6.9, 5.0, 1.6), 1.8)
B("parrot", "He says: HELLO!", (-5.5, 5.5, 2.8), 2.4)
B("crow", "M - A - I - N", (42, 3.6, 4.5), 2.2)
B("argue", "Bacon?!", (46.4, 5, 2.8), 1.6, .3)
B("goose", "HONK! WE VOTE!", (62, 8.6, 3.8), 2.6)

# ---------------------------------------------------------------- animation
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FR[-1]
S = FR  # shot boundaries
for r in [ROO] + hens + cows + [farmer, dogo, owner, cato, parrot, pig1, vis_h, pig2, horse1, goat1, goose1] + crows + argue + crowd + feast:
    wobble(H(r), 1, FR[-1], amp=rnd.uniform(.06, .15), period=rnd.randint(50, 90), axis=2, phase=rnd.randint(0, 90))
for r in hens + [crow_ground]:
    bob(r, 1, FR[-1], amp=.04, period=16, phase=rnd.randint(0, 20))
# rooster "clears throat": head tilts at the line
h = H(ROO); krot(h, f_(3.6), (0, 0, 0)); krot(h, f_(4.2), (0, -.35, .3)); krot(h, f_(5.0), (0, .1, -.2)); krot(h, f_(6.0), (0, 0, 0))
# talking heads: nod during their bubble
def nod(r, a, b, amp=.12): wobble(H(r), a, b, amp=amp, period=10, axis=1)
nod(ROO, f_(4.2), f_(8.8)); nod(cows[1], f_(15.3), f_(18.3)); nod(dogo, f_(19.5), f_(22.8)); nod(pig1, f_(27.8), f_(30.5)); nod(parrot, f_(30.5), f_(33)); nod(goose1, f_(51.5), f_(57), .2)
for a in ARMS(farmer): krot(a, S[1], (0, 0, 0)); krot(a, f_(16), (0, 0, 0))
krot(ARMS(farmer)[1], f_(16.5), (-2.6, 0, 0)); krot(ARMS(farmer)[1], f_(18.8), (-2.6, 0, 0))
for i, a in enumerate(ARMS(argue[0]) + ARMS(argue[1])): wobble(a, S[4], S[5], amp=.9, period=14 + i * 3, axis=1)
for a in ARMS(owner): krot(a, S[2], (0, 0, 0))
# cat turns away
hc = H(cato); krot(hc, f_(23.2), (0, 0, .2)); krot(hc, f_(24.2), (0, 0, 2.2)); krot(hc, f_(27.3), (0, 0, 2.2))
# dog tail wag
tl = bpy.data.objects[dogo["tail"]]; wobble(tl, S[2], S[3], amp=.6, period=8, axis=2)
# flock walking (k6) and herd
for i, r in enumerate(flock):
    x0 = r.location.x; kloc(r, S[6], (x0, r.location.y, 0)); kloc(r, S[7], (x0 + 10, r.location.y + 2, 0)); bob(r, S[6], S[7], amp=.05, period=12, phase=i * 3)
    r.location.z = 0
for i, r in enumerate(herd):
    x0 = r.location.x; kloc(r, S[6], (x0, r.location.y, 0)); kloc(r, S[7], (x0 + 8, r.location.y, 0))
# pigs at the butcher sway sign
wobble(notdinner, S[4], S[5], amp=.12, period=30, axis=1)

# visibility of bubbles / props per shot
def rng_(i, a, b): return (f_(LINES[i][a][0] if a < 2 else a), f_(b))
vis(bubbles["rooster"], [(f_(4.4), S[1] - 1)])
vis(bubbles["cow"], [(f_(15.4), S[2] - 1)])
vis(bubbles["dog"], [(f_(19.4), f_(22.8))]); vis(bubbles["cat"], [(f_(24.6), S[3] - 1)])
vis(bubbles["pig1"], [(f_(27.6), f_(30.2))]); vis(bubbles["parrot"], [(f_(30.4), f_(33.0))]); vis(bubbles["crow"], [(f_(33.4), S[4] - 1)])
vis(bubbles["argue"], [(f_(42.2), S[5] - 1)]); vis(bubbles["goose"], [(f_(47.5), S[6] - 1)])
vis(closed, [(S[4] + 40, S[5] - 1)])

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 32; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36
cam = bpy.data.objects.new("Cam", cam_d); col.objects.link(cam); sc.camera = cam
tgt = empty("CamTarget"); tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
for e in bubbles.values(): e.constraints[0].target = cam
SHOTS = [  # (frame a, frame b, cam_from, cam_to, tgt_from, tgt_to)
    (S[0], f_(3.6), (-40, -40, 30), (-10, -14, 8), (-6, 8, 2), (-2, 2, 1.5)),
    (f_(3.6), S[1], (-.2, -3.6, 2.2), (-.6, -3.2, 2.1), (-2, 0, 1.75), (-2, 0, 1.85)),
    (S[1], f_(15.2), (-2, -14, 6), (-4, -12, 5), (-9, 3, 1.2), (-9, 4, 1.4)),
    (f_(15.2), S[2], (-3.5, -3.5, 2.8), (-4.5, -3.2, 2.6), (-8, 4.5, 2), (-8, 4.5, 2.1)),
    (S[2], f_(22.9), (2.6, 3.6, 2.5), (2.9, 3.9, 2.4), (6.0, 9.2, 1.3), (6.0, 9.2, 1.3)),
    (f_(22.9), S[3], (-1.2, 5.4, 2.2), (-1.0, 5.7, 2.1), (.8, 9.2, 1.4), (.8, 9.2, 1.4)),
    (S[3], f_(33.1), (-5.5, -3.0, 2.6), (-5.5, -2.4, 2.5), (-5.5, 5.2, 1.5), (-5.5, 5.2, 1.6)),
    (f_(33.1), S[4], (43.2, -.6, 3.4), (43.0, -.2, 3.5), (42, 3.6, 3.6), (42, 3.6, 3.7)),
    (S[4], f_(41.9), (45, -6, 4.5), (46, -4.5, 3.8), (46, 9, 2.2), (46, 8, 2.0)),
    (f_(41.9), S[5], (49.4, 0.6, 2.3), (48.8, 1.2, 2.3), (46.4, 5.6, 1.5), (46.4, 5.6, 1.5)),
    (S[5], f_(51.4), (62, -12, 9), (62, -8, 6.5), (62, 12, 4), (62, 10, 3)),
    (f_(51.4), S[6], (60, 1.5, 3.2), (60.5, 2.5, 3.0), (62, 8.6, 2.4), (62, 8.6, 2.6)),
    (S[6], S[7], (-10, -55, 40), (20, -60, 55), (-30, 5, 0), (20, 10, 0)),
    (S[7], f_(71), (16, -18, 5), (17, -16, 4.5), (22, -8, 1), (22, -8, 1.2)),
    (f_(71), FR[-1], (20, -16, 6), (40, -70, 60), (22, -8, 1), (30, 10, 0)),
]
for (a, b, c0, c1, t0, t1) in SHOTS:
    kloc(cam, a, c0); kloc(cam, b - 1, c1); kloc(tgt, a, t0); kloc(tgt, b - 1, t1)
for o in (cam, tgt):
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.easing = 'AUTO'
        ends = [b - 1 for (a, b, *_ ) in SHOTS]
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in ends: kp.interpolation = 'CONSTANT'
# ---------------------------------------------------------------- light, world, looks
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); col.objects.link(sun)
sun.data.energy = 3.5; sun.data.angle = .2; sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
def wcol(f, hexc, strength):
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    bg.inputs[0].default_value = tuple(lin(((hexc >> s) & 255) / 255) for s in (16, 8, 0)) + (1,); bg.inputs[1].default_value = strength
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
def scol(f, hexc, e):
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    sun.data.color = tuple(lin(((hexc >> s) & 255) / 255) for s in (16, 8, 0)); sun.data.energy = e
    sun.data.keyframe_insert("color", frame=f); sun.data.keyframe_insert("energy", frame=f)
wcol(1, 0xf0b890, .9); scol(1, 0xffc890, 2.6); wcol(f_(3.5), 0xf0b890, .9); scol(f_(3.5), 0xffc890, 2.6)
wcol(S[1], 0x9cc4ec, 1.0); scol(S[1], 0xfff0e0, 3.6); wcol(S[7] - 1, 0x9cc4ec, 1.0); scol(S[7] - 1, 0xfff0e0, 3.6)
wcol(S[7], 0xf8c890, 1.0); scol(S[7], 0xffc080, 3.2); wcol(FR[-1], 0xf0a878, 1.0); scol(FR[-1], 0xffb070, 3.0)
for fc in fcurves_of(sun.data) + (list(w.node_tree.animation_data.action.fcurves) if False else []):
    pass
# ---------------------------------------------------------------- render settings
r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = 100
try: sc.eevee.taa_render_samples = 24
except Exception: pass
try: sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
except Exception: pass
r.filepath = OUT_DIR + "\\render\\smart_blender.mp4"
ok = "ffmpeg"
try:
    try: r.image_settings.media_type = 'VIDEO'
    except Exception: pass
    r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'; r.ffmpeg.ffmpeg_preset = 'GOOD'; r.ffmpeg.audio_codec = 'NONE'
except Exception as ex:
    ok = "png:" + str(ex); r.image_settings.file_format = 'JPEG'; r.filepath = OUT_DIR + "\\render\\frames\\f_"
bpy.ops.wm.save_as_mainfile(filepath=OUT_DIR + "\\smart.blend")
result = {"objects": len(bpy.data.objects), "frames": FR[-1], "out": ok, "shots": FR}
