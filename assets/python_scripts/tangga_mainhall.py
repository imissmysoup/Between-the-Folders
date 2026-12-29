import bpy
import os
from mathutils import Vector

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.60):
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

def batang_miring(nama, p1, p2, tebal_x, tebal_z, mat):
    v1, v2 = Vector(p1), Vector(p2)
    arah = v2 - v1
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(v1 + v2) * 0.5)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (tebal_x, tebal_z, arah.length)
    obj.rotation_euler = arah.to_track_quat('Z', 'X').to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj

def buat_tangga_mainhall():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuTanggaGelap", (0.14, 0.08, 0.05, 1.0), roughness=0.55)
    mat_pijakan = buat_material("KayuPijakan", (0.20, 0.12, 0.07, 1.0), roughness=0.50)
    mat_karpet = buat_material("KarpetMarunTangga", (0.34, 0.06, 0.07, 1.0), roughness=0.92)
    mat_kuningan = buat_material("BatangKuninganTangga", (0.76, 0.57, 0.20, 1.0), metallic=0.90, roughness=0.28)
    mat_besi = buat_material("BesiTempaTangga", (0.07, 0.08, 0.09, 1.0), metallic=0.85, roughness=0.38)

    # Parameter presisi Main Hall (naik menuju -Y di Blender = +Z di Godot)
    lebar = 1.40
    tinggi_total = 3.75
    panjang_total = 5.60
    jumlah_anak = 20

    rise = tinggi_total / jumlah_anak     # 0.1875 m
    tread = panjang_total / jumlah_anak   # 0.28 m
    lebar_karpet = 0.86
    bagian = []

    # 1. ANAK TANGGA + BIBIR NOSING + KARPET RUNNER MERAH MARUN + BATANG KUNINGAN
    for i in range(jumlah_anak):
        z_atas = (i + 1) * rise
        y_depan = -i * tread
        y_tengah = -(i + 0.5) * tread

        # Papan vertikal (riser) & pijakan (tread)
        bagian.append(balok("Riser", (lebar - 0.10, 0.03, rise), (0.0, y_depan - 0.015, z_atas - rise / 2), mat_kayu))
        bagian.append(balok("Pijakan", (lebar - 0.08, tread + 0.025, 0.036), (0.0, y_tengah + 0.01, z_atas - 0.018), mat_pijakan))

        # Karpet runner merah marun di tengah pijakan & muka depan anak tangga
        bagian.append(balok("KarpetPijakan", (lebar_karpet, tread + 0.01, 0.010), (0.0, y_tengah, z_atas + 0.005), mat_karpet))
        bagian.append(balok("KarpetMuka", (lebar_karpet, 0.010, rise), (0.0, y_depan + 0.005, z_atas - rise / 2), mat_karpet))
        # Batang jepit karpet kuningan di sudut pertemuan riser & pijakan
        bagian.append(balok("BatangKuningan", (lebar_karpet + 0.08, 0.014, 0.014), (0.0, y_depan + 0.012, z_atas - rise + 0.014), mat_kuningan))

        # Badan penopang padat di bawah anak tangga (seperti tangga arsip klasik kokoh)
        bagian.append(balok("Penopang", (lebar - 0.12, tread, 0.22), (0.0, y_tengah, z_atas - rise - 0.08), mat_kayu))

    # 2. BALOK SAMPING (STRINGER), TIANG UJUNG, PEGANGAN KAYU, & JERUJI BESI DI KEDUA SISI
    for sisi in (-1, 1):
        xs = sisi * (lebar / 2 - 0.04)

        # Balok miring rangka samping (stringer)
        bagian.append(batang_miring(
            "Stringer",
            (xs, 0.0, 0.05),
            (xs, -panjang_total, tinggi_total - 0.05),
            0.075, 0.26, mat_kayu
        ))

        # Tiang pangkal bawah & tiang puncak atas (Newel Post)
        for yp, zp in [(0.02, 0.0), (-panjang_total, tinggi_total)]:
            bagian.append(balok("TiangTangga", (0.11, 0.11, 1.04), (xs, yp, zp + 0.52), mat_kayu))
            bagian.append(balok("LisTiang", (0.122, 0.122, 0.022), (xs, yp, zp + 0.95), mat_kuningan))
            bagian.append(balok("TopiTiang", (0.135, 0.135, 0.042), (xs, yp, zp + 1.05), mat_kayu))

        # Pegangan tangan kayu miring + rel besi bawah
        bagian.append(batang_miring(
            "PeganganMiring",
            (xs, 0.02, 0.98),
            (xs, -panjang_total, tinggi_total + 0.98),
            0.088, 0.052, mat_kayu
        ))
        bagian.append(batang_miring(
            "RelBesiBawah",
            (xs, 0.02, 0.22),
            (xs, -panjang_total, tinggi_total + 0.22),
            0.028, 0.022, mat_besi
        ))

        # Jeruji vertikal besi tempa di setiap anak tangga + cincin kuningan
        for i in range(jumlah_anak):
            yj = -(i + 0.5) * tread
            zj_dasar = (i + 1) * rise
            bagian.append(balok("JerujiTangga", (0.018, 0.018, 0.86), (xs, yj, zj_dasar + 0.45), mat_besi))
            if i % 2 == 0:
                bagian.append(balok("CincinJeruji", (0.028, 0.028, 0.032), (xs, yj, zj_dasar + 0.48), mat_kuningan))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "TanggaMainHall"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "tangga_mainhall.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_tangga_mainhall()