import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.8, roughness=0.4):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def balok(nama, ukuran, lokasi, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj

def silinder(nama, radius, tinggi, lokasi, rotasi, mat):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=tinggi, location=lokasi, rotation=rotasi)
    obj = bpy.context.active_object
    obj.name = nama
    bpy.ops.object.transform_apply(rotation=True)
    obj.data.materials.append(mat)
    return obj

def gabung_objek(daftar, nama_baru, titik_origin):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar:
        o.select_set(True)
    bpy.context.view_layer.objects.active = daftar[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_baru
    bpy.context.scene.cursor.location = titik_origin
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return hasil

def buat_brankas():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_bodi = buat_material("BesiBrankasTua", (0.14, 0.16, 0.17, 1.0), metallic=0.78, roughness=0.48)
    mat_pintu = buat_material("BesiPintuBrankas", (0.18, 0.20, 0.22, 1.0), metallic=0.82, roughness=0.42)
    mat_aksen = buat_material("LogamKromKusam", (0.62, 0.63, 0.65, 1.0), metallic=0.92, roughness=0.25)
    mat_panel = buat_material("PanelKeypad", (0.08, 0.08, 0.09, 1.0), metallic=0.30, roughness=0.60)

    # --- 1. BODI BRANKAS BERONGGA (menghadap -Y di Blender = +Z di Godot) ---
    b_parts = []
    # 4 kaki pendek di sudut bawah (tinggi 0.04 m)
    for ix in (-0.23, 0.23):
        for iy in (-0.20, 0.20):
            b_parts.append(balok("Kaki", (0.08, 0.08, 0.04), (ix, iy, 0.02), mat_bodi))

    # Dinding bawah, atas, kiri, kanan, belakang (membentuk rongga terbuka ke arah -Y)
    t = 0.045
    b_parts.append(balok("AlasBawah", (0.60, 0.54, t), (0.0, 0.0, 0.04 + t / 2), mat_bodi))
    b_parts.append(balok("AtapAtas", (0.60, 0.54, t), (0.0, 0.0, 0.68 - t / 2), mat_bodi))
    b_parts.append(balok("DindingKiri", (t, 0.54, 0.55), (-0.30 + t / 2, 0.0, 0.36), mat_bodi))
    b_parts.append(balok("DindingKanan", (t, 0.54, 0.55), (0.30 - t / 2, 0.0, 0.36), mat_bodi))
    b_parts.append(balok("DindingBelakang", (0.51, t, 0.55), (0.0, 0.27 - t / 2, 0.36), mat_bodi))
    # Rak sekat dalam tempat menaruh Kunci ke-4
    b_parts.append(balok("RakDalam", (0.50, 0.44, 0.018), (0.0, 0.02, 0.34), mat_bodi))

    bodi = gabung_objek(b_parts, "BrankasBodi", (0.0, 0.0, 0.0))

    # --- 2. PINTU BRANKAS + RODA PUTAR & GAGANG (engsel di sisi kanan x = +0.255) ---
    p_parts = []
    p_parts.append(balok("DaunPintu", (0.50, 0.04, 0.54), (0.0, -0.27, 0.36), mat_pintu))
    # 2 silinder engsel di tepi kanan
    for hz in (0.18, 0.54):
        p_parts.append(silinder("Engsel", 0.016, 0.07, (0.255, -0.285, hz), (0, 0, 0), mat_aksen))
    # Roda kombinasi (Dial) & plat keypad di muka pintu
    p_parts.append(silinder("DialDasar", 0.055, 0.02, (0.04, -0.295, 0.36), (math.radians(90), 0, 0), mat_panel))
    p_parts.append(silinder("DialPutar", 0.036, 0.03, (0.04, -0.308, 0.36), (math.radians(90), 0, 0), mat_aksen))
    p_parts.append(balok("PlatKeypad", (0.11, 0.018, 0.14), (0.04, -0.295, 0.51), mat_panel))
    # Gagang tuas buka di sebelah kiri
    p_parts.append(silinder("PorosTuas", 0.016, 0.04, (-0.15, -0.305, 0.36), (math.radians(90), 0, 0), mat_aksen))
    p_parts.append(balok("BatangTuas", (0.022, 0.022, 0.13), (-0.15, -0.325, 0.32), mat_aksen))

    titik_engsel = (0.255, -0.27, 0.36)
    pintu = gabung_objek(p_parts, "BrankasPintu", titik_engsel)

    # Ekspor brankas_bodi.glb
    bpy.ops.object.select_all(action='DESELECT')
    bodi.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, "brankas_bodi.glb"), export_format='GLB', use_selection=True)

    # Ekspor brankas_pintu.glb (geser sementara ke 0,0,0 agar origin lokalnya pas di engsel)
    lokasi_asli = pintu.location.copy()
    pintu.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action='DESELECT')
    pintu.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, "brankas_pintu.glb"), export_format='GLB', use_selection=True)

    # Kembalikan posisi & buka sedikit pintunya untuk screenshot preview yang bagus di Blender
    pintu.location = lokasi_asli
    pintu.rotation_euler[2] = math.radians(30)
    print("Berhasil ekspor brankas_bodi.glb dan brankas_pintu.glb!")

buat_brankas()