import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"


def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def buat_material(nama, rgba, metallic=0.0, roughness=0.4, alpha=1.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = 'BLENDED'
            if hasattr(mat, "blend_method"):
                mat.blend_method = 'BLEND'
    return mat


def balok(nama, ukuran, lokasi, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj


def silinder(nama, radius, depth, lokasi, mat, rot=(0, 0, 0), verts=16, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    bpy.ops.object.transform_apply(rotation=True)
    if smooth:
        bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def gabung_dan_ekspor(bagian, nama_obj, nama_file):
    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = nama_obj
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, nama_file)
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)
    return hasil


def tambah_pilar_lemari(bagian, cx, y_front, mat_kayu, mat_gelap):
    bagian.append(balok("DasarPilarLemari", (0.14, 0.12, 0.08), (cx, y_front + 0.03, 0.13), mat_gelap))
    bagian.append(balok("SabukTengahPilar", (0.14, 0.12, 0.05), (cx, y_front + 0.03, 0.84), mat_gelap))
    bagian.append(balok("KapitalPilarLemari", (0.15, 0.13, 0.08), (cx, y_front + 0.03, 2.22), mat_gelap))
    for z0, z1 in [(0.17, 0.815), (0.865, 2.18)]:
        hm = z1 - z0
        zm = (z0 + z1) * 0.5
        bagian.append(balok("IntiPilar", (0.11, 0.09, hm), (cx, y_front + 0.04, zm), mat_gelap))
        for i in range(5):
            rx = cx - 0.042 + i * 0.021
            bagian.append(silinder("RusukPilar", 0.0085, hm, (rx, y_front - 0.005, zm), mat_kayu, verts=8))


def buat_daun_pintu_panel(nama_obj, nama_file, lebar, tinggi, engsel_kiri, mat_kayu, mat_gelap, mat_kuningan, dua_panel=False):
    # Pivot (0,0,0) = garis engsel bawah.
    # engsel_kiri=True -> daun memanjang ke +X (0..+lebar), kenop di kanan (+X)
    # engsel_kiri=False -> daun memanjang ke -X (-lebar..0), kenop di kiri (-X)
    parts = []
    arah = 1.0 if engsel_kiri else -1.0
    cx = arah * (lebar * 0.5)
    cz = tinggi * 0.5

    parts.append(balok("DaunPintu", (lebar, 0.024, tinggi), (cx, 0.0, cz), mat_kayu))
    if not dua_panel:
        parts.append(balok("CerukPintu", (lebar - 0.06, 0.010, tinggi - 0.06), (cx, -0.011, cz), mat_gelap))
        parts.append(balok("PanelPintu", (lebar - 0.10, 0.012, tinggi - 0.10), (cx, -0.016, cz), mat_kayu))
    else:
        for dz in (-tinggi * 0.23, tinggi * 0.23):
            h_sub = tinggi * 0.41
            parts.append(balok("CerukPintu2", (lebar - 0.06, 0.010, h_sub), (cx, -0.011, cz + dz), mat_gelap))
            parts.append(balok("PanelPintu2", (lebar - 0.10, 0.012, h_sub - 0.04), (cx, -0.016, cz + dz), mat_kayu))

    kx = arah * (lebar - 0.045)
    parts.append(silinder("KenopPintu", 0.012, 0.022, (kx, -0.022, cz), mat_kuningan, rot=(math.radians(90), 0, 0), verts=12))
    return gabung_dan_ekspor(parts, nama_obj, nama_file)


def buat_daun_pintu_kaca(nama_obj, nama_file, lebar, tinggi, engsel_kiri, mat_kayu, mat_kaca, mat_kuningan):
    parts = []
    arah = 1.0 if engsel_kiri else -1.0
    cx = arah * (lebar * 0.5)
    cz = tinggi * 0.5
    fw = 0.048

    parts.append(balok("BingkaiKacaAtas", (lebar, 0.024, fw), (cx, 0.0, tinggi - fw * 0.5), mat_kayu))
    parts.append(balok("BingkaiKacaBawah", (lebar, 0.024, fw), (cx, 0.0, fw * 0.5), mat_kayu))
    parts.append(balok("BingkaiKacaKiri", (fw, 0.024, tinggi), (cx - lebar * 0.5 + fw * 0.5, 0.0, cz), mat_kayu))
    parts.append(balok("BingkaiKacaKanan", (fw, 0.024, tinggi), (cx + lebar * 0.5 - fw * 0.5, 0.0, cz), mat_kayu))
    parts.append(balok("LembarKaca", (lebar - fw * 1.8, 0.008, tinggi - fw * 1.8), (cx, 0.0, cz), mat_kaca))

    kx = arah * (lebar - 0.030)
    parts.append(silinder("KenopKaca", 0.012, 0.022, (kx, -0.022, cz - 0.12), mat_kuningan, rot=(math.radians(90), 0, 0), verts=12))
    return gabung_dan_ekspor(parts, nama_obj, nama_file)


def buat_lemari_eksekutif_interaktif():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuMahoniLemari", (0.23, 0.062, 0.036, 1.0), roughness=0.30)
    mat_gelap = buat_material("KayuMahoniGelapLemari", (0.14, 0.036, 0.022, 1.0), roughness=0.38)
    mat_dalam = buat_material("KayuDalamLemari", (0.18, 0.075, 0.045, 1.0), roughness=0.55)
    mat_kaca = buat_material("KacaLemari", (0.10, 0.14, 0.18, 1.0), metallic=0.10, roughness=0.08, alpha=0.28)
    mat_kuningan = buat_material("KuninganLemari", (0.68, 0.52, 0.22, 1.0), metallic=0.88, roughness=0.28)

    # ==========================================================
    # 1. BADAN LEMARI BERONGGA (lemari_eksekutif.glb)
    # ==========================================================
    bagian = []

    # Alas bawah (z = 0.0..0.09)
    bagian.append(balok("PlinthBawah", (3.46, 0.46, 0.055), (0.0, 0.0, 0.0275), mat_gelap))
    bagian.append(balok("PlinthAtas", (3.42, 0.44, 0.035), (0.0, 0.005, 0.0725), mat_kayu))

    # Credenza bawah BERONGGA (z = 0.09..0.81, bagian depan terbuka untuk 5 pintu & 6 laci)
    bagian.append(balok("BelakangBawah", (3.34, 0.03, 0.72), (0.0, 0.205, 0.45), mat_gelap))
    bagian.append(balok("LantaiBawah", (3.34, 0.41, 0.020), (0.0, 0.015, 0.100), mat_gelap))
    bagian.append(balok("MejaTengahLemari", (3.42, 0.46, 0.042), (0.0, -0.005, 0.830), mat_kayu))

    # Sekat vertikal bawah pemisah kompartemen pintu & laci
    for px in (-1.575, -1.135, -0.685, -0.228, 0.228, 0.685, 1.135, 1.575):
        bagian.append(balok("SekatVertikalBawah", (0.024, 0.39, 0.70), (px, 0.01, 0.46), mat_kayu))

    # Rak tengah horizontal di dalam ke-5 kompartemen pintu bawah (agar ada isinya saat dibuka)
    for rx, rw in [(-1.355, 0.415), (-0.456, 0.432), (0.0, 0.432), (0.456, 0.432), (1.355, 0.415)]:
        bagian.append(balok("RakDalamBawah", (rw, 0.35, 0.020), (rx, 0.02, 0.45), mat_dalam))

    # Sekat 3 slot laci identik di kiri (x=-0.91) & kanan (x=+0.91)
    # Lantai tiap slot di z = 0.110, 0.348, 0.586 (tinggi bersih 0.223 m per slot)
    for sisi in (-1, 1):
        lx = sisi * 0.910
        for sz in (0.3405, 0.5785):
            bagian.append(balok("SekatSlotLaci", (0.426, 0.38, 0.015), (lx, 0.01, sz), mat_gelap))

    # Bagian atas BERONGGA (z = 0.85..2.26)
    bagian.append(balok("BelakangAtas", (3.34, 0.03, 1.42), (0.0, 0.205, 1.56), mat_gelap))
    for px in (-1.58, -1.14, -0.69, 0.69, 1.14, 1.58):
        bagian.append(balok("SekatVertikalAtas", (0.032, 0.36, 1.41), (px, 0.04, 1.555), mat_kayu))
    bagian.append(balok("AtapKabinetAtas", (3.36, 0.38, 0.035), (0.0, 0.03, 2.26), mat_kayu))

    # Rak dalam untuk keempat lemari atas (2 lemari kayu luar + 2 lemari kaca dalam)
    for sisi in (-1, 1):
        for rx in (sisi * 1.36, sisi * 0.915):
            for z_rak in (1.20, 1.55, 1.90):
                bagian.append(balok("RakDalamAtas", (0.42, 0.31, 0.022), (rx, 0.04, z_rak), mat_dalam))

    # Ceruk Tengah Terbuka + Lengkungan + Keystone
    bagian.append(balok("RakAtasTengah", (1.36, 0.34, 0.030), (0.0, 0.04, 1.78), mat_kayu))
    for sx in (-0.23, 0.23):
        bagian.append(balok("SekatKompartemen", (0.026, 0.32, 0.44), (sx, 0.04, 2.01), mat_kayu))

    n_arch = 13
    for i in range(n_arch):
        t = (i / (n_arch - 1)) * 2.0 - 1.0
        ax = t * 0.64
        z_bottom = 2.13 - 0.105 * (t * t)
        z_top = 2.245
        bagian.append(balok("LengkunganAtas", (0.12, 0.035, z_top - z_bottom), (ax, -0.132, (z_bottom + z_top) * 0.5), mat_kayu))
    bagian.append(balok("KeystoneTengah", (0.11, 0.052, 0.165), (0.0, -0.140, 2.175), mat_gelap))

    # Pilar samping beralur & Mahkota bertingkat (puncak z = 2.40 m)
    tambah_pilar_lemari(bagian, -1.63, -0.175, mat_kayu, mat_gelap)
    tambah_pilar_lemari(bagian, 1.63, -0.175, mat_kayu, mat_gelap)
    bagian.append(balok("Mahkota1", (3.42, 0.41, 0.035), (0.0, 0.015, 2.295), mat_gelap))
    bagian.append(balok("Mahkota2", (3.46, 0.44, 0.040), (0.0, 0.000, 2.332), mat_kayu))
    bagian.append(balok("Mahkota3", (3.50, 0.47, 0.048), (0.0, -0.015, 2.376), mat_kayu))

    obj_lemari = gabung_dan_ekspor(bagian, "LemariEksekutif", "lemari_eksekutif.glb")

    # ==========================================================
    # 2. LACI LEMARI BERONGGA (laci_lemari_eksekutif.glb, dipakai 6x)
    # Pivot (0,0,0) = tengah X, pusat Y lemari, alas bawah laci (z=0)
    # ==========================================================
    l_parts = [
        balok("AlasLaciL", (0.396, 0.360, 0.014), (0.0, 0.000, 0.011), mat_dalam),
        balok("KiriLaciL", (0.016, 0.360, 0.180), (-0.190, 0.000, 0.104), mat_dalam),
        balok("KananLaciL", (0.016, 0.360, 0.180), (0.190, 0.000, 0.104), mat_dalam),
        balok("BelakangLaciL", (0.364, 0.016, 0.180), (0.0, 0.172, 0.104), mat_dalam),
        # Muka laci menghadap -Y (Godot +Z)
        balok("MukaLaciL", (0.422, 0.024, 0.214), (0.0, -0.192, 0.110), mat_kayu),
        balok("LisLaciL", (0.382, 0.010, 0.172), (0.0, -0.204, 0.110), mat_gelap),
        balok("HandleBatangL", (0.085, 0.014, 0.010), (0.0, -0.220, 0.110), mat_kuningan),
        balok("HandleKakiL1", (0.010, 0.018, 0.010), (-0.038, -0.212, 0.110), mat_kuningan),
        balok("HandleKakiL2", (0.010, 0.018, 0.010), (0.038, -0.212, 0.110), mat_kuningan),
    ]
    obj_laci = gabung_dan_ekspor(l_parts, "LaciLemariEksekutif", "laci_lemari_eksekutif.glb")

    # ==========================================================
    # 3. ENAM MODEL DAUN PINTU (engsel tepat di pivot 0,0,0)
    # ==========================================================
    p_bk = buat_daun_pintu_panel("PintuBawahKiri", "pintu_lemari_bawah_kiri.glb", 0.42, 0.68, True, mat_kayu, mat_gelap, mat_kuningan, dua_panel=False)
    p_bn = buat_daun_pintu_panel("PintuBawahKanan", "pintu_lemari_bawah_kanan.glb", 0.42, 0.68, False, mat_kayu, mat_gelap, mat_kuningan, dua_panel=False)
    p_ak = buat_daun_pintu_panel("PintuAtasKayuKiri", "pintu_lemari_atas_kayu_kiri.glb", 0.42, 1.38, True, mat_kayu, mat_gelap, mat_kuningan, dua_panel=True)
    p_an = buat_daun_pintu_panel("PintuAtasKayuKanan", "pintu_lemari_atas_kayu_kanan.glb", 0.42, 1.38, False, mat_kayu, mat_gelap, mat_kuningan, dua_panel=True)
    p_gk = buat_daun_pintu_kaca("PintuAtasKacaKiri", "pintu_lemari_atas_kaca_kiri.glb", 0.42, 1.38, True, mat_kayu, mat_kaca, mat_kuningan)
    p_gn = buat_daun_pintu_kaca("PintuAtasKacaKanan", "pintu_lemari_atas_kaca_kanan.glb", 0.42, 1.38, False, mat_kayu, mat_kaca, mat_kuningan)

    # Geser di viewport Blender agar tidak menumpuk (tidak mengubah isi file GLB)
    obj_laci.location = (-2.3, 0.0, 0.0)
    p_bk.location = (-2.3, 0.0, 0.5)
    p_bn.location = (-1.8, 0.0, 0.5)
    p_ak.location = (2.1, 0.0, 0.0)
    p_an.location = (3.1, 0.0, 0.0)
    p_gk.location = (2.1, -0.6, 0.0)
    p_gn.location = (3.1, -0.6, 0.0)
    print("Selesai ekspor lemari_eksekutif.glb + 1 laci + 6 daun pintu!")


buat_lemari_eksekutif_interaktif()