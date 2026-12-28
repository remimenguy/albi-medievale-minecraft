"""Rendu des aperçus ; lancé par Blender, pas par Python."""
import bpy, sys, math, numpy as np, time
from mathutils import Matrix, Vector
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chemins import SP
a = sys.argv[sys.argv.index('--') + 1:]
scene = a[0]
views = a[1].split(',')
SM = int(a[2]) if len(a) > 2 else 24
SC = float(a[3]) if len(a) > 3 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
D = np.load(scene)
names = [str(n) for n in D['names']]
# atlas
import os
N = math.ceil(math.sqrt(len(names)))
T = 16
P = T
at = np.zeros((N * T, N * T, 4), 'f4')
for i, n in enumerate(names):
    p = f'{SP}/jeu/assets/minecraft/textures/{n}.png'
    im = bpy.data.images.load(p)
    w, h = im.size
    px = np.empty(w * h * 4, 'f4')
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[::-1][:w]
    k = w // 16 or 1
    px = px[::k, ::k][:16, :16]
    r, c = divmod(i, N)
    at[r * T:r * T + px.shape[0], c * T:c * T + px.shape[1]] = px
    bpy.data.images.remove(im)
img = bpy.data.images.new('atlas', N * T, N * T, alpha=True)
img.colorspace_settings.name = 'sRGB'
img.pixels.foreach_set(at[::-1].ravel())
img.pack()
# x,z,y -> blender (x,-z,y)
V = D['v']
n = len(V)
v = V.reshape(-1, 3)[:, [0, 2, 1]].copy()
v[:, 1] *= -1
me = bpy.data.meshes.new('m')
me.vertices.add(n * 4)
me.vertices.foreach_set('co', v.ravel())
me.loops.add(n * 4)
me.loops.foreach_set('vertex_index', np.arange(n * 4))
me.polygons.add(n)
me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4))
me.polygons.foreach_set('loop_total', np.full(n, 4))
uv = np.clip(D['uv'] / 16, 0.002, 0.998)
r, c = np.divmod(D['tx'], N)
U = np.empty((n, 4, 2), 'f4')
U[..., 0] = (c[:, None] + uv[..., 0]) / N
U[..., 1] = 1 - (r[:, None] + uv[..., 1]) / N
me.uv_layers.new(name='uv').data.foreach_set('uv', U.ravel())
ca = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER')
t = np.ones((n * 4, 4), 'f4')
t[:, :3] = np.repeat(D['tint'], 4, 0)
ca.data.foreach_set('color', t.ravel())
em = np.array([1.0 if any((k in names[i] for k in ('lantern', 'glowstone', 'candle', 'fire', 'lava',
    'torch'))) else 0 for i in D['tx']])
gl = np.array(['glass' in names[i] and 'pane_top' not in names[i] for i in D['tx']])
me.update()
me.validate()


def mat(nm, glass=False, emit=0):
    m = bpy.data.materials.new(nm)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_ = nt.nodes.new
    o = N_('ShaderNodeOutputMaterial')
    tx = N_('ShaderNodeTexImage')
    tx.image = img
    tx.interpolation = 'Closest'
    at_ = N_('ShaderNodeVertexColor')
    at_.layer_name = 'tint'
    mx = N_('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1
    cin = [i for i in mx.inputs if i.type == 'RGBA']
    cout = [q for q in mx.outputs if q.type == 'RGBA'][0]
    nt.links.new(tx.outputs['Color'], cin[0])
    nt.links.new(at_.outputs['Color'], cin[1])
    d = N_('ShaderNodeBsdfDiffuse')
    tr = N_('ShaderNodeBsdfTransparent')
    ms = N_('ShaderNodeMixShader')
    nt.links.new(cout, d.inputs['Color'])
    sh = d
    if emit:
        e = N_('ShaderNodeEmission')
        e.inputs['Strength'].default_value = emit
        nt.links.new(cout, e.inputs['Color'])
        sh = e
    if glass:
        g = N_('ShaderNodeBsdfGlossy')
        g.inputs['Roughness'].default_value = 0.05
        g.inputs['Color'].default_value = (0.35, 0.4, 0.45, 1)
        ad = N_('ShaderNodeMixShader')
        ad.inputs[0].default_value = 0.35
        nt.links.new(tr.outputs[0], ad.inputs[1])
        nt.links.new(g.outputs[0], ad.inputs[2])
        nt.links.new(ad.outputs[0], ms.inputs[1])
    else:
        nt.links.new(tr.outputs[0], ms.inputs[1])
    nt.links.new(tx.outputs['Alpha'], ms.inputs[0])
    nt.links.new(sh.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], o.inputs['Surface'])
    return m


