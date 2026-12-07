"""Shared helpers for the First Response asset build scripts (Blender 5.2, headless).

Written fresh for this project. Units are metres; Blender is Z-up and the glTF
exporter converts to +Y up.
"""
import bpy, bmesh, math, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                 # tools/
OUT = os.path.join(ROOT, 'out')
TEX = os.path.join(HERE, 'textures')
SLOT = '/Users/saurabh/.t3/worktrees/ar-with-specs/.coordination/bin/slot'
SLOT_OWNER = os.environ.get('FR_SLOT_OWNER', 'first-response-blender')
THREADS = int(os.environ.get('FR_THREADS', '4'))
os.makedirs(OUT, exist_ok=True)


def slot(action):
    """Machine-wide heavy-work slot, required around bakes and renders."""
    if os.path.exists(SLOT):
        print('SLOT', action, SLOT_OWNER, flush=True)
        subprocess.run([SLOT, action, 'heavy', SLOT_OWNER], check=False)
        print('SLOT', action, 'done', flush=True)


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)


def lin(hexstr):
    h = hexstr.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def material(name, hexcol, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = lin(hexcol)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    return m


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def activate(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def apply_mods(o):
    activate(o)
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def smart_uv(o, angle=60, margin=0.006, name='UVMap'):
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name=name)
    activate(o)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=1.0)
    bpy.ops.uv.pack_islands(margin=margin, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')


def _encode_srgb(x):
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def bake_colour_ao(o, name, size=1024, samples=48, ao_dist=0.1, ao_mix=0.6, ao_floor=0.0):
    """Bake the flat material colours and ambient occlusion of `o` (single UV map)
    into ONE base-colour texture (colour x AO), then point every material at it.
    Lens Studio reads base colour reliably; that is why AO is multiplied in."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = THREADS
    if sc.world is None:
        sc.world = bpy.data.worlds.new('bake_world')
    sc.world.light_settings.distance = ao_dist
    sc.render.bake.margin = 8
    imgs = {}
    for kind in ('col', 'ao'):
        imgs[kind] = bpy.data.images.new(f'{name}_{kind}', size, size, alpha=False, float_buffer=True)
    nodes = []
    for slot_ in o.material_slots:
        nt = slot_.material.node_tree
        t = nt.nodes.new('ShaderNodeTexImage')
        nt.nodes.active = t
        nodes.append(t)
    activate(o)
    slot('acquire')
    try:
        for kind in ('col', 'ao'):
            for t in nodes:
                t.image = imgs[kind]
            if kind == 'col':
                bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=8, use_clear=True)
            else:
                bpy.ops.object.bake(type='AO', margin=8, use_clear=True)
    finally:
        slot('release')
    n = size * size * 4
    col = np.empty(n, np.float32); imgs['col'].pixels.foreach_get(col)
    ao = np.empty(n, np.float32); imgs['ao'].pixels.foreach_get(ao)
    col = col.reshape(-1, 4); ao = ao.reshape(-1, 4)[:, :1]
    ao = ao_floor + (1 - ao_floor) * ao
    rgb = col[:, :3] * (1.0 - ao_mix + ao_mix * ao)
    out = np.concatenate([_encode_srgb(rgb), np.ones((rgb.shape[0], 1), np.float32)], 1)
    final = bpy.data.images.new(f'{name}_basecolor', size, size, alpha=False)
    final.pixels.foreach_set(out.ravel().astype(np.float32))
    path = os.path.join(OUT, f'{name}_basecolor.png')
    final.filepath_raw = path
    final.file_format = 'PNG'
    final.save()
    bpy.data.images.remove(final)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'sRGB'
    for t, slot_ in zip(nodes, o.material_slots):
        nt = slot_.material.node_tree
        t.image = img
        nt.links.new(t.outputs['Color'], principled(slot_.material).inputs['Base Color'])
    for k in imgs.values():
        bpy.data.images.remove(k)
    return img


def export_glb(objs, path, morph=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=not morph, export_yup=True, export_materials='EXPORT',
                              export_image_format='AUTO', export_texcoords=True, export_normals=True,
                              export_tangents=False, export_animations=False, export_skins=False,
                              export_morph=morph,
                              **({'export_morph_normal': True, 'export_morph_tangent': False} if morph else {}))
    print('EXPORTED', path, os.path.getsize(path))


def bevel(o, width, segs=3, angle=40, limit='ANGLE'):
    m = o.modifiers.new('bevel', 'BEVEL')
    m.width = width
    m.segments = segs
    m.limit_method = limit
    if limit == 'ANGLE':
        m.angle_limit = math.radians(angle)
    m.harden_normals = False
    return m


def smooth_by_angle(o, angle=35):
    activate(o)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
