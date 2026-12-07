"""Build the CPR training manikin (torso + head) from an MPFB/MakeHuman base body.

nice -n 10 Blender -b -t 4 --python tools/blender/build_manikin.py
Outputs tools/out/manikin.glb, manikin.json, manikin_basecolor.png.

Pipeline: neutral average adult (MakeHuman CC0 base mesh) -> drop helper geometry ->
cut arms (vertical planes just past the deltoid) and legs (horizontal plane at the hips) ->
fill holes (eyes, mouth, cuts) -> voxel remesh into one watertight shell (closed, smooth
manikin face) -> round the cut caps -> decimate to budget -> blue training shorts band ->
lay supine, head toward -X, origin under the compression point -> bake colour x AO -> GLB.
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_common as C
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

TRI_BUDGET = 32000
SHOULDER_HALF = 0.218        # half width at the arm cut (m)
LENGTH = 0.86                # head top to hip cut (m)
VOXEL = 0.004

C.clear_scene()
macro = TargetService.get_default_macro_info_dict()
macro.update({'gender': 0.6, 'age': 0.5, 'muscle': 0.5, 'weight': 0.5, 'height': 0.5,
              'proportions': 0.5, 'cupsize': 0.3, 'firmness': 0.5,
              'race': {'asian': 0.34, 'caucasian': 0.33, 'african': 0.33}})
body = HumanService.create_human(mask_helpers=False, detailed_helpers=False, extra_vertex_groups=True,
                                 feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
C.activate(body)
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for m in list(body.modifiers):
    body.modifiers.remove(m)

me = body.data
gi = {g.name: g.index for g in body.vertex_groups}
def in_group(v, name):
    return any(g.group == gi[name] and g.weight > 0.5 for g in v.groups)

tips = [v.co.copy() for v in me.vertices if in_group(v, 'nippleTip')]
z_nip = sum(p.z for p in tips) / len(tips)
y_nip = sum(p.y for p in tips) / len(tips)
cy = sum(v.co.y for v in me.vertices) / len(me.vertices)
front = -1 if y_nip < cy else 1        # MakeHuman faces -Y
z_top = max(v.co.z for v in me.vertices if in_group(v, 'body'))
z_cut = z_top - LENGTH
print('LANDMARKS nipple z', round(z_nip, 3), 'top', round(z_top, 3), 'cut', round(z_cut, 3), 'front', front)

bm = bmesh.new(); bm.from_mesh(me)
dl = bm.verts.layers.deform.active
def under_arm(co):  # inner upper arm hanging below the armpit
    return abs(co.x) > 0.176 and z_nip - 0.22 < co.z < z_nip + 0.05
drop = [v for v in bm.verts if v[dl].get(gi['body'], 0.0) < 0.5 or v[dl].get(gi['genitals'], 0.0) > 0.5
        or under_arm(v.co)]
bmesh.ops.delete(bm, geom=drop, context='VERTS')
for co, no in (((SHOULDER_HALF, 0, 0), (1, 0, 0)), ((-SHOULDER_HALF, 0, 0), (-1, 0, 0)), ((0, 0, z_cut), (0, 0, -1))):
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
# drop any floating islands (e.g. fragments of the hands that were inside the cut)
bm.verts.ensure_lookup_table()
seen, islands = set(), []
for v in bm.verts:
    if v in seen:
        continue
    stack, isl = [v], []
    seen.add(v)
    while stack:
        a = stack.pop(); isl.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen:
                seen.add(b); stack.append(b)
    islands.append(isl)
islands.sort(key=len, reverse=True)
for isl in islands[1:]:
    bmesh.ops.delete(bm, geom=isl, context='VERTS')
res = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bm, faces=res['faces'])
cap_pts = []
for f in res['faces']:
    if f.calc_center_median().z < z_nip + 0.15:      # body cuts only, not eyes/mouth
        cap_pts += [v.co.copy() for v in f.verts]
bm.to_mesh(me); bm.free()
print('after cut', len(me.vertices), 'islands dropped', len(islands) - 1)

# one watertight smooth shell
r = body.modifiers.new('remesh', 'REMESH')
r.mode = 'VOXEL'; r.voxel_size = VOXEL; r.adaptivity = 0.0; r.use_smooth_shade = True
C.apply_mods(body)
print('remeshed tris', C.tris(body))

# round the cut caps: smooth weight falls off with distance from each cut plane
vg = body.vertex_groups.new(name='caps')
from mathutils.kdtree import KDTree
kd = KDTree(len(cap_pts))
for i, p in enumerate(cap_pts):
    kd.insert(p, i)
kd.balance()
for v in me.vertices:
    d = kd.find(v.co)[2]
    if v.co.z - z_cut < 0.03:          # keep the flat hip base rounded only slightly
        d = max(d, 0.03)
    w = max(0.0, 1.0 - d / 0.05)
    if w > 0:
        vg.add([v.index], w * w, 'REPLACE')
s = body.modifiers.new('caps', 'SMOOTH'); s.vertex_group = 'caps'; s.factor = 1.0; s.iterations = 40
s2 = body.modifiers.new('plastic', 'SMOOTH'); s2.factor = 0.5; s2.iterations = 7
C.apply_mods(body)

d = body.modifiers.new('dec', 'DECIMATE')
d.ratio = min(1.0, TRI_BUDGET / C.tris(body))
C.apply_mods(body)
body.vertex_groups.clear()

# materials: plastic skin + sky-blue training shorts below the waistband
skin = C.material('ManikinSkin', '#E8C9A8', 0.55)
shorts = C.material('ManikinShorts', '#7EC8F0', 0.72)
me.materials.append(skin); me.materials.append(shorts)
z_band = z_cut + 0.135
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                       plane_co=(0, 0, z_band), plane_no=(0, 0, 1), dist=1e-5)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
for f in bm.faces:
    f.material_index = 1 if f.calc_center_median().z < z_band else 0
    f.smooth = True
bm.to_mesh(me); bm.free()

# lay supine: head -> -X, front -> +Z, origin under compression point
z_cp = z_nip - 0.012
rot = Matrix(((0, 0, -1), (1, 0, 0), (0, front, 0)))
if rot.determinant() < 0:
    rot[1] = -rot[1]
M1 = rot.to_4x4() @ Matrix.Translation((0, 0, -z_cp))
me.transform(M1)
minz = min(v.co.z for v in me.vertices)
M2 = Matrix.Translation((0, 0, -minz))
me.transform(M2)
me.update()

# training-manikin landmarks: small embossed nipples with a soft rosy areola tint
# (baked into the colour texture through a colour attribute)
L = [p for p in tips if p.x > 0]; R = [p for p in tips if p.x <= 0]
marks = [M2 @ M1 @ (sum(g, Vector()) / len(g)) for g in (L, R) if g]
base = C.lin('#E8C9A8'); rosy = C.lin('#D6A38C')
attr = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
for v in me.vertices:
    t = 0.0
    for mk in marks:
        d = (Vector((v.co.x, v.co.y)) - Vector((mk.x, mk.y))).length
        if d < 0.022 and v.normal.z > 0.3:
            t = max(t, min(1.0, (0.022 - d) / 0.004))
        if d < 0.009 and v.normal.z > 0.3:
            v.co += v.normal * 0.0022 * (1 - (d / 0.009) ** 2) ** 2
    attr.data[v.index].color = tuple(base[i] * (1 - t) + rosy[i] * t for i in range(3)) + (1.0,)
me.update()
nt = skin.node_tree
a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'
nt.links.new(a.outputs['Color'], C.principled(skin).inputs['Base Color'])
body.name = 'Manikin'; me.name = 'Manikin'

C.smart_uv(body, angle=66, margin=0.004)
img = C.bake_colour_ao(body, 'manikin', size=1024, samples=32, ao_dist=0.10, ao_mix=0.5)

# measurements (Blender coords; glTF = (x, z, -y))
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
hit = bvh.ray_cast(Vector((0, 0, 2.0)), Vector((0, 0, -1)))
chest = hit[0].z
xs = [v.co for v in me.vertices]
lo = Vector((min(p.x for p in xs), min(p.y for p in xs), min(p.z for p in xs)))
hi = Vector((max(p.x for p in xs), max(p.y for p in xs), max(p.z for p in xs)))
info = {
    'node': 'Manikin',
    'units': 'metres, glTF +Y up',
    'origin': 'floor plane directly beneath the compression point (lower half of sternum, midline)',
    'chest_surface_height_at_origin_m': round(chest, 4),
    'bbox_min_m': [round(lo.x, 4), round(lo.z, 4), round(-hi.y, 4)],
    'bbox_max_m': [round(hi.x, 4), round(hi.z, 4), round(-lo.y, 4)],
    'length_head_to_hips_m': round(hi.x - lo.x, 4),
    'shoulder_width_m': round(hi.y - lo.y, 4),
    'triangles': C.tris(body),
    'head_direction': '-X',
    'face_direction': '+Y (supine)',
    'materials': ['ManikinSkin #E8C9A8 r0.55 m0', 'ManikinShorts #7EC8F0 r0.72 m0'],
    'source': 'MPFB 2 / MakeHuman CC0 base mesh, macro gender 0.6 age 0.5 muscle 0.5 weight 0.5',
}
print('INFO', json.dumps(info))
with open(os.path.join(C.OUT, 'manikin.json'), 'w') as f:
    json.dump(info, f, indent=2)
for mt in body.data.materials:
    for n in [n for n in mt.node_tree.nodes if n.type == 'ATTRIBUTE']:
        mt.node_tree.nodes.remove(n)
while me.color_attributes:
    me.color_attributes.remove(me.color_attributes[0])
C.export_glb([body], os.path.join(C.OUT, 'manikin.glb'))
