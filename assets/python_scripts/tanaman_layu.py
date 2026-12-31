import bpy
import bmesh
import os
import math
import random
from mathutils import Vector

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"


def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def buat_material(nama, rgba, metallic=0.0, roughness=0.75, double_sided=False):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def silinder_taper(nama, r_bawah, r_atas, tinggi, z_bawah, mat, seg=24):
    mesh = bpy.data.meshes.new(nama)
    obj = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    v_b = [bm.verts.new((r_bawah * math.cos(2 * math.pi * i / seg), r_bawah * math.sin(2 * math.pi * i / seg), z_bawah)) for i in range(seg)]
    v_a = [bm.verts.new((r_atas * math.cos(2 * math.pi * i / seg), r_atas * math.sin(2 * math.pi * i / seg), z_bawah + tinggi)) for i in range(seg)]

    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((v_b[i], v_b[j], v_a[j], v_a[i]))
    bm.faces.new(list(reversed(v_b)))
    bm.faces.new(v_a)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    return obj


def buat_pot(bagian, r_bawah, r_atas, tinggi, mat_pot, mat_tanah):
    # Badan pot kerucut klasik + bibir tebal atas + cincin dekorasi + tanah kering
    bagian.append(silinder_taper("BadanPot", r_bawah, r_atas, tinggi * 0.86, 0.0, mat_pot))
    bagian.append(silinder_taper("BibirPot", r_atas * 1.07, r_atas * 1.10, tinggi * 0.14, tinggi * 0.86, mat_pot))
    bagian.append(silinder_taper("CincinPot", r_atas * 0.96, r_atas * 0.98, tinggi * 0.05, tinggi * 0.68, mat_pot))
    # Tanah kering sedikit cekung di dalam pot
    bagian.append(silinder_taper("TanahKering", r_atas * 0.90, r_atas * 0.95, 0.03, tinggi * 0.86, mat_tanah))


def batang_lengkung(bagian, titik_list, r_awal, r_akhir, mat_batang):
    for i in range(len(titik_list) - 1):
        v1 = Vector(titik_list[i])
        v2 = Vector(titik_list[i + 1])
        arah = v2 - v1
        if arah.length < 1e-4:
            continue
        t = (i + 0.5) / max(1, len(titik_list) - 1)
        rad = r_awal * (1.0 - t) + r_akhir * t
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=rad, depth=arah.length + rad * 0.4, location=(v1 + v2) * 0.5)
        obj = bpy.context.active_object
        up = 'X' if abs(arah.normalized().dot(Vector((0, 1, 0)))) > 0.9 else 'Y'
        obj.rotation_euler = arah.to_track_quat('Z', up).to_euler()
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        for p in obj.data.polygons:
            p.use_smooth = True
        obj.data.materials.append(mat_batang)
        bagian.append(obj)


