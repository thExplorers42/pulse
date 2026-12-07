"""v2 padded folding training floor mat: same geometry as v1 (build_mat.py),
1.40 (X) x 0.80 (Z, glTF) x 0.03 m, four panels, three fold seams, two carry loops.

FR_SLOT_OWNER=first-response-assets FR_THREADS=3 nice -n 10 Blender -b -t 3 --python tools/blender/build_mat_v2.py
Muted woven nylon look: ambientCG Fabric030 (CC0) 1k colour tinted to a soft blue-grey
#8FA3B8 (medium-bright, for an additive display) + its OpenGL normal map; constant
roughness 0.85, metallic 0 (written explicitly as glTF factors). Output tools/out/v2/mat.glb.
"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_common as C
C.OUT = os.path.join(C.OUT, 'v2'); os.makedirs(C.OUT, exist_ok=True)

LX, LY, H = 1.40, 0.80, 0.03
PANELS = 4
TEX = os.path.join(C.TEX, 'fabric030')
TILE = 0.30          # metres per texture repeat (fine visible weave)
TINT = '#8FA3B8'
ROUGH = 0.85

C.clear_scene()


def panel(x0, x1):
    bm = bmesh.new()
    nx, ny = 6, 12
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    for v in bm.verts:
        v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
        v.co.y = (v.co.y) * LY
        v.co.z = H
    top = list(bm.faces)
    ext = bmesh.ops.extrude_face_region(bm, geom=top)
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = 0.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('panel')
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('panel', me)
    bpy.context.collection.objects.link(o)
    # dissolve the bottom grid to save triangles
    C.activate(o)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(me)
    bot_inner = [e for e in bm.edges if all(v.co.z < 1e-5 for v in e.verts) and not e.is_boundary
                 and len([f for f in e.link_faces if f.normal.z < -0.5]) == 2]
    bmesh.ops.dissolve_edges(bm, edges=bot_inner, use_verts=True)
    bmesh.update_edit_mesh(me)
    bpy.ops.object.mode_set(mode='OBJECT')
    b = C.bevel(o, 0.011, 3, angle=50)
    b.profile = 0.62
    C.apply_mods(o)
    # padded puff: lift the flat top, falling to zero at the bevel
    cx, w = (x0 + x1) / 2, (x1 - x0)
    for v in me.vertices:
        if v.co.z > H - 1e-4:
            u = 1 - abs(v.co.x - cx) / (w / 2)
            t = 1 - abs(v.co.y) / (LY / 2)
            f = min(1.0, u / 0.25) * min(1.0, t / 0.12)
            v.co.z += 0.006 * (3 * f * f - 2 * f ** 3)
    return o


pw = LX / PANELS
parts = [panel(-LX / 2 + i * pw, -LX / 2 + (i + 1) * pw) for i in range(PANELS)]

# webbing carry handles on the +X end panel (lie flat, slightly arched)
for yc in (-0.17, 0.17):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.006, major_segments=20, minor_segments=6,
                                     location=(LX / 2 - 0.004, yc, H * 0.55), rotation=(math.radians(90), 0, 0))
    h = bpy.context.object
    h.scale = (0.55, 0.3, 2.0)
    bpy.ops.object.transform_apply(scale=True)
    me = h.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < LX / 2 - 0.002], context='VERTS')
    bm.to_mesh(me); bm.free()
    h.name = 'handle'
    parts.append(h)

mat_obj = C.join(parts, 'TrainingMat')
mesh = mat_obj.data

# box-projected UVs in metres / TILE
bm = bmesh.new(); bm.from_mesh(mesh)
uv = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    n = f.normal
    ax = max(range(3), key=lambda i: abs(n[i]))
    for l in f.loops:
        p = l.vert.co
        if ax == 2:
            l[uv].uv = (p.x / TILE, p.y / TILE)
        elif ax == 1:
            l[uv].uv = (p.x / TILE, p.z / TILE)
        else:
            l[uv].uv = (p.y / TILE, p.z / TILE)
    f.smooth = True
bm.to_mesh(mesh); bm.free()
C.smooth_by_angle(mat_obj, 40)

# textures: tint the CC0 fabric to a soft blue-grey, keep its weave as luminance detail
def load(name):
    img = bpy.data.images.load(os.path.join(TEX, name))
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return img, a.reshape(-1, 4)

dimg, d = load('Fabric030_1K-JPG_Color.jpg')
lum = d[:, :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
detail = np.clip(lum / lum.mean(), 0.7, 1.25)          # gentle: keeps the tint medium-bright
tint = np.array(C.lin(TINT)[:3], np.float32)
rgb = np.clip(tint[None, :] * detail[:, None], 0, 1)
srgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
print('MAT basecolor mean sRGB', np.round(srgb.mean(0) * 255).astype(int))
W = dimg.size[0]
base = bpy.data.images.new('mat_basecolor', W, W, alpha=False)
base.pixels.foreach_set(np.concatenate([srgb, np.ones((len(srgb), 1), np.float32)], 1).ravel())
base.filepath_raw = os.path.join(C.OUT, 'mat_basecolor.png'); base.file_format = 'PNG'; base.save()

m = C.material('MatFabric', TINT, ROUGH, metal=0.0)
nt = m.node_tree; p = C.principled(m)
p.inputs['Roughness'].default_value = ROUGH
p.inputs['Metallic'].default_value = 0.0
tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(base.filepath_raw)
nt.links.new(tb.outputs['Color'], p.inputs['Base Color'])
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(os.path.join(TEX, 'Fabric030_1K-JPG_NormalGL.jpg'))
tn.image.colorspace_settings.name = 'Non-Color'
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0
nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
mesh.materials.clear(); mesh.materials.append(m)

print('MAT tris', C.tris(mat_obj), 'dims', tuple(round(x, 4) for x in mat_obj.dimensions))
C.export_glb([mat_obj], os.path.join(C.OUT, 'mat.glb'))