for m in (mat('a'), mat('g', True), mat('e', emit=5)):
    me.materials.append(m)
me.polygons.foreach_set('material_index', np.where(em > 0, 2, np.where(gl, 1, 0)).astype('i4'))
ob = bpy.data.objects.new('m', me)
S = bpy.context.scene
S.collection.objects.link(ob)
w = bpy.data.worlds.new('w')
S.world = w
w.use_nodes = True
bg = next((q for q in w.node_tree.nodes if q.type == 'BACKGROUND'))
bg.inputs[0].default_value = (0.62, 0.76, 0.95, 1)
bg.inputs[1].default_value = 1.15
# le ciel vu par la caméra est un dégradé bleu ; l'éclairage, lui, ne change pas
nw, lie = w.node_tree.nodes, w.node_tree.links.new
ciel, melange, rayon, coord, axe, degrade = (nw.new('ShaderNode' + q) for q in (
    'Background', 'MixShader', 'LightPath', 'TexCoord', 'SeparateXYZ', 'ValToRGB'))
degrade.color_ramp.elements[0].color = (0.62, 0.78, 0.92, 1)
degrade.color_ramp.elements[1].color = (0.13, 0.33, 0.72, 1)
degrade.color_ramp.elements[1].position = 0.6
ciel.inputs[1].default_value = 0.85
sortie = next((q for q in nw if q.type == 'OUTPUT_WORLD'))
lie(coord.outputs['Generated'], axe.inputs[0])
lie(axe.outputs['Z'], degrade.inputs[0])
lie(degrade.outputs[0], ciel.inputs[0])
lie(rayon.outputs['Is Camera Ray'], melange.inputs[0])
lie(bg.outputs[0], melange.inputs[1])
lie(ciel.outputs[0], melange.inputs[2])
lie(melange.outputs[0], sortie.inputs[0])
sl = bpy.data.lights.new('s', 'SUN')
sl.energy = 3.2
sl.angle = 0.02
so = bpy.data.objects.new('s', sl)
so.rotation_euler = (math.radians(42), math.radians(14), math.radians(20))
S.collection.objects.link(so)
cam = bpy.data.cameras.new('c')
co = bpy.data.objects.new('c', cam)
S.collection.objects.link(co)
S.camera = co
cam.clip_start = 0.02
cam.clip_end = 3000
cam.sensor_fit = 'VERTICAL'
S.render.engine = 'CYCLES'
cy = S.cycles
cy.samples = SM
cy.use_denoising = True
cy.max_bounces = 6
cy.transparent_max_bounces = 200
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'METAL'
    pr.get_devices()
    for dv in pr.devices:
        dv.use = True
    cy.device = 'GPU'
except Exception as ex:
    print('gpu', ex)
S.view_settings.view_transform = 'Standard'
S.render.image_settings.file_format = 'PNG'
S.render.use_persistent_data = True
import json
CAMS = json.load(open(scene[:-4] + '.json'))
if views == ['all']:
    views = list(CAMS)
for q in views:
    x, y, z, az, el, fov, W_, H_, *lum = CAMS[q]
    A, E = (math.radians(az), math.radians(el))
    f = Vector((math.sin(A) * math.cos(E), math.cos(A) * math.cos(E), math.sin(E)))
    co.location = (x, -z, y)
    co.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    cam.angle_y = math.radians(fov)
    cam.sensor_height = 24
    cam.angle = math.radians(fov)
    S.view_settings.exposure = lum[0] if lum else 3.5 if q[0] == 'i' else 2.0 if q[0] == 'j' else 0.9 if q[0] == 's' else 0.3
    S.render.resolution_x = int(W_ * SC)
    S.render.resolution_y = int(H_ * SC)
    S.render.filepath = f'{SP}/apercus/{q}.png'
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER', q, '%.1fs' % (time.time() - t0))
