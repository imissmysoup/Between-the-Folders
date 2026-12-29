import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, roughness=0.50):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def buat_meja_bundar():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuMejaBundar", (0.28, 0.15, 0.07, 1.0), roughness=0.48)
    mat_gelap = buat_material("KayuLisBundar", (0.21, 0.11, 0.05, 1.0), roughness=0.55)
    bagian = []

    # 1. Alas kaki bundar bertingkat (z = 0.0 s.d. 0.075)
    bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=0.22, radius2=0.205, depth=0.032, location=(0, 0, 0.016))
    o = bpy.context.active_object; o.data.materials.append(mat_gelap); bagian.append(o)

    bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=0.085, radius2=0.055, depth=0.045, location=(0, 0, 0.052))
    o = bpy.context.active_object; o.data.materials.append(mat_kayu); bagian.append(o)

    # 2. Tiang pedestal tengah meruncing + bola cincin tengah (persis Gambar 1)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.050, radius2=0.036, depth=0.65, location=(0, 0, 0.39))
    o = bpy.context.active_object; o.data.materials.append(mat_kayu); bagian.append(o)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=0.058, location=(0, 0, 0.46))
    o = bpy.context.active_object; o.scale = (1.0, 1.0, 0.70); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_kayu); bagian.append(o)

    # Leher penyangga di bawah daun meja
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.042, radius2=0.12, depth=0.04, location=(0, 0, 0.70))
    o = bpy.context.active_object; o.data.materials.append(mat_gelap); bagian.append(o)

    # 3. Daun meja bundar berpinggir miring (tinggi permukaan atas tepat y = 0.75 m)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.37, radius2=0.40, depth=0.022, location=(0, 0, 0.728))
    o = bpy.context.active_object; o.data.materials.append(mat_gelap); bagian.append(o)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.40, depth=0.012, location=(0, 0, 0.744))
    o = bpy.context.active_object; o.data.materials.append(mat_kayu); bagian.append(o)

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "MejaBundar"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "meja_bundar.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_meja_bundar()