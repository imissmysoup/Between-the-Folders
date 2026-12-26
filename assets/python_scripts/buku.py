import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

# =====================================================================
# KONFIGURASI MUDAH: Tambah, hapus, atau ubah baris di bawah sesukamu!
# =====================================================================

# Format Deretan: (warna, tebal_m, tinggi_m, dalam_m, celah_m)
DAFTAR_DERETAN = [
    ("hijau_tua",     0.032, 0.20, 0.17, 0.001),
    ("cokelat_kulit", 0.036, 0.23, 0.18, 0.001),
    ("merah_marun",   0.038, 0.25, 0.18, 0.001),
    ("biru_tua",      0.052, 0.27, 0.19, 0.001),
    ("merah_marun",   0.046, 0.25, 0.18, 0.001),
    ("kuning_oker",   0.034, 0.24, 0.17, 0.001),
    ("cokelat_kulit", 0.054, 0.24, 0.18, 0.001),
    ("hijau_tua",     0.040, 0.23, 0.18, 0.001),
    ("merah_marun",   0.048, 0.25, 0.19, 0.001),
    ("kuning_oker",   0.050, 0.27, 0.19, 0.001),
    ("biru_tua",      0.034, 0.23, 0.18, 0.001),
    ("merah_marun",   0.028, 0.20, 0.17, 0.000),
]

# Format Tumpukan (dari bawah ke atas):
# (warna, tebal_m, tinggi_m, dalam_m, rotasi_derajat, geser_x, geser_y)
DAFTAR_TUMPUKAN = [
    ("merah_marun", 0.048, 0.26, 0.19,   25.0,  0.000,  0.000),
    ("ungu_kusam",  0.042, 0.25, 0.18, -140.0,  0.006, -0.004),
    ("kuning_oker", 0.044, 0.24, 0.18,   15.0, -0.005,  0.005),
    ("merah_marun", 0.036, 0.22, 0.16, -120.0,  0.004,  0.002),
]

WARNA_SAMPUL = {
    "biru_tua":      (0.06, 0.12, 0.22, 1.0),
    "merah_marun":   (0.38, 0.08, 0.07, 1.0),
    "hijau_tua":     (0.09, 0.23, 0.13, 1.0),
    "cokelat_kulit": (0.20, 0.12, 0.07, 1.0),
    "kuning_oker":   (0.55, 0.36, 0.13, 1.0),
    "ungu_kusam":    (0.24, 0.17, 0.36, 1.0),
}

# =====================================================================

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.65):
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

