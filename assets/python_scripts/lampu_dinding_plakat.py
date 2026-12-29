import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.5, emission_rgba=None, emission_strength=0.0):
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

def balok(nama, ukuran, lokasi, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj

def gabung_dan_ekspor(daftar, nama_obj, nama_file, pos_preview=(0, 0, 0)):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar:
        o.select_set(True)
    bpy.context.view_layer.objects.active = daftar[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_obj
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, nama_file), export_format='GLB', use_selection=True)
    hasil.location = pos_preview
    print("Berhasil ekspor:", nama_file)

def buat_lampu_dinding_dan_plakat():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kuningan = buat_material("KuninganSconce", (0.74, 0.56, 0.20, 1.0), metallic=0.90, roughness=0.28)
    mat_kayu = buat_material("KayuPlakatGelap", (0.14, 0.08, 0.05, 1.0), roughness=0.58)
    mat_kaca_nyala = buat_material("KacaSconceMati", (0.82, 0.80, 0.75, 1.0), roughness=0.25)

    # --- 1. LAMPU DINDING / WALL SCONCE (menghadap -Y Blender = +Z Godot) ---
    s_parts = []
    # Plat oval menempel tembok (y = 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.065, depth=0.016, location=(0, -0.008, 0.0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.scale = (0.75, 1.0, 1.55); bpy.ops.object.transform_apply(rotation=True, scale=True)
    o.data.materials.append(mat_kuningan); s_parts.append(o)

    # Lengan mendatar & melengkung naik memegang kap lampu
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.010, depth=0.11, location=(0, -0.065, -0.02), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_kuningan); s_parts.append(o)

    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.010, depth=0.085, location=(0, -0.115, 0.022))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); s_parts.append(o)

    # Cawan dudukan kuningan + kap kaca corong berpendar hangat
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.016, radius2=0.042, depth=0.025, location=(0, -0.115, 0.065))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); s_parts.append(o)

    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.036, radius2=0.068, depth=0.145, location=(0, -0.115, 0.148))
    o = bpy.context.active_object; o.data.materials.append(mat_kaca_nyala); s_parts.append(o)

    gabung_dan_ekspor(s_parts, "LampuDinding", "lampu_dinding.glb", pos_preview=(-0.35, 0, 0))

    # --- 2. PLAKAT NAMA PINTU (lebar 0.34 m x tinggi 0.10 m, origin di belakang y = 0) ---
    p_parts = [
        balok("PapanKayuPlakat", (0.34, 0.012, 0.105), (0, -0.006, 0), mat_kayu),
        balok("PlatKuninganPlakat", (0.30, 0.004, 0.075), (0, -0.014, 0), mat_kuningan),
    ]
    # 4 paku keling kecil di sudut plat
    for rx in (-0.135, 0.135):
        for rz in (-0.026, 0.026):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.004, location=(rx, -0.016, rz))
            o = bpy.context.active_object; o.data.materials.append(mat_kayu); p_parts.append(o)

    gabung_dan_ekspor(p_parts, "PlakatPintu", "plakat_pintu.glb", pos_preview=(0.35, 0, 0))

buat_lampu_dinding_dan_plakat()