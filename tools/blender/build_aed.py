"""Generic AED TRAINER case (no brand, no text). ~0.28 W x 0.09 D x 0.24 H m.

nice -n 10 Blender -b -t 4 --python tools/blender/build_aed.py
Blender axes: X width, Y depth (face panel toward -Y = glTF +Z), Z up. Origin bottom centre.
Rugged bevelled lime shell with a bumper belt, light grey face panel (upper area left clear
for the Lens's own label), big power button with embossed symbol, orange shock button,
speaker grille, status LED, pads connector socket on top, tube carry handle, rubber feet.
Colours + ambient occlusion are baked into one 1k base-colour texture shared by two
materials (hard plastic, soft rubber).
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_common as C

W, D, HS = 0.28, 0.09, 0.212   # shell size; handle brings total to 0.24
Z0 = 0.004                      # feet height
FY = -D / 2                     # front face plane

C.clear_scene()
PAL = {  # name: (hex, roughness, group)
    'shell':  ('#C8F04A', 0.45, 'plastic'),
    'bumper': ('#A9DC3A', 0.72, 'rubber'),
    'panel':  ('#D9DEE3', 0.5, 'plastic'),
    'power':  ('#4FD96A', 0.35, 'plastic'),
    'shock':  ('#FFA43A', 0.35, 'plastic'),
    'white':  ('#F6F8FA', 0.4, 'plastic'),
    'socket': ('#9EA6B0', 0.6, 'rubber'),
    'led':    ('#7CF2FF', 0.2, 'plastic'),
}
M = {k: C.material('aed_' + k, v[0], v[1]) for k, v in PAL.items()}
parts = []


def finish(o, mat, bev=None, segs=3, angle=40, smooth=35):
    if bev:
        C.bevel(o, bev, segs, angle=angle)
    o.data.materials.clear()
    o.data.materials.append(M[mat])
    C.apply_mods(o)
    C.smooth_by_angle(o, smooth)
    parts.append(o)
    return o


def rbox(size, loc, mat, bev, segs=3, angle=40):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, mat, bev, segs, angle)


def disc(r, depth, loc, mat, bev, verts=40, rot=(math.radians(90), 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object
    bpy.ops.object.transform_apply(rotation=True)
    return finish(o, mat, bev, 2, 40)


# ---- shell + bumper belt + rear half
zc = Z0 + HS / 2
rbox((W, D, HS), (0, 0, zc), 'shell', 0.022, 5, 30)
rbox((W + 0.008, 0.022, HS + 0.008), (0, 0.006, zc), 'bumper', 0.014, 4, 30)
# raised lip framing the face panel
rbox((0.236, 0.006, 0.178), (0, FY - 0.001, Z0 + 0.104), 'shell', 0.006, 3, 30)
# face panel
PZ = Z0 + 0.104
rbox((0.222, 0.006, 0.164), (0, FY - 0.003, PZ), 'panel', 0.005, 3, 30)
PF = FY - 0.006                 # panel front plane

# ---- power button (big, lower left) with bezel and embossed power symbol
bx, bz = -0.058, Z0 + 0.062
disc(0.030, 0.004, (bx, PF - 0.001, bz), 'white', 0.0015, 48)
disc(0.024, 0.010, (bx, PF - 0.005, bz), 'power', 0.003, 48)
ICON_Y = PF - 0.0105
bpy.ops.mesh.primitive_torus_add(major_radius=0.0105, minor_radius=0.0018, major_segments=28, minor_segments=6,
                                 location=(bx, ICON_Y, bz), rotation=(math.radians(90), 0, 0))
t = bpy.context.object
bpy.ops.object.transform_apply(rotation=True)
bm = bmesh.new(); bm.from_mesh(t.data)
gap = [v for v in bm.verts if (v.co.z > 0.0035 and abs(v.co.x) < 0.0062)]
bmesh.ops.delete(bm, geom=gap, context='VERTS')
bm.to_mesh(t.data); bm.free()
finish(t, 'white')
rbox((0.0036, 0.0036, 0.013), (bx, ICON_Y, bz + 0.0085), 'white', 0.0012, 2)

# ---- shock button (orange, lower right of centre) with embossed bolt
sx_, sz_ = 0.028, Z0 + 0.062
disc(0.024, 0.004, (sx_, PF - 0.001, sz_), 'white', 0.0015, 40)
disc(0.019, 0.009, (sx_, PF - 0.0045, sz_), 'shock', 0.003, 40)
bolt = [(-0.002, 0.011), (0.006, 0.011), (0.001, 0.002), (0.006, 0.002), (-0.004, -0.012),
        (-0.0005, -0.002), (-0.0055, -0.002)]
bm = bmesh.new()
vs = [bm.verts.new((sx_ + x, ICON_Y + 0.0012, sz_ + z)) for x, z in bolt]
f = bm.faces.new(vs)
ex = bmesh.ops.extrude_face_region(bm, geom=[f])
for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]:
    v.co.y -= 0.0018
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('bolt'); bm.to_mesh(me); bm.free()
bo = bpy.data.objects.new('bolt', me); bpy.context.collection.objects.link(bo)
finish(bo, 'white', 0.0004, 1, 60, 20)

# ---- speaker grille (right) + status LED
for i in range(5):
    rbox((0.004, 0.003, 0.038), (0.074 + i * 0.008, PF - 0.0008, Z0 + 0.062), 'socket', 0.0017, 2)
disc(0.0035, 0.003, (-0.094, PF - 0.0012, Z0 + 0.112), 'led', 0.001, 16)
disc(0.0035, 0.003, (-0.082, PF - 0.0012, Z0 + 0.112), 'white', 0.001, 16)
# thin divider ridge between the clear label area (above) and the controls (below)
rbox((0.19, 0.002, 0.003), (0, PF - 0.0008, Z0 + 0.104), 'white', 0.0009, 2)

# ---- pads connector socket on top, right of the handle
TOP = Z0 + HS
rbox((0.058, 0.044, 0.014), (0.088, 0.0, TOP + 0.003), 'panel', 0.004, 3)
rbox((0.040, 0.026, 0.006), (0.088, 0.0, TOP + 0.0085), 'socket', 0.003, 3)   # recessed opening (darker)
for dx in (-0.008, 0.0, 0.008):
    disc(0.0022, 0.004, (0.088 + dx, 0.0, TOP + 0.0108), 'white', 0.0006, 12, rot=(0, 0, 0))
# small lime key tab beside the socket (shows the plug orientation)
rbox((0.006, 0.010, 0.004), (0.088 + 0.026, 0.0, TOP + 0.011), 'shock', 0.0012, 2)

# ---- carry handle: tube arch on two bosses
hx0, hx1, hz = -0.092, 0.040, TOP + 0.010
for x in (hx0, hx1):
    rbox((0.030, 0.034, 0.012), (x, 0.0, TOP + 0.002), 'bumper', 0.004, 3)
cu = bpy.data.curves.new('handle', 'CURVE'); cu.dimensions = '3D'
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3)
pts = [(hx0, 0, TOP + 0.004), (hx0 + 0.012, 0, hz), (hx1 - 0.012, 0, hz), (hx1, 0, TOP + 0.004)]
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
cu.bevel_depth = 0.0075; cu.bevel_resolution = 3; cu.resolution_u = 8; cu.use_fill_caps = True
ho = bpy.data.objects.new('handle', cu); bpy.context.collection.objects.link(ho)
C.activate(ho); bpy.ops.object.convert(target='MESH')
ho = bpy.context.object
ho.scale = (1, 1.6, 1); bpy.ops.object.transform_apply(scale=True)  # flattened grip
finish(ho, 'bumper', None, smooth=60)

# ---- rubber feet
for x in (-0.11, 0.11):
    for y in (-0.025, 0.025):
        disc(0.010, Z0 + 0.002, (x, y, (Z0 + 0.002) / 2), 'socket', 0.0012, 16, rot=(0, 0, 0))

aed = C.join(parts, 'AEDTrainer')
mn = min(v.co.z for v in aed.data.vertices)
aed.data.transform(Matrix.Translation((0, 0, -mn)))
print('AED tris', C.tris(aed), 'dims', tuple(round(x, 4) for x in aed.dimensions))

C.smart_uv(aed, angle=50, margin=0.004)
img = C.bake_colour_ao(aed, 'aed_trainer', size=1024, samples=48, ao_dist=0.03, ao_mix=0.55)

# collapse to two materials sharing the baked texture
final = {}
for g, rough in (('plastic', 0.42), ('rubber', 0.72)):
    m = C.material('AED_' + g.capitalize(), '#FFFFFF', rough)
    nt = m.node_tree
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], C.principled(m).inputs['Base Color'])
    final[g] = m
names = [s.material.name for s in aed.material_slots]
groups = [PAL[n.replace('aed_', '').split('.')[0]][2] for n in names]
n_old = len(names)
aed.data.materials.append(final['plastic']); aed.data.materials.append(final['rubber'])
idx = {'plastic': n_old, 'rubber': n_old + 1}
for p in aed.data.polygons:
    p.material_index = idx[groups[p.material_index]]
C.activate(aed)
bpy.ops.object.material_slot_remove_unused()
print('AED materials', [s.material.name for s in aed.material_slots])
C.export_glb([aed], os.path.join(C.OUT, 'aed_trainer.glb'))