def silinder(nama, skala, lokasi, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = skala
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj

def buat_satu_buku(nama, tebal, tinggi, dalam, mat_sampul, mat_kertas, mat_emas, tidur=False):
    t_sampul = 0.003   # Tebal karton sampul硬 (hardcover)
    overhang = 0.004   # Bibir sampul lebih maju dari kertas
    parts = []

    # 1. Papan sampul kiri & kanan
    parts.append(balok("SampulKiri", (t_sampul, dalam, tinggi), (-tebal / 2 + t_sampul / 2, 0.0, tinggi / 2), mat_sampul))
    parts.append(balok("SampulKanan", (t_sampul, dalam, tinggi), (tebal / 2 - t_sampul / 2, 0.0, tinggi / 2), mat_sampul))

    # 2. Punggung buku melengkung (menghadap -Y / depan)
    parts.append(silinder("Punggung", (tebal / 2, tebal * 0.22, tinggi), (0.0, -dalam / 2, tinggi / 2), mat_sampul))

    # 3. Sabuk pita emas & plakat judul di punggung buku
    for rasio_z in (0.12, 0.28, 0.56, 0.88):
        parts.append(silinder("PitaEmas", (tebal / 2 * 0.99, tebal * 0.25, 0.005), (0.0, -dalam / 2, tinggi * rasio_z), mat_emas))
    parts.append(silinder("LabelJudul", (tebal / 2 * 0.72, tebal * 0.245, tinggi * 0.13), (0.0, -dalam / 2, tinggi * 0.72), mat_emas))

    # 4. Blok lembaran kertas di bagian dalam
    w_kertas = max(0.004, tebal - 2 * t_sampul)
    d_kertas = dalam - overhang
    h_kertas = tinggi - 2 * overhang
    parts.append(balok("BlokKertas", (w_kertas, d_kertas, h_kertas), (0.0, -overhang / 2, tinggi / 2), mat_kertas))

    # Gabungkan komponen milik 1 buku ini menjadi 1 objek Buku utuh
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    buku = bpy.context.active_object
    buku.name = nama
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # Jika mode tidur (untuk tumpukan), rebahkan buku sehingga dasar bawahnya di z = 0
    if tidur:
        buku.rotation_euler = (0.0, math.radians(90.0), 0.0)
        buku.location = (-tinggi / 2, 0.0, tebal / 2)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    return buku

def ekspor_pilihan(daftar_objek, nama_file):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar_objek:
        o.select_set(True)
    out_path = os.path.join(EXPORT_DIR, nama_file)
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

def bangun_semua_aset_buku():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    palet_mat = {k: buat_material(f"Sampul_{k}", v, roughness=0.55) for k, v in WARNA_SAMPUL.items()}
    mat_kertas = buat_material("KertasKremTua", (0.85, 0.79, 0.67, 1.0), metallic=0.0, roughness=0.90)
    mat_emas = buat_material("TintaEmas", (0.80, 0.62, 0.20, 1.0), metallic=0.85, roughness=0.30)

    # --- 1. BUKU INDIVIDUAL ---
    buku_satuan = buat_satu_buku("BukuIndividual", 0.044, 0.25, 0.18, palet_mat["biru_tua"], mat_kertas, mat_emas)
    ekspor_pilihan([buku_satuan], "buku_individual.glb")
    buku_satuan.location = (-0.50, 0.0, 0.0)  # Geser ke kiri untuk preview Blender

    # --- 2. DERETAN BUKU (tiap buku terpisah di bawah induk DeretanBuku) ---
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0.0, 0.0, 0.0))
    induk_deret = bpy.context.active_object
    induk_deret.name = "DeretanBuku"

    total_lebar = sum(item[1] + item[4] for item in DAFTAR_DERETAN)
    x_jalan = -total_lebar / 2
    objek_deret = [induk_deret]

    for i, (warna, tebal, tinggi, dalam, celah) in enumerate(DAFTAR_DERETAN, start=1):
        b = buat_satu_buku(f"BukuDeret_{i:02d}", tebal, tinggi, dalam, palet_mat[warna], mat_kertas, mat_emas)
        b.location = (x_jalan + tebal / 2, 0.0, 0.0)
        b.parent = induk_deret
        objek_deret.append(b)
        x_jalan += tebal + celah

    ekspor_pilihan(objek_deret, "deretan_buku.glb")

    # --- 3. TUMPUKAN BUKU (tiap buku terpisah di bawah induk TumpukanBuku) ---
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0.0, 0.0, 0.0))
    induk_tumpuk = bpy.context.active_object
    induk_tumpuk.name = "TumpukanBuku"

    z_tumpuk = 0.0
    objek_tumpuk = [induk_tumpuk]

    for i, (warna, tebal, tinggi, dalam, rot_deg, gx, gy) in enumerate(DAFTAR_TUMPUKAN, start=1):
        b = buat_satu_buku(f"BukuTumpuk_{i:02d}", tebal, tinggi, dalam, palet_mat[warna], mat_kertas, mat_emas, tidur=True)
        b.location = (gx, gy, z_tumpuk)
        b.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        b.parent = induk_tumpuk
        objek_tumpuk.append(b)
        z_tumpuk += tebal

    ekspor_pilihan(objek_tumpuk, "tumpukan_buku.glb")
    induk_tumpuk.location = (0.55, 0.0, 0.0)  # Geser ke kanan untuk preview Blender

bangun_semua_aset_buku()