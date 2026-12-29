import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, roughness=0.88):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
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

def buat_satu_kardus(nama, mat_kardus, mat_tutup, mat_label, mat_garis, mat_lubang):
    w, d, h = 0.42, 0.34, 0.28
    parts = [
        # Badan utama kardus
        balok("Badan", (w, d, h - 0.02), (0, 0, (h - 0.02) / 2), mat_kardus),
        # Tutup kardus sedikit lebih lebar di atas
        balok("Tutup", (w + 0.018, d + 0.018, 0.055), (0, 0, h - 0.0275), mat_tutup),
        # Stiker label arsip putih & garis tulis di muka depan (-Y)
        balok("Label", (0.16, 0.003, 0.095), (0, -d / 2 - 0.0015, 0.125), mat_label),
        balok("Garis1", (0.13, 0.002, 0.008), (0, -d / 2 - 0.003, 0.155), mat_garis),
        balok("Garis2", (0.12, 0.002, 0.004), (0, -d / 2 - 0.003, 0.128), mat_garis),
        balok("Garis3", (0.12, 0.002, 0.004), (0, -d / 2 - 0.003, 0.105), mat_garis),
        # Lubang pegangan tangan di sisi kiri & kanan
        balok("PeganganKiri", (0.004, 0.095, 0.028), (-w / 2 - 0.001, 0, 0.165), mat_lubang),
        balok("PeganganKanan", (0.004, 0.095, 0.028), (w / 2 + 0.001, 0, 0.165), mat_lubang),
    ]
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = nama
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return obj

def ekspor_pilihan(daftar, nama_file):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, nama_file), export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", nama_file)

def buat_semua_kardus():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_k1 = buat_material("KardusKraft", (0.42, 0.30, 0.18, 1.0), roughness=0.90)
    mat_t1 = buat_material("TutupKraft", (0.37, 0.26, 0.15, 1.0), roughness=0.90)
    mat_k2 = buat_material("KardusPutihKusam", (0.68, 0.65, 0.58, 1.0), roughness=0.88)
    mat_label = buat_material("LabelKardus", (0.90, 0.89, 0.85, 1.0), roughness=0.80)
    mat_garis = buat_material("TintaLabel", (0.20, 0.20, 0.22, 1.0), roughness=0.85)
    mat_lubang = buat_material("LubangKardus", (0.04, 0.03, 0.02, 1.0), roughness=1.0)

    # 1. Kardus satuan
    k_satuan = buat_satu_kardus("KardusArsip", mat_k1, mat_t1, mat_label, mat_garis, mat_lubang)
    ekspor_pilihan([k_satuan], "kardus_arsip.glb")
    k_satuan.location = (-0.85, 0, 0)

    # 2. Tumpukan 3 kardus (2 di bawah, 1 di atas agak miring natural)
    b1 = buat_satu_kardus("KardusBawah1", mat_k1, mat_t1, mat_label, mat_garis, mat_lubang)
    b1.location = (-0.23, 0.0, 0.0)
    b1.rotation_euler[2] = math.radians(-5)

    b2 = buat_satu_kardus("KardusBawah2", mat_k2, mat_k2, mat_label, mat_garis, mat_lubang)
    b2.location = (0.24, 0.03, 0.0)
    b2.rotation_euler[2] = math.radians(7)

    b3 = buat_satu_kardus("KardusAtas", mat_k1, mat_t1, mat_label, mat_garis, mat_lubang)
    b3.location = (0.02, -0.01, 0.28)
    b3.rotation_euler[2] = math.radians(-14)

    bpy.ops.object.select_all(action='DESELECT')
    for b in (b1, b2, b3):
        b.select_set(True)
    bpy.context.view_layer.objects.active = b1
    bpy.ops.object.join()
    tumpuk = bpy.context.active_object
    tumpuk.name = "TumpukanKardus"
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    ekspor_pilihan([tumpuk], "tumpukan_kardus.glb")

buat_semua_kardus()