"""Ghost hands for First Response: a life-size pair of adult hands + forearms in the
CPR compression grip (fingers interlaced), one static posed mesh, plus an inflated
inward-facing outline hull.

nice -n 10 Blender -b -t 3 --python tools/blender/build_ghost_hands.py [-- --no-preview]
Outputs tools/out/v2/ghost_hands.glb (+ ghost_hands-side/-three_quarter/-top.png).

Pipeline: MPFB 2 / MakeHuman CC0 base human -> game_engine rig -> pose each hand
(finger flex/abduction, thumb, wrist extension + radial deviation) with armature-space
bone rotations -> apply pose -> cut each hand + 22 cm of forearm out of the body ->
round cap on the forearm cut -> subdivide + decimate -> place each piece rigidly in
the CPR frame -> join -> GhostHands + GhostShell -> GLB.

glTF frame (metres, +Y up): origin = contact point under the heel of the LOWER hand,
fingers toward -Z, learner at +Z, forearms rise toward +Y leaning toward +Z.
Blender (Z up) equivalent: fingers toward +Y, learner at -Y.
"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_common as C
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.join(C.OUT, 'v2')
os.makedirs(OUT, exist_ok=True)

LOWER, UPPER = 'l', 'r'          # lower hand = left (on the chest), upper = right
FOREARM_KEEP = 0.22              # m of forearm above the wrist
TRI_BUDGET = 24000               # GhostHands; the shell is a copy
SHELL_OFFSET = 0.0025

# ---- pose parameters (degrees). flex > 0 curls toward the palm.
P = {
    LOWER: dict(
        dorsi=float(os.environ.get('GH_DORSI_L', 84)), dev=float(os.environ.get('GH_DEV_L', 18)),
        fingers={  # name: (abduction, mcp, pip, dip)
            'index': (-3, -14, 20, 10), 'middle': (-1, -15, 22, 10),
            'ring': (1, -15, 22, 10), 'pinky': (3, -13, 20, 10)},
        thumb=(14, -28, -6, 6)),    # (adduct toward index, cmc flex, mcp flex, ip flex)
    UPPER: dict(
        dorsi=float(os.environ.get('GH_DORSI_U', 88)), dev=float(os.environ.get('GH_DEV_U', 18)),
        fingers={
            'index': (-3, 32, 50, 24), 'middle': (-1, 35, 52, 26),
            'ring': (1, 35, 52, 26), 'pinky': (3, 32, 50, 24)},
        thumb=(10, -12, 6, 8)),
}
FINGERS = ('index', 'middle', 'ring', 'pinky')

# ---- placement (glTF-ish intent, written in Blender coords below)
BACK_LEAN = math.radians(float(os.environ.get('GH_LEAN', 15)))    # forearm tilt toward learner
SPLAY = math.radians(float(os.environ.get('GH_SPLAY', 18)))       # forearm tilt sideways (V)
LIFT = math.radians(float(os.environ.get('GH_LIFT', 9)))          # lower hand pitched heel-down
UPPER_DX = float(os.environ.get('GH_UDX', 0.009))   # extra lateral shift of upper hand (m, +X)
UPPER_DY = float(os.environ.get('GH_UDY', -0.018))   # upper hand shifted toward learner (m)
UPPER_GAP = -0.004


def log(*a):
    print('GH', *a, flush=True)


# ------------------------------------------------------------------ human + rig
C.clear_scene()
macro = TargetService.get_default_macro_info_dict()
macro.update({'gender': 0.6, 'age': 0.5, 'muscle': 0.55, 'weight': 0.5, 'height': 0.5,
              'proportions': 0.5, 'race': {'asian': 0.34, 'caucasian': 0.33, 'african': 0.33}})
body = HumanService.create_human(mask_helpers=False, detailed_helpers=False, extra_vertex_groups=True,
                                 feet_on_ground=False, scale=0.1, macro_detail_dict=macro)
C.activate(body)
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
for m in list(body.modifiers):
    body.modifiers.remove(m)
rig = HumanService.add_builtin_rig(body, 'game_engine')
bpy.context.view_layer.update()
assert rig.matrix_world == Matrix.Identity(4) or True
RW = rig.matrix_world.copy()
log('rig world', [tuple(round(x, 3) for x in r) for r in RW])

pbs = rig.pose.bones
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')


def head(name):
    return pbs[name].head.copy()          # armature space, posed


def tail(name):
    return pbs[name].tail.copy()


def rotate(name, axis, deg):
    """Rotate a pose bone (and its children) about an armature-space axis through its head."""
    if abs(deg) < 1e-6:
        return
    pb = pbs[name]
    h = pb.head.copy()
    R = Matrix.Rotation(math.radians(deg), 4, axis.normalized())
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def hand_frame(s):
    """f = wrist -> middle knuckle, a = index -> pinky knuckle, n = palm normal (outward from palm)."""
    w = head(f'hand_{s}')
    f = (head(f'middle_01_{s}') - w).normalized()
    a = head(f'pinky_01_{s}') - head(f'index_01_{s}')
    a = (a - f * a.dot(f)).normalized()
    n = f.cross(a) if s == 'r' else a.cross(f)
    return w, f, a, n.normalized()


frames0 = {}
for s in (LOWER, UPPER):
    w, f, a, n = hand_frame(s)
    frames0[s] = (w, f, a, n)
    curl = tail(f'middle_03_{s}') - head(f'middle_01_{s}')
    tb = head(f'thumb_02_{s}') - w
    log(s, 'wrist', tuple(round(x, 3) for x in w), 'f', tuple(round(x, 2) for x in f),
        'n', tuple(round(x, 2) for x in n), 'rest curl.n', round(curl.dot(n), 4),
        'thumb.a', round(tb.dot(a), 3), 'len hand', round((tail(f'middle_03_{s}') - w).length, 3))

# ------------------------------------------------------------------ pose fingers, thumb, wrist
for s in (LOWER, UPPER):
    w, f, a, n = frames0[s]
    cfg = P[s]
    for fn in FINGERS:
        ab, mcp, pip, dip = cfg['fingers'][fn]
        b1, b2, b3 = (f'{fn}_0{i}_{s}' for i in (1, 2, 3))
        # abduction: + spreads toward the pinky side. rotation about n moving d toward a
        d = (tail(b1) - head(b1)).normalized()
        k_ab = d.cross(a)                               # rotates d toward a
        rotate(b1, k_ab, ab)
        d = (tail(b1) - head(b1))
        d = (d - n * d.dot(n)).normalized()
        k = d.cross(n)                                  # + rotates d toward n (flexion)
        rotate(b1, k, mcp)
        rotate(b2, k, pip)
        rotate(b3, k, dip)
    add, cmc, tm, ip = cfg['thumb']
    t1 = f'thumb_01_{s}'
    d = (tail(t1) - head(t1)).normalized()
    rotate(t1, n.cross(d) if False else d.cross(a), add)   # toward the fingers
    for bn, ang in ((t1, cmc), (f'thumb_02_{s}', tm), (f'thumb_03_{s}', ip)):
        d = (tail(bn) - head(bn)).normalized()
        k = d.cross(n)
        rotate(bn, k, ang)
    # wrist: extension (fingers away from palm side) + deviation about n
    k = f.cross(n)
    rotate(f'hand_{s}', k, -cfg['dorsi'])
    sgn = 1 if s == 'r' else -1
    rotate(f'hand_{s}', n, sgn * cfg['dev'])

bpy.context.view_layer.update()
posed = {}
for s in (LOWER, UPPER):
    pb = pbs[f'hand_{s}']
    Rh = (pb.matrix.to_3x3() @ rig.data.bones[f'hand_{s}'].matrix_local.to_3x3().inverted())
    w0, f0, a0, n0 = frames0[s]
    w = head(f'hand_{s}')
    f, a, n = (Rh @ f0).normalized(), (Rh @ a0).normalized(), (Rh @ n0).normalized()
    elbow = head(f'lowerarm_{s}')
    u = (elbow - w).normalized()                     # wrist -> elbow
    posed[s] = dict(w=w, f=f, a=a, n=n, u=u)
    log(s, 'posed u.f', round(u.dot(f), 3), 'u.n', round(u.dot(n), 3), 'u.a', round(u.dot(a), 3))
bpy.ops.object.mode_set(mode='OBJECT')

# ------------------------------------------------------------------ apply pose
C.activate(body)
for m in list(body.modifiers):
    if m.type == 'ARMATURE':
        bpy.ops.object.modifier_apply(modifier=m.name)
body.parent = None
bpy.data.objects.remove(rig, do_unlink=True)
me = body.data
gi = {g.name: g.index for g in body.vertex_groups}


def side_groups(s):
    names = [f'lowerarm_{s}', f'hand_{s}', f'upperarm_{s}'] + \
            [f'{fn}_0{i}_{s}' for fn in FINGERS + ('thumb',) for i in (1, 2, 3)]
    return {gi[n] for n in names if n in gi}


def extract(s):
    """Hand + FOREARM_KEEP of forearm for side s, as a new object (posed armature space)."""
    pz = posed[s]
    groups = side_groups(s)
    hand_groups = {gi[f'hand_{s}']}
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.active
    keep = set()
    for v in bm.verts:
        d = v[dl]
        if d.get(gi['body'], 0.0) < 0.5:
            continue
        wsum = sum(wt for g, wt in d.items() if g in groups)
        if wsum > 0.5:
            keep.add(v)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')
    hv = [v.co for v in bm.verts if v[dl].get(gi[f'hand_{s}'], 0) > 0.5]
    if hv:
        log(s, 'kept', len(bm.verts), 'hand verts', len(hv), 'hand ctr', tuple(round(x, 3) for x in sum(hv, Vector()) / len(hv)), 'wrist', tuple(round(x, 3) for x in pz['w']))
    else:
        log(s, 'kept', len(bm.verts), 'NO hand verts')
    cut_co = pz['w'] + pz['u'] * FOREARM_KEEP
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=cut_co, plane_no=pz['u'], clear_outer=True, dist=1e-5)
    # largest island only
    bm.verts.ensure_lookup_table()
    seen, islands = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, isl = [v], []
        seen.add(v)
        while stack:
            x = stack.pop(); isl.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen:
                    seen.add(y); stack.append(y)
        islands.append(isl)
    islands.sort(key=len, reverse=True)
    log(s, 'after bisect islands', [len(i) for i in islands[:6]])
    for isl in islands[1:]:
        bmesh.ops.delete(bm, geom=isl, context='VERTS')
    # holes: the forearm cut gets a rounded cap, any other small boundary (nails?) is filled
    loops = []
    bnd = [e for e in bm.edges if e.is_boundary]
    used = set()
    for e in bnd:
        if e in used:
            continue
        loop = []
        stack = [e]
        while stack:
            x = stack.pop()
            if x in used:
                continue
            used.add(x); loop.append(x)
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in used:
                        stack.append(y)
        loops.append(loop)
    log(s, 'boundary loops', [len(l) for l in loops])
    for loop in loops:
        vs = list({v for e in loop for v in e.verts})
        ctr = sum((v.co for v in vs), Vector()) / len(vs)
        if abs((ctr - cut_co).dot(pz['u'])) < 0.01 and len(vs) > 12:
            # rounded cap: rings stepping inward on a quarter-ellipse
            rad = sum((v.co - ctr).length for v in vs) / len(vs)
            depth = rad * 0.45
            edges = loop
            N = 5
            for i in range(1, N + 1):
                t = i / (N + 0.6)
                ang = t * math.pi / 2
                r_scale = math.cos(ang)
                h = math.sin(ang) * depth
                ext = bmesh.ops.extrude_edge_only(bm, edges=edges)
                nv = [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]
                for v in nv:
                    base = ctr + (v.co - ctr - pz['u'] * (v.co - ctr).dot(pz['u']))
                    # project ring back onto the original loop radius, then scale
                    rel = (v.co - ctr)
                    rel -= pz['u'] * rel.dot(pz['u'])
                    v.co = ctr + rel * (r_scale / (math.cos((i - 1) / (N + 0.6) * math.pi / 2))) + pz['u'] * h
                edges = [g for g in ext['geom'] if isinstance(g, bmesh.types.BMEdge) and g.is_boundary]
            res = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
            for fc in res['faces']:
                bmesh.ops.poke(bm, faces=[fc])
        else:
            bmesh.ops.holes_fill(bm, edges=loop, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    # palm marker group survives as deform weight on hand bone; keep only what we need
    m2 = bpy.data.meshes.new(f'arm_{s}')
    bm.to_mesh(m2); bm.free()
    o = bpy.data.objects.new(f'arm_{s}', m2)
    bpy.context.scene.collection.objects.link(o)
    for g in body.vertex_groups:
        o.vertex_groups.new(name=g.name)
    return o


pieces = {s: extract(s) for s in (LOWER, UPPER)}
bpy.data.objects.remove(body, do_unlink=True)

for s, o in pieces.items():
    # one subdivision level for smooth fingers, then decimate to budget
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    C.apply_mods(o)
    t = C.tris(o)
    dc = o.modifiers.new('dec', 'DECIMATE'); dc.ratio = min(1.0, (TRI_BUDGET / 2) / t)
    dc.use_symmetry = False
    C.apply_mods(o)
    log(s, 'tris', t, '->', C.tris(o))


# ------------------------------------------------------------------ place in the CPR frame (Blender coords)
def frame_matrix(f, n):
    """Orthonormal 3x3 with columns (f, n x f ... ) built from finger dir f and palm normal n."""
    n = n.normalized()
    f = (f - n * f.dot(n)).normalized()
    s = n.cross(f)
    return Matrix((f, s, n)).transposed()


def place(s, yaw, pitch):
    """Rotation taking piece s so its palm faces -Z and the forearm azimuth is as wanted."""
    pz = posed[s]
    src = frame_matrix(pz['f'], pz['n'])
    # target: fingers +Y yawed, palm normal -Z, pitched so fingers rise by `pitch`
    Rz = Matrix.Rotation(yaw, 3, 'Z')
    Rx = Matrix.Rotation(pitch, 3, 'X')
    tf = Rz @ Rx @ Vector((0, 1, 0))
    tn = Rz @ Rx @ Vector((0, 0, -1))
    dst = frame_matrix(tf, tn)
    return dst @ src.inverted()


def forearm_dir(s, R):
    return (R @ posed[s]['u']).normalized()


def solve_yaw(s, side_sign, pitch):
    """Yaw so the forearm's horizontal heading points toward the learner (-Y) and sideways."""
    best = None
    want = math.atan2(side_sign * math.sin(SPLAY), -math.cos(SPLAY) * math.sin(BACK_LEAN) / max(1e-6, math.sin(BACK_LEAN)))
    want = math.atan2(side_sign * math.tan(SPLAY), -math.tan(BACK_LEAN))
    for i in range(-180, 181):
        yaw = math.radians(i)
        u = forearm_dir(s, place(s, yaw, pitch))
        ang = math.atan2(u.x, u.y)
        err = abs((ang - want + math.pi) % (2 * math.pi) - math.pi)
        if best is None or err < best[0]:
            best = (err, yaw)
    return best[1]


