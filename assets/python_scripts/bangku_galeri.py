import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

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

def buat_bangku_galeri():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kulit = buat_material("KulitMarunBangku", (0.24, 0.06, 0.06, 1.0), roughness=0.52)
    mat_kayu = buat_material("KayuBangkuGelap", (0.14, 0.08, 0.05, 1.0), roughness=0.55)
    mat_kuningan = buat_material("KancingKuningan", (0.76, 0.57, 0.20, 1.0), metallic=0.90, roughness=0.28)
    bagian = []

    lebar, dalam = 1.50, 0.52

    # 1. Bantalan kulit atas (Surface 0 agar warna kulit bisa diganti mudah di Godot)
    bagian.append(balok("BantalDasar", (lebar, dalam, 0.085), (0, 0, 0.41), mat_kulit))
    bagian.append(balok("BantalAtas", (lebar - 0.03, dalam - 0.03, 0.025), (0, 0, 0.455), mat_kulit))

    # 8 kancing kuningan kecil di permukaan bantalan
    for ix in (-0.52, -0.18, 0.18, 0.52):
        for iy in (-0.11, 0.11):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.011, location=(ix, iy, 0.466))
            o = bpy.context.active_object; o.scale = (1.0, 1.0, 0.45); bpy.ops.object.transform_apply(scale=True)
            o.data.materials.append(mat_kuningan); bagian.append(o)

    # 2. Rangka bingkai kayu bawah dudukan + 4 kaki meruncing + palang penguat
    bagian.append(balok("RangkaAtas", (lebar - 0.06, dalam - 0.06, 0.055), (0, 0, 0.34), mat_kayu))
    for ix in (-0.64, 0.64):
        for iy in (-0.18, 0.18):
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.020, radius2=0.034, depth=0.33, location=(ix, iy, 0.165))
            o = bpy.context.active_object; o.data.materials.append(mat_kayu); bagian.append(o)
        # Palang pendek samping
        bagian.append(balok("PalangSamping", (0.032, 0.36, 0.032), (ix, 0, 0.12), mat_kayu))

    # Palang panjang tengah bawah
    bagian.append(balok("PalangPanjang", (1.28, 0.036, 0.036), (0, 0, 0.12), mat_kayu))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "BangkuGaleri"
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "bangku_galeri.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_bangku_galeri()