import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"


def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def buat_material(nama, rgba, metallic=0.0, roughness=0.4):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def balok(nama, ukuran, lokasi, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj


def silinder(nama, radius, depth, lokasi, mat, rot=(0, 0, 0), verts=18, smooth=True):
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


def tambah_pilar_beralur(bagian, cx, cy, z_bawah, z_atas, radius, mat_kayu, mat_gelap):
    tinggi_total = z_atas - z_bawah
    bagian.append(balok("AlasPilar", (radius * 2.25, radius * 2.25, 0.055), (cx, cy, z_bawah + 0.0275), mat_gelap))
    bagian.append(balok("KapitalPilar", (radius * 2.25, radius * 2.25, 0.055), (cx, cy, z_atas - 0.0275), mat_gelap))
    bagian.append(silinder("CincinPilarBawah", radius * 1.12, 0.022, (cx, cy, z_bawah + 0.064), mat_kayu, verts=16))
    bagian.append(silinder("CincinPilarAtas", radius * 1.12, 0.022, (cx, cy, z_atas - 0.064), mat_kayu, verts=16))
    h_shaft = tinggi_total - 0.14
    z_mid = (z_bawah + z_atas) * 0.5
    bagian.append(silinder("BatangPilar", radius * 0.88, h_shaft, (cx, cy, z_mid), mat_gelap, verts=18))
    for i in range(8):
        ang = math.radians(i * 45)
        rx = cx + math.cos(ang) * (radius * 0.86)
        ry = cy + math.sin(ang) * (radius * 0.86)
        bagian.append(silinder("AlurPilar", radius * 0.22, h_shaft, (rx, ry, z_mid), mat_kayu, verts=10))


def tambah_panel_timbul(bagian, pusat, lebar, tinggi, menghadap, mat_bingkai, mat_dalam):
    cx, cy, cz = pusat
    t = 0.014
    if menghadap in ('-Y', '+Y'):
        sign = -1.0 if menghadap == '-Y' else 1.0
        bagian.append(balok("PanelDalam", (lebar - 0.04, t, tinggi - 0.04), (cx, cy + sign * 0.006, cz), mat_dalam))
        bagian.append(balok("PanelTimbul", (lebar - 0.09, t, tinggi - 0.09), (cx, cy + sign * 0.014, cz), mat_bingkai))
        bagian.append(balok("BingkaiAtas", (lebar, 0.018, 0.022), (cx, cy + sign * 0.012, cz + tinggi * 0.5 - 0.011), mat_bingkai))
        bagian.append(balok("BingkaiBawah", (lebar, 0.018, 0.022), (cx, cy + sign * 0.012, cz - tinggi * 0.5 + 0.011), mat_bingkai))
        bagian.append(balok("BingkaiKiri", (0.022, 0.018, tinggi), (cx - lebar * 0.5 + 0.011, cy + sign * 0.012, cz), mat_bingkai))
        bagian.append(balok("BingkaiKanan", (0.022, 0.018, tinggi), (cx + lebar * 0.5 - 0.011, cy + sign * 0.012, cz), mat_bingkai))
    else:
        sign = -1.0 if menghadap == '-X' else 1.0
        bagian.append(balok("PanelDalamS", (t, lebar - 0.04, tinggi - 0.04), (cx + sign * 0.006, cy, cz), mat_dalam))
        bagian.append(balok("PanelTimbulS", (t, lebar - 0.09, tinggi - 0.09), (cx + sign * 0.014, cy, cz), mat_bingkai))
        bagian.append(balok("BingkaiAtasS", (0.018, lebar, 0.022), (cx + sign * 0.012, cy, cz + tinggi * 0.5 - 0.011), mat_bingkai))
        bagian.append(balok("BingkaiBawahS", (0.018, lebar, 0.022), (cx + sign * 0.012, cy, cz - tinggi * 0.5 + 0.011), mat_bingkai))
        bagian.append(balok("BingkaiKiriS", (0.018, 0.022, tinggi), (cx + sign * 0.012, cy - lebar * 0.5 + 0.011, cz), mat_bingkai))
        bagian.append(balok("BingkaiKananS", (0.018, 0.022, tinggi), (cx + sign * 0.012, cy + lebar * 0.5 - 0.011, cz), mat_bingkai))


def buat_meja_eksekutif_dan_laci():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuMahoniMeja", (0.23, 0.062, 0.036, 1.0), roughness=0.28)
    mat_gelap = buat_material("KayuMahoniGelap", (0.14, 0.036, 0.022, 1.0), roughness=0.36)
    mat_dalam = buat_material("KayuDalamLaci", (0.18, 0.075, 0.045, 1.0), roughness=0.55)
    mat_kulit_alas = buat_material("KulitAlasMeja", (0.065, 0.042, 0.034, 1.0), roughness=0.52)
    mat_kuningan = buat_material("KuninganMeja", (0.68, 0.52, 0.22, 1.0), metallic=0.88, roughness=0.28)

    # ==========================================================
    # BAGIAN A: BADAN MEJA EKSEKUTIF BERONGGA (meja_eksekutif.glb)
    # ==========================================================
    meja_parts = []

    # 1. Daun Meja Bertingkat (puncak tepat z = 0.78 m)
    meja_parts.append(balok("LisBawahMeja", (1.54, 0.78, 0.024), (0.0, 0.0, 0.722), mat_gelap))
    meja_parts.append(balok("LisTengahMeja", (1.59, 0.83, 0.022), (0.0, 0.0, 0.745), mat_kayu))
    meja_parts.append(balok("DaunMejaAtas", (1.62, 0.86, 0.024), (0.0, 0.0, 0.768), mat_kayu))
    meja_parts.append(balok("AlasKulitMeja", (1.06, 0.52, 0.004), (0.0, 0.02, 0.780), mat_kulit_alas))
    meja_parts.append(balok("BingkaiAlas1", (1.08, 0.012, 0.005), (0.0, -0.24, 0.780), mat_gelap))
    meja_parts.append(balok("BingkaiAlas2", (1.08, 0.012, 0.005), (0.0, 0.28, 0.780), mat_gelap))

    # 2. Dua Pedestal Kiri & Kanan BERONGGA (3 slot identik tinggi 0.190 m per sisi)
    #    Lantai tiap slot di z = 0.090, 0.295, 0.500 (jarak antar slot = 0.205 m)
    for sisi in (-1, 1):
        px = sisi * 0.555
        # Plinth bawah menapak z = 0.0
        meja_parts.append(balok("PlinthBawah", (0.47, 0.82, 0.044), (px, 0.0, 0.022), mat_gelap))
        meja_parts.append(balok("PlinthAtas", (0.44, 0.79, 0.030), (px, 0.0, 0.059), mat_kayu))

        # Dinding kiri, kanan, dan depan pedestal (sisi +Y dibiarkan terbuka untuk 3 laci)
        meja_parts.append(balok("DindingPedestalKiri", (0.03, 0.74, 0.636), (px - 0.190, 0.0, 0.392), mat_kayu))
        meja_parts.append(balok("DindingPedestalKanan", (0.03, 0.74, 0.636), (px + 0.190, 0.0, 0.392), mat_kayu))
        meja_parts.append(balok("DindingPedestalDepan", (0.35, 0.03, 0.636), (px, -0.355, 0.392), mat_kayu))

        # Lantai, 2 sekat pemisah slot, dan plafon pedestal
        meja_parts.append(balok("AlasPedestal", (0.35, 0.71, 0.016), (px, 0.015, 0.082), mat_gelap))
        meja_parts.append(balok("SekatSlot1", (0.35, 0.71, 0.015), (px, 0.015, 0.2875), mat_gelap))
        meja_parts.append(balok("SekatSlot2", (0.35, 0.71, 0.015), (px, 0.015, 0.4925), mat_gelap))
        meja_parts.append(balok("AtapPedestal", (0.35, 0.71, 0.020), (px, 0.015, 0.700), mat_gelap))

        # Panel ukiran timbul di sisi DEPAN (-Y) & SAMPING LUAR (-X/+X)
        tambah_panel_timbul(meja_parts, (px, -0.37, 0.39), 0.30, 0.52, '-Y', mat_kayu, mat_gelap)
        tambah_panel_timbul(meja_parts, (px + sisi * 0.205, 0.0, 0.39), 0.56, 0.52, '-X' if sisi < 0 else '+X', mat_kayu, mat_gelap)

    # 3. Sekat Alas Slot Laci Tengah (lantai slot di z = 0.635, tinggi rongga 0.075 m)
    meja_parts.append(balok("AlasSlotTengah", (0.70, 0.64, 0.016), (0.0, 0.025, 0.627), mat_gelap))

    # 4. Panel Depan Tengah + Lengkungan Busur
    meja_parts.append(balok("PlinthTengah", (0.74, 0.10, 0.062), (0.0, -0.32, 0.031), mat_gelap))
    meja_parts.append(balok("PanelDepanTengah", (0.72, 0.055, 0.64), (0.0, -0.32, 0.39), mat_kayu))
    tambah_panel_timbul(meja_parts, (0.0, -0.348, 0.32), 0.62, 0.42, '-Y', mat_kayu, mat_gelap)

    n_seg = 11
    for i in range(n_seg):
        t = (i / (n_seg - 1)) * 2.0 - 1.0
        ax = t * 0.33
        arch_z = 0.615 - 0.055 * (t * t)
        slope = math.atan2(-0.11 * t, 0.33)
        meja_parts.append(balok("BusurDepan", (0.082, 0.032, 0.052), (ax, -0.355, arch_z), mat_gelap, rot=(0, -slope, 0)))

    # 5. Empat Pilar Sudut Beralur
    for sx in (-0.75, 0.75):
        for sy in (-0.355, 0.355):
            tambah_pilar_beralur(meja_parts, sx, sy, 0.074, 0.710, 0.044, mat_kayu, mat_gelap)

    obj_meja = gabung_dan_ekspor(meja_parts, "MejaEksekutif", "meja_eksekutif.glb")

    # ==========================================================
    # BAGIAN B: LACI SAMPING BERONGGA (laci_eksekutif_samping.glb)
    # Pivot (0,0,0) = tengah X, tengah Y meja, alas bawah laci (z = 0)
    # ==========================================================
    ls_parts = []
    # Kotak kayu berongga (lebar 0.336, dalam 0.640, tinggi 0.165)
    ls_parts.append(balok("AlasLaciS", (0.336, 0.640, 0.014), (0.0, 0.040, 0.011), mat_dalam))
    ls_parts.append(balok("KiriLaciS", (0.016, 0.640, 0.155), (-0.160, 0.040, 0.095), mat_dalam))
    ls_parts.append(balok("KananLaciS", (0.016, 0.640, 0.155), (0.160, 0.040, 0.095), mat_dalam))
    ls_parts.append(balok("BelakangLaciS", (0.304, 0.016, 0.155), (0.0, -0.272, 0.095), mat_dalam))
    # Muka laci berbingkai + handle kuningan di sisi +Y (menghadap kursi)
    ls_parts.append(balok("MukaLaciS", (0.368, 0.022, 0.184), (0.0, 0.371, 0.094), mat_kayu))
    ls_parts.append(balok("LisLaciS", (0.330, 0.010, 0.146), (0.0, 0.382, 0.094), mat_gelap))
    ls_parts.append(balok("HandleBatangS", (0.085, 0.014, 0.010), (0.0, 0.398, 0.094), mat_kuningan))
    for hx in (-0.038, 0.038):
        ls_parts.append(balok("HandleKakiS", (0.010, 0.018, 0.010), (hx, 0.390, 0.094), mat_kuningan))

    obj_laci_samping = gabung_dan_ekspor(ls_parts, "LaciEksekutifSamping", "laci_eksekutif_samping.glb")

    # ==========================================================
    # BAGIAN C: LACI TENGAH BERONGGA (laci_eksekutif_tengah.glb)
    # Pivot (0,0,0) = tengah X, tengah Y meja, alas bawah laci (z = 0)
    # ==========================================================
    lt_parts = []
    # Kotak kayu berongga lebar (lebar 0.680, dalam 0.580, tinggi 0.062)
    lt_parts.append(balok("AlasLaciT", (0.680, 0.580, 0.012), (0.0, 0.040, 0.010), mat_dalam))
    lt_parts.append(balok("KiriLaciT", (0.016, 0.580, 0.056), (-0.332, 0.040, 0.040), mat_dalam))
    lt_parts.append(balok("KananLaciT", (0.016, 0.580, 0.056), (0.332, 0.040, 0.040), mat_dalam))
    lt_parts.append(balok("BelakangLaciT", (0.648, 0.016, 0.056), (0.0, -0.242, 0.040), mat_dalam))
    # Muka laci tengah + handle kuningan di sisi +Y (menghadap kursi)
    lt_parts.append(balok("MukaLaciT", (0.694, 0.022, 0.068), (0.0, 0.341, 0.036), mat_kayu))
    lt_parts.append(balok("LisLaciT", (0.648, 0.008, 0.042), (0.0, 0.352, 0.036), mat_gelap))
    lt_parts.append(balok("HandleBatangT", (0.090, 0.014, 0.010), (0.0, 0.368, 0.036), mat_kuningan))
    for hx in (-0.040, 0.040):
        lt_parts.append(balok("HandleKakiT", (0.010, 0.018, 0.010), (hx, 0.360, 0.036), mat_kuningan))

    obj_laci_tengah = gabung_dan_ekspor(lt_parts, "LaciEksekutifTengah", "laci_eksekutif_tengah.glb")

    # Geser kedua laci di viewport Blender biar kelihatan rapi (tidak mempengaruhi file GLB)
    obj_laci_samping.location = (-1.35, 0.0, 0.0)
    obj_laci_tengah.location = (1.55, 0.0, 0.0)
    print("Selesai ekspor meja_eksekutif.glb, laci_eksekutif_samping.glb, dan laci_eksekutif_tengah.glb!")


buat_meja_eksekutif_dan_laci()