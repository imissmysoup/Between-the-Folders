import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.4, emission_rgba=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission_rgba and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_rgba
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def buat_lampu_meja():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kuningan = buat_material("KuninganBanker", (0.76, 0.58, 0.22, 1.0), metallic=0.92, roughness=0.25)
    mat_kap_hijau = buat_material("KapKacaHijau", (0.012, 0.08, 0.035, 1.0), roughness=0.22)
    mat_bohlam = buat_material("BohlamMejaMati", (0.38, 0.37, 0.34, 1.0), roughness=0.35)
    
    bagian = []

    # 1. Alas kuningan berundak (z = 0.0 s.d. 0.045)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.088, depth=0.020, location=(0, 0.03, 0.010))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); bagian.append(o)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.072, radius2=0.042, depth=0.026, location=(0, 0.03, 0.033))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); bagian.append(o)

    # 2. Tiang utama & lengan melengkung ke depan (-Y)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.011, depth=0.26, location=(0, 0.045, 0.17), rotation=(math.radians(-6), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_kuningan); bagian.append(o)

    # Lengan cabang kiri-kanan pemegang kap lampu
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.008, depth=0.26, location=(0, 0.0, 0.325), rotation=(0, math.radians(90), 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_kuningan); bagian.append(o)

    for sx in (-0.128, 0.128):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.014, location=(sx, 0.0, 0.325))
        o = bpy.context.active_object; o.data.materials.append(mat_kuningan); bagian.append(o)

    # 3. Kap kaca hijau zamrud klasik (bujur sangkar melengkung menghadap bawah & depan)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.068, depth=0.24, location=(0, -0.01, 0.335), rotation=(0, math.radians(90), 0))
    kap = bpy.context.active_object
    kap.scale = (0.72, 1.0, 1.0)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    kap.data.materials.append(mat_kap_hijau)
    bagian.append(kap)

    # Bohlam hangat di bawah kap + rantai tarik kuningan kecil
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.026, location=(0, -0.01, 0.295))
    o = bpy.context.active_object; o.data.materials.append(mat_bohlam); bagian.append(o)

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.0022, depth=0.10, location=(0.04, 0.01, 0.245))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); bagian.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.007, location=(0.04, 0.01, 0.195))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); bagian.append(o)

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "LampuMejaBanker"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "lampu_meja.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_lampu_meja()