import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.9, roughness=0.28):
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

def buat_kunci_laci():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    # Warna perak/nikel kusam (kontras jelas dengan kunci pintu kuningan)
    mat_nikel = buat_material("LogamNikelKunci", (0.74, 0.77, 0.80, 1.0), metallic=0.92, roughness=0.26)
    mat_alur = buat_material("AlurGelapKunci", (0.45, 0.48, 0.52, 1.0), metallic=0.85, roughness=0.40)

    bagian = []
    t = 0.0045
    z = t / 2  # Terbaring datar tepat di atas permukaan (z >= 0)

    # 1. KEPALA KUNCI PIPIH BERLUBANG (khas kunci laci/lemari kantor, di sisi +Y)
    # 4 sisi membentuk kepala persegi dengan lubang gantungan di tengah
    bagian.append(balok("KepalaAtas", (0.036, 0.009, t), (0.0, 0.048, z), mat_nikel))
    bagian.append(balok("KepalaBawah", (0.036, 0.011, t), (0.0, 0.022, z), mat_nikel))
    bagian.append(balok("KepalaKiri", (0.010, 0.022, t), (-0.013, 0.035, z), mat_nikel))
    bagian.append(balok("KepalaKanan", (0.010, 0.022, t), (0.013, 0.035, z), mat_nikel))
    # Bahu penyempit menuju bilah kunci
    bagian.append(balok("BahuKunci", (0.022, 0.009, t), (0.0, 0.013, z), mat_nikel))

    # 2. BILAH KUNCI PIPIH + ALUR GARIS TENGAH (menjulur ke -Y)
    bagian.append(balok("BilahUtama", (0.010, 0.068, t * 0.78), (-0.001, -0.024, z), mat_nikel))
    bagian.append(balok("AlurTengah", (0.0025, 0.060, t * 0.90), (-0.002, -0.024, z), mat_alur))
    # Ujung lancip kunci
    bagian.append(balok("UjungKunci", (0.007, 0.007, t * 0.72), (-0.002, -0.060, z), mat_nikel))

    # 3. EMPAT GERIGI KECIL KHAS KUNCI LACI (bervariasi tingginya)
    gerigi = [
        (-0.004, 0.0055, 0.008),
        (-0.017, 0.0075, 0.009),
        (-0.032, 0.0045, 0.008),
        (-0.046, 0.0070, 0.010),
    ]
    for gy, lebar_g, panjang_g in gerigi:
        bagian.append(balok("Gerigi", (lebar_g, panjang_g, t * 0.72), (0.004 + lebar_g / 2, gy, z), mat_nikel))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "KunciLaci"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "kunci_laci.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_kunci_laci()