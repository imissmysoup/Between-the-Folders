import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.7):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def tambah_balok(nama, ukuran, lokasi, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    return obj

def buat_rak_arsip():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuRakTua", (0.16, 0.10, 0.06, 1.0), metallic=0.05, roughness=0.75)

    lebar, dalam, tinggi = 1.20, 0.42, 2.10
    tebal_tiang = 0.05
    bagian = []

    # 4 tiang sudut
    for ix in (-1, 1):
        for iy in (-1, 1):
            x = ix * (lebar / 2 - tebal_tiang / 2)
            y = iy * (dalam / 2 - tebal_tiang / 2)
            bagian.append(tambah_balok("Tiang", (tebal_tiang, tebal_tiang, tinggi), (x, y, tinggi / 2), mat_kayu))

    # Panel belakang tipis (muka rak menghadap -Y di Blender = +Z di Godot)
    bagian.append(tambah_balok("PanelBelakang", (lebar - 0.04, 0.02, tinggi - 0.08), (0, dalam / 2 - 0.01, tinggi / 2), mat_kayu))

    # 5 papan ambalan kosong
    for idx, zp in enumerate([0.10, 0.58, 1.06, 1.54, 2.02]):
        bagian.append(tambah_balok(f"Papan_{idx}", (lebar - 0.02, dalam - 0.02, 0.03), (0, 0, zp), mat_kayu))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    rak = bpy.context.active_object
    rak.name = "RakArsip"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "rak_arsip.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor rak kosong:", out_path)

buat_rak_arsip()