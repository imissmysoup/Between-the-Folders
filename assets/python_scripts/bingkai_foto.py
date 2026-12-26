import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.6):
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

def buat_bingkai_foto():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuBingkai", (0.18, 0.10, 0.05, 1.0), roughness=0.55)
    mat_emas = buat_material("LisKuningan", (0.72, 0.56, 0.22, 1.0), metallic=0.80, roughness=0.35)
    mat_kanvas = buat_material("KertasFotoSepia", (0.76, 0.71, 0.60, 1.0), roughness=0.90)
    mat_siluet = buat_material("TintaFotoTua", (0.20, 0.18, 0.16, 1.0), roughness=0.85)

    lebar, tinggi, tebal = 0.64, 0.50, 0.04
    lis = 0.045
    bagian = []

    # Papan belakang & kertas kanvas foto (menghadap -Y di Blender = +Z di Godot)
    bagian.append(balok("PapanBelakang", (lebar - 0.02, 0.012, tinggi - 0.02), (0.0, -0.006, 0.0), mat_kayu))
    bagian.append(balok("KanvasFoto", (lebar - 2 * lis, 0.006, tinggi - 2 * lis), (0.0, -0.015, 0.0), mat_kanvas))

    # 4 batang bingkai kayu luar
    bagian.append(balok("BingkaiAtas", (lebar, tebal, lis), (0.0, -tebal / 2, tinggi / 2 - lis / 2), mat_kayu))
    bagian.append(balok("BingkaiBawah", (lebar, tebal, lis), (0.0, -tebal / 2, -tinggi / 2 + lis / 2), mat_kayu))
    bagian.append(balok("BingkaiKiri", (lis, tebal, tinggi - 2 * lis), (-lebar / 2 + lis / 2, -tebal / 2, 0.0), mat_kayu))
    bagian.append(balok("BingkaiKanan", (lis, tebal, tinggi - 2 * lis), (lebar / 2 - lis / 2, -tebal / 2, 0.0), mat_kayu))

    # 4 lis dalam kuningan tipis
    w_in, h_in, t_lis = lebar - 2 * lis, tinggi - 2 * lis, 0.012
    bagian.append(balok("LisAtas", (w_in, 0.025, t_lis), (0.0, -0.018, h_in / 2 - t_lis / 2), mat_emas))
    bagian.append(balok("LisBawah", (w_in, 0.025, t_lis), (0.0, -0.018, -h_in / 2 + t_lis / 2), mat_emas))
    bagian.append(balok("LisKiri", (t_lis, 0.025, h_in - 2 * t_lis), (-w_in / 2 + t_lis / 2, -0.018, 0.0), mat_emas))
    bagian.append(balok("LisKanan", (t_lis, 0.025, h_in - 2 * t_lis), (w_in / 2 - t_lis / 2, -0.018, 0.0), mat_emas))

    # Siluet arsip sederhana di foto + plakat nomor kuningan di bingkai bawah
    bagian.append(balok("SiluetRakFoto", (0.22, 0.004, 0.24), (-0.06, -0.019, -0.02), mat_siluet))
    bagian.append(balok("PlakatNomor", (0.14, 0.008, 0.026), (0.0, -tebal - 0.003, -tinggi / 2 + lis / 2), mat_emas))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    bingkai = bpy.context.active_object
    bingkai.name = "BingkaiFoto"
    # Origin tepat di bidang belakang (0, 0, 0) agar menempel rata di dinding Godot
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "bingkai_foto.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_bingkai_foto()