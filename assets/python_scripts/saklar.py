import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.4):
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

def buat_saklar():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_plat = buat_material("PlastikSaklarPutih", (0.84, 0.83, 0.80, 1.0), roughness=0.35)
    mat_ceruk = buat_material("CerukSaklarGelap", (0.14, 0.14, 0.15, 1.0), roughness=0.70)
    mat_sekrup = buat_material("SekrupPutihMetal", (0.72, 0.72, 0.70, 1.0), metallic=0.35, roughness=0.40)

    # --- 1. PLAT DINDING STATIS (menghadap -Y di Blender = +Z di Godot) ---
    plat_parts = [
        balok("PlatDasar", (0.076, 0.004, 0.120), (0.0, -0.002, 0.0), mat_plat),
        balok("PlatMuka", (0.068, 0.004, 0.112), (0.0, -0.006, 0.0), mat_plat),
        balok("BingkaiLubang", (0.014, 0.003, 0.028), (0.0, -0.0082, 0.0), mat_ceruk),
    ]
    for zs in (0.036, -0.036):
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.0045, depth=0.002, location=(0.0, -0.0085, zs), rotation=(math.radians(90), 0, 0))
        sk = bpy.context.active_object
        bpy.ops.object.transform_apply(rotation=True)
        sk.data.materials.append(mat_sekrup)
        plat_parts.append(sk)
        plat_parts.append(balok("AlurSekrup", (0.0012, 0.001, 0.0075), (0.0, -0.0094, zs), mat_ceruk))

    bpy.ops.object.select_all(action='DESELECT')
    for p in plat_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = plat_parts[0]
    bpy.ops.object.join()
    plat = bpy.context.active_object
    plat.name = "SaklarPlat"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # --- 2. TUAS TOGGLE BERENGSEL (origin tepat di poros tengah y = -0.006) ---
    tuas = balok("SaklarTuas", (0.009, 0.020, 0.011), (0.0, -0.015, 0.0), mat_plat)
    titik_poros = (0.0, -0.006, 0.0)
    bpy.context.scene.cursor.location = titik_poros
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # Ekspor saklar_plat.glb
    bpy.ops.object.select_all(action='DESELECT')
    plat.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, "saklar_plat.glb"), export_format='GLB', use_selection=True)

    # Ekspor saklar_tuas.glb (geser sementara ke 0,0,0 agar origin lokal pas di poros)
    pos_asli = tuas.location.copy()
    tuas.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action='DESELECT')
    tuas.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, "saklar_tuas.glb"), export_format='GLB', use_selection=True)

    # Kembalikan posisi preview di Blender (miring sedikit)
    tuas.location = pos_asli
    tuas.rotation_euler[0] = math.radians(-22)
    print("Berhasil ekspor saklar_plat.glb dan saklar_tuas.glb!")

buat_saklar()