import bpy
import os
import math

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

def buat_senter():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_bodi = buat_material("BodiSenterHitam", (0.10, 0.11, 0.12, 1.0), metallic=0.75, roughness=0.38)
    mat_karet = buat_material("PeganganKaret", (0.05, 0.05, 0.06, 1.0), metallic=0.05, roughness=0.85)
    mat_krom = buat_material("CincinLogamSenter", (0.68, 0.70, 0.72, 1.0), metallic=0.92, roughness=0.22)
    mat_tombol = buat_material("TombolSenter", (0.55, 0.14, 0.12, 1.0), metallic=0.10, roughness=0.50)
    mat_lensa = buat_material(
        "LensaKacaSenter", (0.95, 0.94, 0.85, 1.0),
        metallic=0.10, roughness=0.10,
        emission_rgba=(1.0, 0.94, 0.78, 1.0), emission_strength=1.2
    )

    bagian = []
    rot_y = (math.radians(-90), 0.0, 0.0)  # Mengarahkan silinder ke sumbu +Y (depan = -Z di Godot)

    # 1. Tutup belakang (Tail cap) di y = -0.105
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.019, depth=0.022, location=(0, -0.105, 0), rotation=rot_y)
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_krom); bagian.append(o)

    # 2. Gagang silinder utama (y = -0.095 s.d. +0.055)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0175, depth=0.150, location=(0, -0.020, 0), rotation=rot_y)
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_bodi); bagian.append(o)

    # Cincin grip karet pada gagang
    for yg in (-0.075, -0.055, -0.035, -0.015, 0.005):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0178, minor_radius=0.0022, major_segments=24, minor_segments=8, location=(0, yg, 0), rotation=(math.radians(90), 0, 0))
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_karet); bagian.append(o)

    # 3. Tombol power kecil di sisi atas (+Z) dekat leher
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.035, 0.019))
    o = bpy.context.active_object; o.scale = (0.010, 0.018, 0.007); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_tombol); bagian.append(o)

    # 4. Leher kerucut melebar menuju kepala reflektor (y = +0.055 s.d. +0.090)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.018, radius2=0.029, depth=0.036, location=(0, 0.073, 0), rotation=rot_y)
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_bodi); bagian.append(o)

    # 5. Kepala reflektor + cincin bezel logam depan (y = +0.090 s.d. +0.130)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.029, depth=0.036, location=(0, 0.109, 0), rotation=rot_y)
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_bodi); bagian.append(o)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.0285, minor_radius=0.0032, major_segments=28, minor_segments=10, location=(0, 0.128, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_krom); bagian.append(o)

    # 6. Lensa kaca menyala di ujung depan (+Y = +0.125)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0255, depth=0.004, location=(0, 0.125, 0), rotation=rot_y)
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_lensa); bagian.append(o)

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "SenterArsip"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "senter.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_senter()