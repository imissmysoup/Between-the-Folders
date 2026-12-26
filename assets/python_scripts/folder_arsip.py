import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

# =====================================================================
# KONFIGURASI MUDAH: Tambah, hapus, atau ubah baris di bawah sesukamu!
# =====================================================================

# Format Deretan: (warna, tebal_m, tinggi_m, dalam_m, celah_m)
DAFTAR_DERETAN = [
    ("merah",         0.072, 0.33, 0.27, 0.002),
    ("pink",          0.072, 0.33, 0.27, 0.002),
    ("ungu",          0.072, 0.33, 0.27, 0.002),
    ("biru_navy",     0.072, 0.33, 0.27, 0.002),
    ("hijau_tua",     0.075, 0.33, 0.27, 0.000),
]

# Format Tumpukan (dari bawah ke atas):
# (warna, tebal_m, tinggi_m, dalam_m, rotasi_derajat, geser_x, geser_y)
DAFTAR_TUMPUKAN = [
    ("biru_navy",     0.075, 0.33, 0.27,   15.0,  0.000,  0.000),
    ("hijau_tua",     0.072, 0.33, 0.27, -155.0,  0.008, -0.006),
    ("merah",         0.072, 0.33, 0.27,   28.0, -0.006,  0.005),
    ("abu_arsip",     0.070, 0.33, 0.27,  -12.0,  0.004,  0.003),
]

# Tersedia warna cerah sesuai foto referensi + warna kusam khas ruang arsip tua
WARNA_FOLDER = {
    "merah":          (0.68, 0.07, 0.07, 1.0),
    "pink":           (0.82, 0.18, 0.48, 1.0),
    "ungu":           (0.28, 0.13, 0.48, 1.0),
    "biru_navy":      (0.03, 0.06, 0.24, 1.0),
    "hijau_tua":      (0.07, 0.20, 0.10, 1.0),
    "abu_arsip":      (0.20, 0.22, 0.23, 1.0),
    "hitam_arsip":    (0.08, 0.08, 0.09, 1.0),
    "cokelat_karton": (0.34, 0.24, 0.14, 1.0),
}

# =====================================================================

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.45):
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

def buat_satu_folder(nama, tebal, tinggi, dalam, mat_sampul, mat_putih, mat_tinta, mat_garis, mat_krom, mat_hitam, mat_dokumen, tidur=False):
    t_karton = 0.003
    overhang = 0.005
    y_depan = -dalam / 2
    parts = []

    # 1. Badan Kotak Ordner (Sampul Kiri, Sampul Kanan, dan Punggung Datar di -Y)
    parts.append(balok("SampulKiri", (t_karton, dalam, tinggi), (-tebal / 2 + t_karton / 2, 0.0, tinggi / 2), mat_sampul))
    parts.append(balok("SampulKanan", (t_karton, dalam, tinggi), (tebal / 2 - t_karton / 2, 0.0, tinggi / 2), mat_sampul))
    parts.append(balok("PunggungFolder", (tebal - 2 * t_karton, t_karton, tinggi), (0.0, y_depan + t_karton / 2, tinggi / 2), mat_sampul))

    # 2. Isi Blok Kertas Dokumen / Kotak Penahan Dalam
    w_isi = max(0.01, tebal - 2 * t_karton - 0.001)
    d_isi = dalam - t_karton - overhang
    h_isi = tinggi - 2 * overhang
    y_isi = (t_karton - overhang) / 2
    parts.append(balok("BlokDokumen", (w_isi, d_isi, h_isi), (0.0, y_isi, tinggi / 2), mat_dokumen))

    # 3. Stiker Label Putih di Punggung Folder
    w_label = tebal * 0.72
    h_label = tinggi * 0.52
    z_label = tinggi * 0.65
    y_stiker = y_depan - 0.0012
    parts.append(balok("StikerLabel", (w_label, 0.0012, h_label), (0.0, y_depan - 0.0006, z_label), mat_putih))

    # Detail cetakan pada stiker (Header logo, garis pembatas, garis tulis, dan barcode bawah)
    y_cetak = y_stiker - 0.0004
    parts.append(balok("HeaderLogo", (w_label * 0.68, 0.0008, 0.014), (0.0, y_cetak, z_label + h_label * 0.37), mat_tinta))
    parts.append(balok("SubHeader", (w_label * 0.52, 0.0008, 0.006), (0.0, y_cetak, z_label + h_label * 0.25), mat_tinta))

    for idx_garis in range(6):
        zg = z_label + h_label * (0.15 - idx_garis * 0.08)
        parts.append(balok("GarisTulis", (w_label * 0.84, 0.0008, 0.0015), (0.0, y_cetak, zg), mat_garis))

    # Baris mini barcode di bagian bawah stiker
    z_bar = z_label - h_label * 0.39
    pola_bar = [(-0.30, 0.05), (-0.18, 0.03), (-0.08, 0.06), (0.05, 0.03), (0.16, 0.05), (0.28, 0.04)]
    for rasio_x, rasio_w in pola_bar:
        parts.append(balok("Barcode", (w_label * rasio_w, 0.0008, 0.015), (w_label * rasio_x, y_cetak, z_bar), mat_tinta))

    # 4. Lubang Tarikan Jari (Cincin Besi Krom + Cakram Gelap di bagian bawah punggung)
    z_lubang = tinggi * 0.19
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=1.0, location=(0.0, y_depan - 0.0006, z_lubang), rotation=(math.radians(90.0), 0.0, 0.0))
    lubang_hitam = bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    lubang_hitam.scale = (0.0135, 0.0012, 0.0135)
    bpy.ops.object.transform_apply(scale=True)
    lubang_hitam.data.materials.append(mat_hitam)
    parts.append(lubang_hitam)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.0145, minor_radius=0.0022,
        major_segments=28, minor_segments=12,
        location=(0.0, y_depan - 0.0008, z_lubang),
        rotation=(math.radians(90.0), 0.0, 0.0)
    )
    cincin_krom = bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    cincin_krom.data.materials.append(mat_krom)
    parts.append(cincin_krom)

    # 5. Keling Besi Pengunci Kecil di Samping Sampul (seperti titik perak di sisi kanan foto)
    for arah_x in (-1, 1):
        parts.append(balok("KelingSamping", (0.0015, 0.005, 0.005), (arah_x * (tebal / 2 + 0.0004), dalam * 0.28, tinggi * 0.46), mat_krom))

    # Gabungkan komponen 1 folder menjadi 1 objek utuh
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    folder = bpy.context.active_object
    folder.name = nama
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # Mode tidur (rebah mendatar untuk tumpukan)
    if tidur:
        folder.rotation_euler = (0.0, math.radians(90.0), 0.0)
        folder.location = (-tinggi / 2, 0.0, tebal / 2)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    return folder