def buat_daun_layu(nama, asal, yaw, panjang, lebar, naik, layu_turun, miring_roll, mat, n_seg=6):
    # Daun melengkung terkulai (drooping) dengan lipatan tulang tengah V-shape
    mesh = bpy.data.meshes.new(nama)
    obj = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    ox, oy, oz = asal
    ca, sa = math.cos(yaw), math.sin(yaw)
    cr, sr = math.cos(miring_roll), math.sin(miring_roll)

    rows = []
    for i in range(n_seg + 1):
        t = i / n_seg
        # Profil lebar daun membulat di tengah & meruncing di ujung
        w = max(0.0025, lebar * 0.5 * math.sin(math.pi * (t ** 0.72)))
        # Lengkungan layu: awalnya sedikit naik, lalu terkulai jatuh ke bawah
        dist = panjang * (t - 0.14 * (t ** 2.6))
        z_mid = naik * t - layu_turun * (t ** 1.85)
        lipat = w * 0.16

        row = []
        for s_lat, z_add in [(-w, lipat), (0.0, 0.0), (w, lipat)]:
            # Roll daun sedikit agar terasa lemas/tidak kaku
            lx = s_lat * cr - z_add * sr
            lz = s_lat * sr + z_add * cr + z_mid
            ly = dist
            wx = ox + lx * ca - ly * sa
            wy = oy + lx * sa + ly * ca
            wz = oz + lz
            row.append(bm.verts.new((wx, wy, wz)))
        rows.append(row)

    for i in range(n_seg):
        bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
        bm.faces.new((rows[i][1], rows[i][2], rows[i + 1][2], rows[i + 1][1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    return obj


def pilih_mat_daun(mat_olive, mat_kuning, mat_kering, rasio_tinggi):
    r = random.random()
    # Daun bagian bawah lebih sering menguning/kering
    if r < (0.24 - 0.14 * rasio_tinggi):
        return mat_kering
    if r < (0.58 - 0.18 * rasio_tinggi):
        return mat_kuning
    return mat_olive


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


def buat_semua_tanaman():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)
    random.seed(42)

    # Palet warna sedikit layu (kusam, tidak hijau neon)
    mat_pot_terakota = buat_material("PotTerakotaTua", (0.26, 0.13, 0.08, 1.0), roughness=0.82)
    mat_pot_gelap = buat_material("PotKeramikGelap", (0.11, 0.10, 0.095, 1.0), roughness=0.62)
    mat_pot_krem = buat_material("PotKeramikKremTua", (0.36, 0.31, 0.25, 1.0), roughness=0.70)
    mat_tanah = buat_material("TanahKering", (0.085, 0.062, 0.045, 1.0), roughness=0.96)
    mat_batang = buat_material("BatangKayuLayu", (0.14, 0.11, 0.072, 1.0), roughness=0.88)

    mat_olive = buat_material("DaunHijauLayu", (0.13, 0.20, 0.09, 1.0), roughness=0.72, double_sided=True)
    mat_kuning = buat_material("DaunMenguning", (0.25, 0.24, 0.10, 1.0), roughness=0.78, double_sided=True)
    mat_kering = buat_material("DaunKeringCoklat", (0.20, 0.13, 0.065, 1.0), roughness=0.88, double_sided=True)

    # ==========================================================
    # 1. TANAMAN BESAR POT (Ficus / Pohon Ruang Tua, tinggi ~1.35 m)
    # ==========================================================
    b1 = []
    buat_pot(b1, 0.14, 0.20, 0.42, mat_pot_terakota, mat_tanah)

    # 3 batang berkayu agak miring lemas
    batang_list = [
        [(0.0, 0.0, 0.38), (0.02, -0.02, 0.68), (0.06, -0.05, 0.98), (0.11, -0.09, 1.24)],
        [(-0.02, 0.01, 0.38), (-0.07, 0.04, 0.66), (-0.13, 0.07, 0.92), (-0.19, 0.10, 1.12)],
        [(0.01, 0.02, 0.38), (0.05, 0.08, 0.62), (0.09, 0.14, 0.85), (0.14, 0.19, 1.00)],
    ]
    for pts in batang_list:
        batang_lengkung(b1, pts, 0.020, 0.008, mat_batang)
        # Sebar daun lebar terkulai sepanjang batang atas
        for idx in range(1, len(pts)):
            p_node = pts[idx]
            rasio = idx / (len(pts) - 1)
            jumlah_daun = 4 if idx < len(pts) - 1 else 6
            for k in range(jumlah_daun):
                yaw = (2 * math.pi * k / jumlah_daun) + random.uniform(-0.35, 0.35)
                panjang = random.uniform(0.22, 0.32) * (1.05 - 0.15 * rasio)
                lebar = random.uniform(0.095, 0.145)
                naik = random.uniform(0.03, 0.09)
                layu = random.uniform(0.14, 0.24)  # Terkulai turun
                roll = random.uniform(-0.35, 0.35)
                asal = (
                    p_node[0] + random.uniform(-0.02, 0.02),
                    p_node[1] + random.uniform(-0.02, 0.02),
                    p_node[2] + random.uniform(-0.05, 0.03),
                )
                mat_d = pilih_mat_daun(mat_olive, mat_kuning, mat_kering, rasio)
                b1.append(buat_daun_layu("DaunBesar", asal, yaw, panjang, lebar, naik, layu, roll, mat_d))

    # 3 helai daun kering gugur di atas tanah pot
    for k in range(3):
        ang = k * 2.1 + 0.4
        b1.append(buat_daun_layu("DaunGugur", (0.06 * math.cos(ang), 0.06 * math.sin(ang), 0.395), ang + 1.0, 0.12, 0.06, 0.008, 0.012, 0.15, mat_kering, n_seg=4))

    obj_besar = gabung_dan_ekspor(b1, "TanamanBesarLayu", "tanaman_besar_pot.glb")

    # ==========================================================
    # 2. TANAMAN SEDANG PAKIS / DRACAENA LAYU (tinggi ~0.78 m)
    # ==========================================================
    b2 = []
    buat_pot(b2, 0.11, 0.15, 0.30, mat_pot_gelap, mat_tanah)

    # 20 pelepah daun panjang melengkung jatuh melewati bibir pot
    for i in range(20):
        lapis = 0 if i < 9 else 1  # 0 = luar lebih terkulai, 1 = tengah sedikit tegak lalu layu
        yaw = (2 * math.pi * i / (9 if lapis == 0 else 11)) + random.uniform(-0.22, 0.22)
        r_asal = 0.045 if lapis == 0 else 0.020
        asal = (r_asal * math.cos(yaw), r_asal * math.sin(yaw), 0.28)
        panjang = random.uniform(0.42, 0.56) if lapis == 0 else random.uniform(0.38, 0.50)
        lebar = random.uniform(0.055, 0.080)
        naik = random.uniform(0.20, 0.30) if lapis == 0 else random.uniform(0.36, 0.48)
        layu = random.uniform(0.32, 0.44) if lapis == 0 else random.uniform(0.26, 0.36)
        roll = random.uniform(-0.30, 0.30)
        mat_d = pilih_mat_daun(mat_olive, mat_kuning, mat_kering, 0.35 if lapis == 0 else 0.75)
        b2.append(buat_daun_layu("DaunPakis", asal, yaw, panjang, lebar, naik, layu, roll, mat_d, n_seg=7))

    obj_sedang = gabung_dan_ekspor(b2, "TanamanSedangLayu", "tanaman_sedang_pakis.glb")

    # ==========================================================
    # 3. TANAMAN KECIL MEJA (Pot Kecil Sedikit Layu, tinggi ~0.34 m)
    # ==========================================================
    b3 = []
    buat_pot(b3, 0.055, 0.078, 0.14, mat_pot_krem, mat_tanah)

    # 12 tangkai & daun meja terkulai manis di tepi pot
    for i in range(12):
        lapis = 0 if i < 7 else 1
        yaw = (2 * math.pi * i / (7 if lapis == 0 else 5)) + random.uniform(-0.25, 0.25)
        r_asal = 0.025 if lapis == 0 else 0.010
        p0 = (r_asal * math.cos(yaw), r_asal * math.sin(yaw), 0.13)
        p1 = ((r_asal + 0.055) * math.cos(yaw), (r_asal + 0.055) * math.sin(yaw), 0.19 if lapis == 0 else 0.24)
        batang_lengkung(b3, [p0, p1], 0.0045, 0.003, mat_batang)

        panjang = random.uniform(0.11, 0.16)
        lebar = random.uniform(0.055, 0.082)
        naik = random.uniform(0.015, 0.04) if lapis == 0 else random.uniform(0.03, 0.06)
        layu = random.uniform(0.07, 0.12)
        roll = random.uniform(-0.35, 0.35)
        mat_d = pilih_mat_daun(mat_olive, mat_kuning, mat_kering, 0.3 if lapis == 0 else 0.8)
        b3.append(buat_daun_layu("DaunKecil", p1, yaw, panjang, lebar, naik, layu, roll, mat_d, n_seg=5))

    obj_kecil = gabung_dan_ekspor(b3, "TanamanKecilLayu", "tanaman_kecil_meja.glb")

    # Geser di viewport Blender agar ketiganya kelihatan berjejer rapi
    obj_sedang.location = (0.95, 0.0, 0.0)
    obj_kecil.location = (1.65, 0.0, 0.0)
    print("Selesai ekspor 3 aset tanaman layu!")


buat_semua_tanaman()