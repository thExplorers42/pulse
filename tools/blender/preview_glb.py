"""Headless 3/4 preview of a GLB on a bright neutral studio set.

blender -b -t 4 --python preview_glb.py -- in.glb out.png [engine] [azimuth_deg] [elev_deg]
"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fr_common as C

argv = sys.argv[sys.argv.index('--') + 1:]
src, dst = argv[0], argv[1]
engine = argv[2] if len(argv) > 2 else 'EEVEE'
az = math.radians(float(argv[3])) if len(argv) > 3 else math.radians(-35)
el = math.radians(float(argv[4])) if len(argv) > 4 else math.radians(38)

C.clear_scene()
bpy.ops.import_scene.gltf(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
# optional FR_SHAPE="Compress=1": set shape key values before rendering
for kv in filter(None, os.environ.get('FR_SHAPE', '').split(',')):
    k, v = kv.split('=')
    for o in objs:
        if o.data.shape_keys and k in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks[k].value = float(v)
            print('SHAPE', o.name, k, v)
lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
ctr = (lo + hi) / 2
rad = (hi - lo).length / 2

# floor (white, catches soft shadow)
bpy.ops.mesh.primitive_plane_add(size=rad * 30, location=(ctr.x, ctr.y, lo.z - 0.0005))
floor = bpy.context.object
fm = C.material('floor', '#F2F2F0', 0.8)
floor.data.materials.append(fm)

sc = bpy.context.scene
w = bpy.data.worlds.new('w'); sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.78, 0.80, 0.83, 1)
bg.inputs['Strength'].default_value = 0.45

def light(kind, loc, energy, size=1.0):
    d = bpy.data.lights.new(kind, kind)
    d.energy = energy
    if kind == 'AREA':
        d.size = size
    o = bpy.data.objects.new(kind, d)
    sc.collection.objects.link(o)
    o.location = loc
    dirv = ctr - Vector(loc)
    o.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
    return o

s = rad
light('AREA', ctr + Vector((-2.2 * s, -2.5 * s, 3.0 * s)), 420 * s * s, 2.5 * s)
light('AREA', ctr + Vector((2.8 * s, -1.0 * s, 1.5 * s)), 120 * s * s, 2.5 * s)
light('AREA', ctr + Vector((0.5 * s, 3.0 * s, 2.5 * s)), 220 * s * s, 2.0 * s)

cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 50
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam)
sc.camera = cam
dist = rad / math.tan(math.radians(36) / 2) * 1.05
dirv = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
cam.location = ctr + dirv * dist
cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()

sc.render.resolution_x = sc.render.resolution_y = 1024
sc.render.filepath = dst
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'; sc.view_settings.exposure = -1.3
sc.render.threads_mode = 'FIXED'; sc.render.threads = C.THREADS
if engine == 'EEVEE':
    sc.render.engine = 'BLENDER_EEVEE'
    try:
        sc.eevee.taa_render_samples = 32
        sc.eevee.use_shadows = True
        sc.eevee.use_raytracing = True
    except Exception:
        pass
elif engine == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24
    sc.cycles.use_denoising = True
else:
    sc.render.engine = 'BLENDER_WORKBENCH'
C.slot('acquire')
try:
    bpy.ops.render.render(write_still=True)
finally:
    C.slot('release')
print('PREVIEW', dst)
