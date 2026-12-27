import bpy
import bmesh
import os
import math
from mathutils import Vector

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.55, alpha=1.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
    return mat

def balok(nama, ukuran, lokasi, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj

def batang_antar(nama, p1, p2, tebal_x, tebal_y, mat):
    v1, v2 = Vector(p1), Vector(p2)
    arah = v2 - v1
    if arah.length < 1e-4:
        return None
    up = 'X' if abs(arah.normalized().dot(Vector((0, 1, 0)))) > 0.9 else 'Y'
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(v1 + v2) * 0.5)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (tebal_x, tebal_y, arah.length)
    obj.rotation_euler = arah.to_track_quat('Z', up).to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj

def titik_lengkung_gotik(hw, r, z_dasar, segmen=16):
    cx = r - hw
    sudut_puncak = math.acos(cx / r)
    titik = []
    for i in range(segmen + 1):
        t = i / segmen
        ang = math.pi - t * sudut_puncak
        titik.append((cx + r * math.cos(ang), z_dasar + r * math.sin(ang)))
    for i in range(1, segmen + 1):
        t = i / segmen
        ang = sudut_puncak * (1.0 - t)
        titik.append((-cx + r * math.cos(ang), z_dasar + r * math.sin(ang)))
    return titik

def buat_pita_lengkung(nama, pts_in, pts_out, y_depan, y_belakang, mat):
    mesh = bpy.data.meshes.new(nama)
    obj = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    n = len(pts_in)
    f_in = [bm.verts.new((x, y_depan, z)) for (x, z) in pts_in]
    f_out = [bm.verts.new((x, y_depan, z)) for (x, z) in pts_out]
    b_in = [bm.verts.new((x, y_belakang, z)) for (x, z) in pts_in]
    b_out = [bm.verts.new((x, y_belakang, z)) for (x, z) in pts_out]

    for i in range(n - 1):
        bm.faces.new((f_in[i], f_out[i], f_out[i + 1], f_in[i + 1]))
        bm.faces.new((b_in[i + 1], b_out[i + 1], b_out[i], b_in[i]))
        bm.faces.new((f_in[i], f_in[i + 1], b_in[i + 1], b_in[i]))
        bm.faces.new((f_out[i + 1], f_out[i], b_out[i], b_out[i + 1]))

    bm.faces.new((f_in[0], b_in[0], b_out[0], f_out[0]))
    bm.faces.new((f_out[-1], b_out[-1], b_in[-1], f_in[-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj

def buat_bidang_kaca_lengkung(nama, titik_xz, y_pos, mat, tebal=0.010):
    mesh = bpy.data.meshes.new(nama)
    obj = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    n = len(titik_xz)
    v_depan = [bm.verts.new((x, y_pos - tebal / 2, z)) for (x, z) in titik_xz]
    v_belakang = [bm.verts.new((x, y_pos + tebal / 2, z)) for (x, z) in titik_xz]
    bm.faces.new(v_depan)
    bm.faces.new(list(reversed(v_belakang)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_depan[i], v_depan[j], v_belakang[j], v_belakang[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj

def buat_fancy_window():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_batu = buat_material("BingkaiBatuTua", (0.28, 0.27, 0.28, 1.0), roughness=0.80)
    mat_kusen_gelap = buat_material("KusenKayuGelap", (0.12, 0.09, 0.08, 1.0), roughness=0.65)
    mat_daun_krem = buat_material("DaunJendelaKrem", (0.76, 0.75, 0.72, 1.0), roughness=0.55)
    mat_emas = buat_material("KisiKuninganEmas", (0.78, 0.56, 0.18, 1.0), metallic=0.88, roughness=0.30)
    mat_besi = buat_material("BesiTempaHitam", (0.04, 0.04, 0.05, 1.0), metallic=0.82, roughness=0.38)
    mat_kaca = buat_material("KacaBening", (0.72, 0.84, 0.90, 1.0), metallic=0.05, roughness=0.08, alpha=0.30)

    mat_kisi_atas = mat_emas
    mat_kisi_bawah = mat_besi

    hw_in = 0.47
    z_arch = 1.62
    r_in = 0.86
    d = 0.24
    bagian = []
    bagian_kaca = []

    # 1. PILAR KUSEN, AMBANG BAWAH, & BALOK TRANSOM
    bagian.append(balok("AmbangBawah", (1.28, d + 0.06, 0.07), (0.0, -0.02, 0.035), mat_batu))
    for sisi in (-1, 1):
        bagian.append(balok("PilarBatuLuar", (0.11, d, z_arch), (sisi * (hw_in + 0.095), 0.0, z_arch / 2), mat_batu))
        bagian.append(balok("KapitalPilar", (0.15, d + 0.03, 0.06), (sisi * (hw_in + 0.095), -0.01, z_arch - 0.02), mat_batu))
        bagian.append(balok("KusenDalam", (0.04, d - 0.04, z_arch), (sisi * (hw_in + 0.02), 0.0, z_arch / 2), mat_kusen_gelap))

    bagian.append(balok("BalokTransom", (2 * hw_in + 0.08, d - 0.04, 0.065), (0.0, 0.0, z_arch), mat_kusen_gelap))

    # 2. DUA DAUN JENDELA GANDA BERSEKAT (kaca dipisah ke bagian_kaca)
    y_daun = 0.02
    h_bawah = z_arch - 0.10
    z_mid_bawah = 0.07 + h_bawah / 2
    bagian_kaca.append(balok("KacaBawah", (2 * hw_in, 0.014, h_bawah), (0.0, y_daun + 0.015, z_mid_bawah), mat_kaca))
    bagian.append(balok("TiangTengah", (0.055, 0.045, h_bawah), (0.0, y_daun, z_mid_bawah), mat_daun_krem))
    bagian.append(balok("RangkaAtasDaun", (2 * hw_in, 0.045, 0.05), (0.0, y_daun, z_arch - 0.055), mat_daun_krem))
    bagian.append(balok("RangkaBawahDaun", (2 * hw_in, 0.045, 0.06), (0.0, y_daun, 0.10), mat_daun_krem))
    for sisi in (-1, 1):
        bagian.append(balok("RangkaSisiDaun", (0.045, 0.045, h_bawah), (sisi * (hw_in - 0.022), y_daun, z_mid_bawah), mat_daun_krem))
    for z_sekat in (0.45, 0.83, 1.21):
        bagian.append(balok("SekatKaca", (2 * hw_in - 0.04, 0.032, 0.026), (0.0, y_daun, z_sekat), mat_daun_krem))

    # 3. LENGKUNGAN RUNCING ATAS
    pts_kaca = titik_lengkung_gotik(hw_in, r_in, z_arch, segmen=18)
    pts_mid = titik_lengkung_gotik(hw_in + 0.04, r_in + 0.04, z_arch, segmen=18)
    pts_luar = titik_lengkung_gotik(hw_in + 0.15, r_in + 0.15, z_arch, segmen=18)

    bagian.append(buat_pita_lengkung("LengkungGelap", pts_kaca, pts_mid, -(d - 0.04) / 2, (d - 0.04) / 2, mat_kusen_gelap))
    bagian.append(buat_pita_lengkung("LengkungBatu", pts_mid, pts_luar, -d / 2, d / 2, mat_batu))
    bagian_kaca.append(buat_bidang_kaca_lengkung("KacaLengkung", pts_kaca, y_daun + 0.015, mat_kaca))

    # 4. KISI-KISI BELAH KETUPAT ATAS
    cx_in = r_in - hw_in
    r_batas = r_in - 0.015
    y_kisi_atas = y_daun - 0.008
    step_kisi = 0.115

    for arah_miring in (-1.0, 1.0):
        for k in range(-8, 12):
            c = k * step_kisi
            valid_pts = []
            for s in range(120):
                x = -hw_in + (2 * hw_in) * (s / 119.0)
                z = z_arch + arah_miring * x + c
                if z < z_arch + 0.015:
                    continue
                if (abs(x) + cx_in) ** 2 + (z - z_arch) ** 2 <= r_batas ** 2:
                    valid_pts.append((x, y_kisi_atas, z))
            if len(valid_pts) >= 2:
                batang = batang_antar("KisiAtas", valid_pts[0], valid_pts[-1], 0.014, 0.016, mat_kisi_atas)
                if batang:
                    bagian.append(batang)

    # 5. KISI-KISI BELAH KETUPAT BESI HITAM BAWAH
    y_kisi_bawah = -d / 2 + 0.035
    x_min, x_max = -hw_in + 0.012, hw_in - 0.012
    z_min, z_max = 0.082, z_arch - 0.042
    tinggi_kisi = z_max - z_min

    bagian.append(balok("BingkaiKisiBawah", (x_max - x_min + 0.02, 0.018, 0.018), (0.0, y_kisi_bawah, z_min), mat_kisi_bawah))
    bagian.append(balok("BingkaiKisiAtas", (x_max - x_min + 0.02, 0.018, 0.018), (0.0, y_kisi_bawah, z_max), mat_kisi_bawah))
    bagian.append(balok("BingkaiKisiKiri", (0.018, 0.018, tinggi_kisi), (x_min, y_kisi_bawah, (z_min + z_max) / 2), mat_kisi_bawah))
    bagian.append(balok("BingkaiKisiKanan", (0.018, 0.018, tinggi_kisi), (x_max, y_kisi_bawah, (z_min + z_max) / 2), mat_kisi_bawah))

    for k in range(-10, 22):
        c = k * step_kisi
        xa = max(x_min, -c)
        xb = min(x_max, tinggi_kisi - c)
        if xb - xa > 0.015:
            b1 = batang_antar("KisiBawahPos", (xa, y_kisi_bawah, z_min + xa + c), (xb, y_kisi_bawah, z_min + xb + c), 0.014, 0.016, mat_kisi_bawah)
            if b1:
                bagian.append(b1)

        xa2 = max(x_min, c - tinggi_kisi)
        xb2 = min(x_max, c)
        if xb2 - xa2 > 0.015:
            b2 = batang_antar("KisiBawahNeg", (xa2, y_kisi_bawah, z_min - xa2 + c), (xb2, y_kisi_bawah, z_min - xb2 + c), 0.014, 0.016, mat_kisi_bawah)
            if b2:
                bagian.append(b2)

    # Gabungkan rangka saja (FancyWindow) & kaca saja (FancyGlass)
    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = "FancyWindow"

    bpy.ops.object.select_all(action='DESELECT')
    for k in bagian_kaca:
        k.select_set(True)
    bpy.context.view_layer.objects.active = bagian_kaca[0]
    bpy.ops.object.join()
    kaca = bpy.context.active_object
    kaca.name = "FancyGlass"

    # Samakan origin keduanya di (0, 0, 0) lalu ekspor berdua dalam 1 file .glb
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    for obj in (hasil, kaca):
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    bpy.ops.object.select_all(action='DESELECT')
    hasil.select_set(True)
    kaca.select_set(True)
    out_path = os.path.join(EXPORT_DIR, "fancy_window.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor (rangka & kaca terpisah):", out_path)

buat_fancy_window()