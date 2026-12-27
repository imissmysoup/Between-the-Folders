import bpy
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

def buat_awning_window():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kusen = buat_material("KusenPutihTua", (0.64, 0.66, 0.68, 1.0), roughness=0.48)
    mat_sash = buat_material("DaunPutihTua", (0.72, 0.74, 0.76, 1.0), roughness=0.42)
    mat_karet = buat_material("LisKaretGelap", (0.10, 0.11, 0.12, 1.0), roughness=0.80)
    mat_besi = buat_material("EngselBesi", (0.62, 0.64, 0.67, 1.0), metallic=0.88, roughness=0.28)
    mat_tuas = buat_material("TuasHitam", (0.06, 0.06, 0.07, 1.0), metallic=0.40, roughness=0.45)
    mat_kaca = buat_material("KacaBening", (0.72, 0.84, 0.90, 1.0), metallic=0.05, roughness=0.08, alpha=0.30)

    w, h, d = 1.00, 0.72, 0.14
    t = 0.055
    bagian = []

    # 1. KUSEN LUAR & FLANGE
    bagian.append(balok("KusenAtas", (w, d, t), (0.0, 0.0, h / 2 - t / 2), mat_kusen))
    bagian.append(balok("KusenBawah", (w, d, t), (0.0, 0.0, -h / 2 + t / 2), mat_kusen))
    bagian.append(balok("KusenKiri", (t, d, h - 2 * t), (-w / 2 + t / 2, 0.0, 0.0), mat_kusen))
    bagian.append(balok("KusenKanan", (t, d, h - 2 * t), (w / 2 - t / 2, 0.0, 0.0), mat_kusen))

    f_w, f_t = 0.04, 0.012
    y_flange = -d / 2 - f_t / 2
    bagian.append(balok("FlangeAtas", (w + 2 * f_w, f_t, f_w), (0.0, y_flange, h / 2 + f_w / 2 - 0.01), mat_kusen))
    bagian.append(balok("FlangeBawah", (w + 2 * f_w, f_t, f_w), (0.0, y_flange, -h / 2 - f_w / 2 + 0.01), mat_kusen))
    bagian.append(balok("FlangeKiri", (f_w, f_t, h), (-w / 2 - f_w / 2 + 0.01, y_flange, 0.0), mat_kusen))
    bagian.append(balok("FlangeKanan", (f_w, f_t, h), (w / 2 + f_w / 2 - 0.01, y_flange, 0.0), mat_kusen))

    # 2. DAUN JENDELA JUNGKIT (rangka dipisah dari kaca)
    sw, sh, sd, st = w - 2 * t - 0.01, h - 2 * t - 0.01, 0.045, 0.06
    sash_parts = [
        balok("SashAtas", (sw, sd, st), (0.0, 0.0, sh / 2 - st / 2), mat_sash),
        balok("SashBawah", (sw, sd, st), (0.0, 0.0, -sh / 2 + st / 2), mat_sash),
        balok("SashKiri", (st, sd, sh - 2 * st), (-sw / 2 + st / 2, 0.0, 0.0), mat_sash),
        balok("SashKanan", (st, sd, sh - 2 * st), (sw / 2 - st / 2, 0.0, 0.0), mat_sash),
        balok("KaretBawah", (sw + 0.004, 0.01, 0.012), (0.0, -sd / 2 + 0.005, -sh / 2 - 0.002), mat_karet),
    ]

    # Kaca dibuat sebagai objek terpisah agar Cast Shadow bisa dimatikan sendiri di Godot
    kaca = balok("AwningGlass", (sw - 2 * st + 0.01, 0.008, sh - 2 * st + 0.01), (0.0, 0.0, 0.0), mat_kaca)

    bpy.ops.object.select_all(action='DESELECT')
    for sp in sash_parts:
        sp.select_set(True)
    bpy.context.view_layer.objects.active = sash_parts[0]
    bpy.ops.object.join()
    sash = bpy.context.active_object
    sash.name = "DaunJungkit"

    # Putar rangka daun & kaca bersama dengan engsel yang persis sama
    y_engsel = d / 2 - sd / 2
    sudut_buka = math.radians(26.0)
    for obj_miring in (sash, kaca):
        bpy.ops.object.select_all(action='DESELECT')
        obj_miring.select_set(True)
        bpy.context.view_layer.objects.active = obj_miring
        bpy.context.scene.cursor.location = (0.0, 0.0, sh / 2)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        obj_miring.location = (0.0, y_engsel, sh / 2)
        obj_miring.rotation_euler = (sudut_buka, 0.0, 0.0)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    bagian.append(sash)

    # 3. LENGAN ENGSEL SAMPING & TUAS PENGUNCI
    panjang_lengan = sh * 0.55
    y_sash_tengah = y_engsel + math.sin(sudut_buka) * panjang_lengan
    z_sash_tengah = sh / 2 - math.cos(sudut_buka) * panjang_lengan
    for sisi_x in (-sw / 2 - 0.003, sw / 2 + 0.003):
        lengan = batang_antar(
            "LenganEngsel",
            (sisi_x, y_engsel - 0.03, z_sash_tengah - 0.05),
            (sisi_x, y_sash_tengah, z_sash_tengah),
            0.008, 0.016, mat_besi
        )
        if lengan:
            bagian.append(lengan)

    bagian.append(balok("DudukanTuas", (0.018, 0.022, 0.11), (w / 2 - t - 0.012, -d / 2 + 0.03, -0.06), mat_tuas))
    bagian.append(balok("PeganganTuas", (0.012, 0.048, 0.018), (w / 2 - t - 0.024, -d / 2 + 0.012, -0.04), mat_tuas))

    # Gabungkan rangka kusen saja (tanpa kaca)
    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = "AwningWindow"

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
    out_path = os.path.join(EXPORT_DIR, "awning_window.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor (rangka & kaca terpisah):", out_path)

buat_awning_window()