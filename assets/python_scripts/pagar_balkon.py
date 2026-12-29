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

def gabung_objek(daftar, nama_baru, origin=(0.0, 0.0, 0.0)):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar:
        o.select_set(True)
    bpy.context.view_layer.objects.active = daftar[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_baru
    bpy.context.scene.cursor.location = origin
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return hasil

def ekspor_origin(obj, nama_file):
    pos_asli = obj.location.copy()
    obj.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, nama_file), export_format='GLB', use_selection=True)
    obj.location = pos_asli

def buat_segmen_pagar(panjang, nama_obj, mat_kayu, mat_besi, mat_kuningan):
    p_parts = [
        balok("PlintBawah", (panjang, 0.08, 0.075), (0.0, 0.0, 0.0375), mat_kayu),
        balok("RelBesiBawah", (panjang, 0.03, 0.022), (0.0, 0.0, 0.13), mat_besi),
        balok("RelBesiAtas", (panjang, 0.03, 0.022), (0.0, 0.0, 0.90), mat_besi),
        balok("PeganganBawah", (panjang, 0.068, 0.028), (0.0, 0.0, 0.945), mat_kayu),
        balok("PeganganAtas", (panjang, 0.092, 0.042), (0.0, 0.0, 0.979), mat_kayu),
    ]

    jumlah = max(2, round((panjang - 0.12) / 0.15) + 1)
    margin = min(0.08, panjang * 0.20)
    for i in range(jumlah):
        xj = -panjang / 2 + margin + i * ((panjang - 2 * margin) / (jumlah - 1))
        p_parts.append(balok("Jeruji", (0.018, 0.018, 0.84), (xj, 0.0, 0.515), mat_besi))
        p_parts.append(balok("CincinTengah", (0.028, 0.028, 0.036), (xj, 0.0, 0.52), mat_kuningan))
        if i % 2 == 0:
            p_parts.append(balok("CincinAtas", (0.025, 0.025, 0.020), (xj, 0.0, 0.78), mat_kuningan))
            p_parts.append(balok("CincinBawah", (0.025, 0.025, 0.020), (xj, 0.0, 0.26), mat_kuningan))

    return gabung_objek(p_parts, nama_obj, (0.0, 0.0, 0.0))

def buat_semua_pagar():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuPagarGelap", (0.14, 0.08, 0.05, 1.0), roughness=0.55)
    mat_besi = buat_material("BesiTempaPagar", (0.07, 0.08, 0.09, 1.0), metallic=0.85, roughness=0.38)
    mat_kuningan = buat_material("AksenKuninganPagar", (0.76, 0.57, 0.20, 1.0), metallic=0.90, roughness=0.28)

    ukuran_list = [
        (2.00, "PagarBalkon_2m",  "pagar_balkon_2m.glb",  0.0),
        (1.00, "PagarBalkon_1m",  "pagar_balkon_1m.glb",  2.0),
        (0.60, "PagarBalkon_06m", "pagar_balkon_06m.glb", 3.3),
        (0.30, "PagarBalkon_03m", "pagar_balkon_03m.glb", 4.2),
    ]

    for panjang, nama, file_glb, pos_x in ukuran_list:
        obj = buat_segmen_pagar(panjang, nama, mat_kayu, mat_besi, mat_kuningan)
        ekspor_origin(obj, file_glb)
        obj.location = (pos_x, 0.0, 0.0)

    t_parts = [
        balok("DasarTiang", (0.145, 0.145, 0.10), (0.0, 0.0, 0.05), mat_kayu),
        balok("BatangTiang", (0.11, 0.11, 0.88), (0.0, 0.0, 0.54), mat_kayu),
        balok("LisKuninganTiang", (0.122, 0.122, 0.024), (0.0, 0.0, 0.94), mat_kuningan),
        balok("TopiTiang", (0.14, 0.14, 0.045), (0.0, 0.0, 1.00), mat_kayu),
        balok("PuncakTiang", (0.09, 0.09, 0.045), (0.0, 0.0, 1.045), mat_kayu),
    ]
    tiang = gabung_objek(t_parts, "TiangPagarSudut", (0.0, 0.0, 0.0))
    ekspor_origin(tiang, "tiang_pagar.glb")
    tiang.location = (-1.2, 0.0, 0.0)
    print("Berhasil ekspor semua ukuran pagar balkon!")

buat_semua_pagar()