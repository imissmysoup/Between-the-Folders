import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.5, emission_rgba=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission_rgba and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_rgba
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def buat_bohlam():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_fitting = buat_material("FittingPlastikTua", (0.76, 0.75, 0.72, 1.0), roughness=0.45)
    mat_ulir = buat_material("LogamUlirE27", (0.72, 0.73, 0.75, 1.0), metallic=0.92, roughness=0.25)
    mat_leher = buat_material("LeherBohlamPutih", (0.88, 0.88, 0.87, 1.0), roughness=0.35)
    # Default mati (tidak berpendar). Ubah emission_strength jadi 2.5 jika ingin versi menyala.
    mat_kaca = buat_material("KacaBohlam", (0.90, 0.90, 0.88, 1.0), roughness=0.28)

    bagian = []

    # 1. Dudukan fitting menempel di plafon (z = 0 turun ke -Z)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.048, depth=0.022, location=(0, 0, -0.011))
    o = bpy.context.active_object; o.data.materials.append(mat_fitting); bagian.append(o)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.024, depth=0.038, location=(0, 0, -0.040))
    o = bpy.context.active_object; o.data.materials.append(mat_fitting); bagian.append(o)

    # 2. Ulir logam E27 (silinder inti + 4 cincin ulir)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.014, depth=0.028, location=(0, 0, -0.070))
    o = bpy.context.active_object; o.data.materials.append(mat_ulir); bagian.append(o)
    for zu in (-0.062, -0.068, -0.074, -0.080):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0145, minor_radius=0.0022, major_segments=20, minor_segments=8, location=(0, 0, zu))
        o = bpy.context.active_object; o.data.materials.append(mat_ulir); bagian.append(o)

    # 3. Badan kerucut putih bohlam LED (seperti Gambar 1)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.034, radius2=0.017, depth=0.052, location=(0, 0, -0.109))
    o = bpy.context.active_object; o.data.materials.append(mat_leher); bagian.append(o)

    # 4. Kubah bola kaca bohlam
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.035, location=(0, 0, -0.145))
    o = bpy.context.active_object; o.data.materials.append(mat_kaca); bagian.append(o)

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "LampuBohlam"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "bohlam.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_bohlam()