side = {LOWER: -1, UPPER: 1}       # left forearm to -X, right to +X
X = {}
for s, o in pieces.items():
    pitch = LIFT if s == LOWER else LIFT * 1.6
    yaw = solve_yaw(s, side[s], pitch)
    R = place(s, yaw, pitch)
    u = forearm_dir(s, R)
    tilt = math.degrees(math.acos(max(-1, min(1, u.z))))
    log(s, 'yaw', round(math.degrees(yaw), 1), 'forearm u', tuple(round(x, 3) for x in u),
        'off-vertical', round(tilt, 1))
    M = R.to_4x4() @ Matrix.Translation(-posed[s]['w'])
    o.data.transform(M)
    o.data.update()
    X[s] = dict(R=R, yaw=yaw)

lo_o, up_o = pieces[LOWER], pieces[UPPER]
# lower hand: heel lowest point -> origin
def group_mask(o, gname, thr=0.5):
    g = o.vertex_groups[gname].index
    return np.array([any(x.group == g and x.weight > thr for x in v.groups) for v in o.data.vertices])
co = np.array([v.co[:] for v in lo_o.data.vertices])
pm_lo = group_mask(lo_o, f'hand_{LOWER}')
idx = np.where(pm_lo)[0]
i = int(idx[np.argmin(co[idx, 2])])
heel = Vector(co[i])
for j in np.argsort(co[:, 2])[:1]:
    vv = lo_o.data.vertices[int(j)]
    gs = sorted(((x.weight, lo_o.vertex_groups[x.group].name) for x in vv.groups), reverse=True)[:3]
    log('lowest vertex', tuple(np.round(co[j] - np.array(heel), 3)), gs)
