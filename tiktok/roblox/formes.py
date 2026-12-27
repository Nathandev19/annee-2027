# Cônes, cylindres et sphères sans passer par bpy.ops : un opérateur recalcule toute la scène à chaque appel, et la ville en compte des milliers
# (construction de la place : plus de 12 minutes avec les opérateurs). Mêmes formes, mêmes UV, même « bpy.context.object » que les opérateurs.
import bpy, bmesh


def _poser(nom, bm, location, rotation):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.location = location; o.rotation_euler = rotation
    bpy.context.view_layer.objects.active = o; return o


def cone(vertices=32, radius1=1.0, radius2=0.0, depth=2.0, location=(0, 0, 0), rotation=(0, 0, 0)):
    bm = bmesh.new(); bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius1, radius2=radius2, depth=depth, calc_uvs=True); return _poser('Cone', bm, location, rotation)


def uv_sphere(radius=1.0, segments=32, ring_count=16, location=(0, 0, 0), rotation=(0, 0, 0)):
    bm = bmesh.new(); bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=ring_count, radius=radius, calc_uvs=True); return _poser('Sphere', bm, location, rotation)


def ico_sphere(radius=1.0, subdivisions=2, location=(0, 0, 0), rotation=(0, 0, 0)):
    bm = bmesh.new(); bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius, calc_uvs=True); return _poser('Icosphere', bm, location, rotation)
