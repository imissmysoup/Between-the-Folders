import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material_kuningan():
    mat = bpy.data.materials.new(name="KuninganTua")
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.76, 0.57, 0.20, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.88
        bsdf.inputs["Roughness"].default_value = 0.30
    return mat

def buat_kunci():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)
    mat = buat_material_kuningan()
    bagian = []
    z_dasar = 0.008  # Agar kunci terbaring tepat di atas permukaan lantai/laci

    # 1. Cincin kepala kunci (Torus)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.032, minor_radius=0.007,
        major_segments=28, minor_segments=12,
        location=(0.0, 0.055, z_dasar)
    )
    cincin = bpy.context.active_object
    cincin.data.materials.append(mat)
    bagian.append(cincin)

    # 2. Ornamen palang di dalam cincin
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.055, z_dasar))
    palang = bpy.context.active_object
    palang.scale = (0.048, 0.007, 0.007)
    bpy.ops.object.transform_apply(scale=True)
    palang.data.materials.append(mat)
    bagian.append(palang)

    # 3. Kerah leher kunci (Collar)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.012, location=(0.0, 0.020, z_dasar), rotation=(math.radians(90), 0, 0))
    kerah = bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    kerah.data.materials.append(mat)
    bagian.append(kerah)

    # 4. Batang utama kunci (Shaft)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.115, location=(0.0, -0.040, z_dasar), rotation=(math.radians(90), 0, 0))
    batang = bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    batang.data.materials.append(mat)
    bagian.append(batang)

    # 5. Dua gigi kunci di ujung
    for gy, lebar_gigi in [(-0.075, 0.024), (-0.090, 0.018)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lebar_gigi / 2 + 0.003, gy, z_dasar))
        gigi = bpy.context.active_object
        gigi.scale = (lebar_gigi, 0.008, 0.006)
        bpy.ops.object.transform_apply(scale=True)
        gigi.data.materials.append(mat)
        bagian.append(gigi)

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    kunci = bpy.context.active_object
    kunci.name = "KunciArsip"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "kunci.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_kunci()