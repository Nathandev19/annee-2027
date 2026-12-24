# Test : un avatar avec un visage à nous, sur un sol neutre. python3 test_perso.py SORTIE.png [expr]
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import importer as R

out = sys.argv[1]; expr = sys.argv[2] if len(sys.argv) > 2 else 'inquiet'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = 'Standard'
vis = os.path.join(R.ICI, 'visages', expr + '.png')
P = R.importer('red', 'lou', visage=vis, sans=('Red Bear Beanie',))
R.poser(P, 0, 0, 180)
R.articuler(P, 'Right Arm', x=-25); R.articuler(P, 'Left Arm', x=10)
# sol
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object
m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.5, 0.45, 1); g.data.materials.append(m)
# monde + soleil
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.6, 0.7, 0.9, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3; s.angle = math.radians(3); so = bpy.data.objects.new('sun', s); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-30))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24
cam.location = (1.5, -9, 4.2); cam.rotation_euler = (math.radians(86), 0, math.radians(9))
sc.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True); print('rendu', round(time.time() - t, 1), 's')