def ekspor_pilihan(daftar_objek, nama_file):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar_objek:
        o.select_set(True)
    out_path = os.path.join(EXPORT_DIR, nama_file)
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

def bangun_semua_folder():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    # Material karton laminasi agak mengilap (roughness 0.38) sesuai foto
    palet_mat = {k: buat_material(f"Folder_{k}", v, roughness=0.38) for k, v in WARNA_FOLDER.items()}
    mat_putih = buat_material("StikerPutih", (0.95, 0.95, 0.94, 1.0), roughness=0.75)
    mat_tinta = buat_material("TintaHitam", (0.10, 0.10, 0.11, 1.0), roughness=0.80)
    mat_garis = buat_material("GarisAbuTipis", (0.68, 0.69, 0.70, 1.0), roughness=0.80)
    mat_krom = buat_material("CincinKrom", (0.78, 0.80, 0.82, 1.0), metallic=0.92, roughness=0.20)
    mat_hitam = buat_material("LubangGelap", (0.01, 0.01, 0.01, 1.0), roughness=1.0)
    mat_dokumen = buat_material("KertasIsiArsip", (0.87, 0.85, 0.80, 1.0), roughness=0.90)

    args_umum = (mat_putih, mat_tinta, mat_garis, mat_krom, mat_hitam, mat_dokumen)

    # --- 1. FOLDER INDIVIDUAL ---
    f_satuan = buat_satu_folder("FolderIndividual", 0.072, 0.33, 0.27, palet_mat["hijau_tua"], *args_umum)
    ekspor_pilihan([f_satuan], "folder_individual.glb")
    f_satuan.location = (-0.55, 0.0, 0.0)

    # --- 2. DERETAN FOLDER ---
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0.0, 0.0, 0.0))
    induk_deret = bpy.context.active_object
    induk_deret.name = "DeretanFolder"

    total_lebar = sum(item[1] + item[4] for item in DAFTAR_DERETAN)
    x_jalan = -total_lebar / 2
    objek_deret = [induk_deret]

    for i, (warna, tebal, tinggi, dalam, celah) in enumerate(DAFTAR_DERETAN, start=1):
        f = buat_satu_folder(f"FolderDeret_{i:02d}", tebal, tinggi, dalam, palet_mat[warna], *args_umum)
        f.location = (x_jalan + tebal / 2, 0.0, 0.0)
        f.parent = induk_deret
        objek_deret.append(f)
        x_jalan += tebal + celah

    ekspor_pilihan(objek_deret, "deretan_folder.glb")

    # --- 3. TUMPUKAN FOLDER ---
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0.0, 0.0, 0.0))
    induk_tumpuk = bpy.context.active_object
    induk_tumpuk.name = "TumpukanFolder"

    z_tumpuk = 0.0
    objek_tumpuk = [induk_tumpuk]

    for i, (warna, tebal, tinggi, dalam, rot_deg, gx, gy) in enumerate(DAFTAR_TUMPUKAN, start=1):
        f = buat_satu_folder(f"FolderTumpuk_{i:02d}", tebal, tinggi, dalam, palet_mat[warna], *args_umum, tidur=True)
        f.location = (gx, gy, z_tumpuk)
        f.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        f.parent = induk_tumpuk
        objek_tumpuk.append(f)
        z_tumpuk += tebal + 0.0015

    ekspor_pilihan(objek_tumpuk, "tumpukan_folder.glb")
    induk_tumpuk.location = (0.65, 0.0, 0.0)

bangun_semua_folder()