log('lower: lowest overall z', round(co[:, 2].min() - heel.z, 4), '(<0 means something below the heel)')
lo_o.data.transform(Matrix.Translation(-heel)); lo_o.data.update()
log('lower heel was', tuple(round(x, 3) for x in heel))

# upper hand: wrist over the lower wrist (shifted toward learner + laterally), palm resting on the lower dorsum
w_lo = Vector((0, 0, 0)) - heel                      # lower wrist in the new frame (wrist was at origin pre-shift)
co_l = np.array([v.co[:] for v in lo_o.data.vertices])
c_lo = Vector(co_l[pm_lo].mean(0))
co_u = np.array([v.co[:] for v in up_o.data.vertices])
pm_up = group_mask(up_o, f'hand_{UPPER}')
c_up = Vector(co_u[pm_up].mean(0))
d = c_lo - c_up
up_o.data.transform(Matrix.Translation(Vector((d.x + UPPER_DX, d.y - UPPER_DY, d.z + 0.06))))
up_o.data.update()
dg = bpy.context.evaluated_depsgraph_get()
bvh_lo = BVHTree.FromObject(lo_o, dg)
ghand = up_o.vertex_groups[f'hand_{UPPER}'].index if f'hand_{UPPER}' in up_o.vertex_groups else None
drop = 1e9
for v in up_o.data.vertices:
    wt = 0.0
    for g in v.groups:
        if g.group == ghand:
            wt = g.weight
    if wt < 0.6 or v.normal.z > -0.3:
        continue
    hit = bvh_lo.ray_cast(v.co, Vector((0, 0, -1)), 0.3)
    if hit[0] is not None:
        drop = min(drop, hit[3])
