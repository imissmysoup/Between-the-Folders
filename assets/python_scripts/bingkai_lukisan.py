import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

# Format: (nama_obj, nama_file_glb, lebar_kanvas_m, tinggi_kanvas_m, pos_x_preview)
DAFTAR_LUKISAN = [
    ("Bingkai_MonaLisa",     "bingkai_mona_lisa.glb",     0.530, 0.770, -2.2),
    ("Bingkai_PearlEarring", "bingkai_pearl_earring.glb", 0.390, 0.445, -1.2),
    ("Bingkai_Wanderer",     "bingkai_wanderer.glb",      0.748, 0.948,  0.0),
    ("Bingkai_StarryNight",  "bingkai_starry_night.glb",  0.921, 0.737,  1.3),
    ("Bingkai_TheScream",    "bingkai_the_scream.glb",    0.735, 0.910,  2.6),
]

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.55):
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

def buat_satu_bingkai(nama_obj, nama_file, w_kanvas, h_kanvas, pos_x, mat_kanvas, mat_kayu, mat_emas):
    tebal = 0.045
    lis = 0.055
    w_total = w_kanvas + 2 * lis
    h_total = h_kanvas + 2 * lis
    bagian = []

    # 1. KANVAS LUKISAN (plane UV bersih menghadap -Y = +Z Godot, PERTAMA agar jadi Surface 0!)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, -0.018, 0.0), rotation=(math.radians(90.0), 0.0, 0.0))
    kanvas = bpy.context.active_object
    kanvas.name = "KanvasLukisan"
    kanvas.scale = (w_kanvas, h_kanvas, 1.0)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    kanvas.data.materials.append(mat_kanvas)
    bagian.append(kanvas)

    # 2. Papan belakang & 4 batang bingkai kayu luar
    bagian.append(balok("PapanBelakang", (w_total - 0.02, 0.012, h_total - 0.02), (0.0, -0.006, 0.0), mat_kayu))
    bagian.append(balok("BingkaiAtas", (w_total, tebal, lis), (0.0, -tebal / 2, h_total / 2 - lis / 2), mat_kayu))
    bagian.append(balok("BingkaiBawah", (w_total, tebal, lis), (0.0, -tebal / 2, -h_total / 2 + lis / 2), mat_kayu))
    bagian.append(balok("BingkaiKiri", (lis, tebal, h_kanvas), (-w_total / 2 + lis / 2, -tebal / 2, 0.0), mat_kayu))
    bagian.append(balok("BingkaiKanan", (lis, tebal, h_kanvas), (w_total / 2 - lis / 2, -tebal / 2, 0.0), mat_kayu))

    # 3. Lis emas dalam & plakat kecil di bingkai bawah
    t_lis = 0.014
    bagian.append(balok("LisAtas", (w_kanvas + t_lis, 0.028, t_lis), (0.0, -0.022, h_kanvas / 2 + t_lis / 2 - 0.002), mat_emas))
    bagian.append(balok("LisBawah", (w_kanvas + t_lis, 0.028, t_lis), (0.0, -0.022, -h_kanvas / 2 - t_lis / 2 + 0.002), mat_emas))
    bagian.append(balok("LisKiri", (t_lis, 0.028, h_kanvas), (-w_kanvas / 2 - t_lis / 2 + 0.002, -0.022, 0.0), mat_emas))
    bagian.append(balok("LisKanan", (t_lis, 0.028, h_kanvas), (w_kanvas / 2 + t_lis / 2 - 0.002, -0.022, 0.0), mat_emas))
    bagian.append(balok("PlakatBawah", (min(0.18, w_kanvas * 0.45), 0.008, 0.028), (0.0, -tebal - 0.003, -h_total / 2 + lis / 2), mat_emas))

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
    hasil.location = (pos_x, 0.0, 0.0)
    print("Berhasil ekspor:", nama_file)

def bangun_semua_bingkai():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)
    mat_kanvas = buat_material("KanvasPlaceholder", (0.78, 0.74, 0.66, 1.0), roughness=0.75)
    mat_kayu = buat_material("KayuBingkaiGaleri", (0.16, 0.09, 0.045, 1.0), roughness=0.52)
    mat_emas = buat_material("LisEmasGaleri", (0.76, 0.57, 0.22, 1.0), metallic=0.88, roughness=0.30)

    for nama_obj, nama_file, w, h, px in DAFTAR_LUKISAN:
        buat_satu_bingkai(nama_obj, nama_file, w, h, px, mat_kanvas, mat_kayu, mat_emas)

bangun_semua_bingkai()