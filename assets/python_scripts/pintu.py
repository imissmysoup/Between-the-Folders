import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.65):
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

def silinder(nama, radius, tinggi, lokasi, rotasi, mat):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=tinggi, location=lokasi, rotation=rotasi)
    obj = bpy.context.active_object
    obj.name = nama
    bpy.ops.object.transform_apply(rotation=True)
    obj.data.materials.append(mat)
    return obj

def gabung_objek(daftar, nama_baru, titik_origin):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar:
        o.select_set(True)
    bpy.context.view_layer.objects.active = daftar[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_baru
    bpy.context.scene.cursor.location = titik_origin
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return hasil

def ekspor_pada_origin(obj, nama_file):
    pos_asli = obj.location.copy()
    obj.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, nama_file), export_format='GLB', use_selection=True)
    obj.location = pos_asli

def buat_pintu_arsip():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kusen = buat_material("KayuKusenGelap", (0.14, 0.08, 0.05, 1.0), roughness=0.70)
    mat_pintu = buat_material("KayuDaunPintu", (0.22, 0.13, 0.07, 1.0), roughness=0.60)
    mat_panel = buat_material("KayuPanelPintu", (0.17, 0.10, 0.05, 1.0), roughness=0.65)
    mat_kuningan = buat_material("GagangKuningan", (0.74, 0.56, 0.20, 1.0), metallic=0.88, roughness=0.30)
    mat_besi = buat_material("EngselBesi", (0.22, 0.23, 0.25, 1.0), metallic=0.80, roughness=0.45)

    # --- 1. KUSEN PINTU ---
    k_parts = [
        balok("TiangKusenKiri", (0.07, 0.16, 2.17), (-0.485, 0.0, 1.085), mat_kusen),
        balok("TiangKusenKanan", (0.07, 0.16, 2.17), (0.485, 0.0, 1.085), mat_kusen),
        balok("AmbangAtas", (1.08, 0.18, 0.08), (0.0, 0.0, 2.14), mat_kusen),
    ]
    kusen = gabung_objek(k_parts, "KusenPintu", (0.0, 0.0, 0.0))

    # --- 2. DAUN PINTU (tanpa tuas gagang agar gagang bisa berputar terpisah) ---
    x_gagang = -0.35
    p_parts = [
        balok("DaunUtama", (0.89, 0.045, 2.09), (0.0, 0.0, 1.045), mat_pintu),
        balok("PlatKunci", (0.045, 0.058, 0.18), (x_gagang, 0.0, 1.00), mat_kuningan),
    ]
    for z_panel, h_panel in [(1.52, 0.72), (0.58, 0.78)]:
        p_parts.append(balok("PanelTimbul", (0.64, 0.057, h_panel), (0.0, 0.0, z_panel), mat_panel))
        p_parts.append(balok("IsiPanel", (0.54, 0.063, h_panel - 0.10), (0.0, 0.0, z_panel), mat_pintu))
    for hz in (0.32, 1.05, 1.78):
        p_parts.append(silinder("Engsel", 0.012, 0.08, (0.445, -0.025, hz), (0, 0, 0), mat_besi))

    daun = gabung_objek(p_parts, "DaunPintu", (0.445, 0.0, 0.0))

    # --- 3. GAGANG PINTU TERPISAH (origin tepat di poros putar x = -0.35, z = 1.03) ---
    g_parts = [
        silinder("PorosGagang", 0.012, 0.11, (x_gagang, 0.0, 1.03), (math.radians(90), 0, 0), mat_kuningan),
    ]
    for arah_y in (-0.055, 0.055):
        g_parts.append(balok("TuasGagang", (0.11, 0.018, 0.020), (x_gagang + 0.045, arah_y, 1.03), mat_kuningan))

    gagang = gabung_objek(g_parts, "GagangPintu", (x_gagang, 0.0, 1.03))

    # Ekspor ketiga .glb
    ekspor_pada_origin(kusen, "kusen_pintu.glb")
    ekspor_pada_origin(daun, "daun_pintu.glb")
    ekspor_pada_origin(gagang, "gagang_pintu.glb")
    print("Berhasil ekspor kusen_pintu.glb, daun_pintu.glb, dan gagang_pintu.glb!")

buat_pintu_arsip()