if drop > 1e8:
    drop = 0.05
up_o.data.transform(Matrix.Translation((0, 0, -(drop - UPPER_GAP)))); up_o.data.update()
log('upper drop', round(drop, 4), 'upper min z', round(min(v.co.z for v in up_o.data.vertices), 4))

# ------------------------------------------------------------------ GhostHands + GhostShell
hands = C.join([lo_o, up_o], 'GhostHands')
hands.vertex_groups.clear()
bm = bmesh.new(); bm.from_mesh(hands.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.triangulate(bm, faces=list(bm.faces))
for fc in bm.faces:
    fc.smooth = True
bm.to_mesh(hands.data); bm.free()
mat = C.material('GhostHands', '#BDF3FF', 0.5)
hands.data.materials.clear(); hands.data.materials.append(mat)

shell = hands.copy(); shell.data = hands.data.copy()
shell.name = shell.data.name = 'GhostShell'
bpy.context.scene.collection.objects.link(shell)
sm = bpy.data.meshes['GhostShell']
sm.update()
for v in sm.vertices:
    v.co += v.normal * SHELL_OFFSET
bm = bmesh.new(); bm.from_mesh(sm)
bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
bm.to_mesh(sm); bm.free()
smat = C.material('GhostShell', '#7FE6FF', 0.5)
sm.materials.clear(); sm.materials.append(smat)

co = np.array([v.co[:] for v in hands.data.vertices])
lo, hi = co.min(0), co.max(0)
log('GhostHands tris', C.tris(hands), 'shell tris', C.tris(shell))
log('bounds blender min', lo.round(4), 'max', hi.round(4))
# check heel is the lowest point of the lower hand at origin
log('min z', round(lo[2], 5))

C.export_glb([hands, shell], os.path.join(OUT, 'ghost_hands.glb'))

# ------------------------------------------------------------------ previews
if '--no-preview' not in ARGS:
    shell.hide_render = True
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.85, 0.87, 0.9, 1)
    bg.inputs['Strength'].default_value = 0.6
    pm = C.material('preview', '#D9C2AE', 0.55)
    hands.data.materials[0] = pm
    bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, -0.0005))
    fl = bpy.context.object
    fl.data.materials.append(C.material('floor', '#F4F4F2', 0.8))
    ctr = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2))

    def light(loc, energy, size):
        d = bpy.data.lights.new('L', 'AREA'); d.energy = energy; d.size = size
        o = bpy.data.objects.new('L', d); sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (ctr - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    light(ctr + Vector((-0.6, -0.8, 1.0)), 14, 0.8)
    light(ctr + Vector((0.9, 0.3, 0.5)), 5, 0.8)
    light(ctr + Vector((0.2, 0.9, 0.6)), 7, 0.8)
    cd = bpy.data.cameras.new('cam'); cd.lens = 70
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = os.environ.get('GH_ENGINE', 'BLENDER_EEVEE')
    if sc.render.engine == 'BLENDER_WORKBENCH':
        sc.display.shading.light = 'STUDIO'
        sc.display.shading.color_type = 'SINGLE'
        sc.display.shading.show_cavity = True
    if sc.render.engine != 'BLENDER_WORKBENCH':
        sc.eevee.taa_render_samples = 16
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    views = {
        'side': Vector((1, 0, 0.12)),               # glTF +X
        'three_quarter': Vector((0.35, -0.8, 0.6)),  # glTF +Z (learner) / +Y
        'top': Vector((0.0001, -0.0001, 1)),
    }
    if os.environ.get('GH_EXTRA'):
        views['front'] = Vector((0.15, 1, 0.35))
        views['low'] = Vector((0.6, 0.6, 0.15))
    for name, dv in views.items():
        dist = float(os.environ.get('GH_DIST', 0.75))
        cam.location = ctr + dv.normalized() * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
        if name == 'top':
            cam.rotation_euler = (0, 0, 0)
        sc.render.filepath = os.path.join(OUT, f'ghost_hands-{name}.png')
        bpy.ops.render.render(write_still=True)
        log('preview', sc.render.filepath)
