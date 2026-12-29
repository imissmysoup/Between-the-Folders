import bpy
import math
import os

# ==========================================
# KONFIGURASI EXPORT
# ==========================================
EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"
os.makedirs(EXPORT_DIR, exist_ok=True)


# ==========================================
# UTILITAS SCENE & MATERIAL (BLENDER 4.3)
# ==========================================
def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)


def create_material(name, color, roughness=0.6, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_box(name, size, location, mat, rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj


def add_cylinder(name, radius, depth, location, mat, vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=location
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def join_parts(parts, final_name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = final_name

    # Set origin tepat di (0, 0, 0) = permukaan bawah plafon
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')
    return obj


def export_glb(obj, filename):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    filepath = os.path.join(EXPORT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        use_selection=True,
    )
    print(f"Exported: {filepath}")


# ==========================================
# 1. BINGKAI & CEROBONG VENTILASI (PLAFON)
# ==========================================
def build_vent_frame(mat_metal, mat_dark):
    parts = []

    outer_w, outer_d = 0.60, 0.34   # Ukuran flange luar
    inner_w, inner_d = 0.52, 0.26   # Ukuran lubang cerobong
    flange_t = 0.008                # Ketebalan flange di bawah plafon (z = -0.008..0)
    duct_h = 0.18                   # Kedalaman cerobong masuk ke plafon (z = 0..+0.18)
    wall_t = 0.008

    border_x = (outer_w - inner_w) / 2.0
    border_y = (outer_d - inner_d) / 2.0

    # 4 sisi flange luar (menempel di bawah plafon, bagian tengah bolong)
    parts.append(add_box(
        "Flange_Top",
        (outer_w, border_y, flange_t),
        (0.0, inner_d / 2.0 + border_y / 2.0, -flange_t / 2.0),
        mat_metal,
    ))
    parts.append(add_box(
        "Flange_Bottom",
        (outer_w, border_y, flange_t),
        (0.0, -(inner_d / 2.0 + border_y / 2.0), -flange_t / 2.0),
        mat_metal,
    ))
    parts.append(add_box(
        "Flange_Left",
        (border_x, inner_d, flange_t),
        (-(inner_w / 2.0 + border_x / 2.0), 0.0, -flange_t / 2.0),
        mat_metal,
    ))
    parts.append(add_box(
        "Flange_Right",
        (border_x, inner_d, flange_t),
        (inner_w / 2.0 + border_x / 2.0, 0.0, -flange_t / 2.0),
        mat_metal,
    ))

    # 4 dinding cerobong menjorok ke atas masuk plafon
    total_h = duct_h + flange_t
    z_mid = (duct_h - flange_t) / 2.0

    parts.append(add_box(
        "Duct_Front",
        (inner_w + wall_t * 2.0, wall_t, total_h),
        (0.0, inner_d / 2.0 + wall_t / 2.0, z_mid),
        mat_metal,
    ))
    parts.append(add_box(
        "Duct_Back",
        (inner_w + wall_t * 2.0, wall_t, total_h),
        (0.0, -(inner_d / 2.0 + wall_t / 2.0), z_mid),
        mat_metal,
    ))
    parts.append(add_box(
        "Duct_Left",
        (wall_t, inner_d, total_h),
        (-(inner_w / 2.0 + wall_t / 2.0), 0.0, z_mid),
        mat_metal,
    ))
    parts.append(add_box(
        "Duct_Right",
        (wall_t, inner_d, total_h),
        (inner_w / 2.0 + wall_t / 2.0, 0.0, z_mid),
        mat_metal,
    ))

    # Tutup atas gelap pekat di dalam cerobong (efek lorong udara dalam)
    parts.append(add_box(
        "Duct_DarkCap",
        (inner_w + wall_t * 2.0, inner_d + wall_t * 2.0, 0.010),
        (0.0, 0.0, duct_h - 0.005),
        mat_dark,
    ))

    # 4 baut sudut kecil di flange
    screw_x = inner_w / 2.0 + border_x * 0.55
    screw_y = inner_d / 2.0 + border_y * 0.55
    for sx in (-screw_x, screw_x):
        for sy in (-screw_y, screw_y):
            parts.append(add_cylinder(
                "Flange_Screw",
                radius=0.004,
                depth=0.004,
                location=(sx, sy, -flange_t - 0.001),
                mat=mat_dark,
            ))

    return join_parts(parts, "Ventilasi_Bingkai")


# ==========================================
# 2. PENUTUP KISI VENTILASI (REMOVABLE GRILLE)
# ==========================================
def build_vent_grille(mat_grille):
    parts = []

    grille_w, grille_d = 0.56, 0.30  # Sedikit lebih kecil dari flange luar, menutup lubang penuh
    grille_t = 0.014                 # Ketebalan kisi (z = -0.014..0)
    border = 0.032                   # Lebar bingkai pinggir kisi
    divider_w = 0.020                # Lebar palang pemisah tengah

    inner_w = grille_w - border * 2.0
    inner_d = grille_d - border * 2.0
    z_mid = -grille_t / 2.0

    # 4 sisi bingkai luar kisi
    parts.append(add_box(
        "Grille_Top",
        (grille_w, border, grille_t),
        (0.0, inner_d / 2.0 + border / 2.0, z_mid),
        mat_grille,
    ))
    parts.append(add_box(
        "Grille_Bottom",
        (grille_w, border, grille_t),
        (0.0, -(inner_d / 2.0 + border / 2.0), z_mid),
        mat_grille,
    ))
    parts.append(add_box(
        "Grille_Left",
        (border, inner_d, grille_t),
        (-(inner_w / 2.0 + border / 2.0), 0.0, z_mid),
        mat_grille,
    ))
    parts.append(add_box(
        "Grille_Right",
        (border, inner_d, grille_t),
        (inner_w / 2.0 + border / 2.0, 0.0, z_mid),
        mat_grille,
    ))

    # Palang vertikal pemisah tengah (2 kolom)
    parts.append(add_box(
        "Grille_Divider",
        (divider_w, inner_d + 0.004, grille_t),
        (0.0, 0.0, z_mid),
        mat_grille,
    ))

    # 10 bilah horizontal (louver slats) per kolom
    num_slats = 10
    col_w = (inner_w - divider_w) / 2.0
    col_centers_x = [-(divider_w / 2.0 + col_w / 2.0), (divider_w / 2.0 + col_w / 2.0)]
    step_y = inner_d / (num_slats + 1)

    slat_w = col_w + 0.006   # Sedikit overlap ke bingkai & divider agar solid
    slat_d = 0.013
    slat_t = 0.0035
    slat_tilt = math.radians(22.0)

    for col_idx, cx in enumerate(col_centers_x):
        for i in range(1, num_slats + 1):
            y_pos = -inner_d / 2.0 + i * step_y
            parts.append(add_box(
                f"Slat_C{col_idx}_{i}",
                (slat_w, slat_d, slat_t),
                (cx, y_pos, z_mid),
                mat_grille,
                rotation=(slat_tilt, 0.0, 0.0),
            ))

    return join_parts(parts, "Ventilasi_Kisi")


# ==========================================
# MAIN
# ==========================================
clear_scene()

# Material: logam galvanis kusam, cerobong hitam pekat, dan kisi putih tua (cocok suasana arsip)
mat_frame_metal = create_material("Vent_GalvanizedMetal", (0.28, 0.29, 0.30, 1.0), roughness=0.55, metallic=0.65)
mat_duct_dark   = create_material("Vent_DarkInterior",    (0.015, 0.015, 0.018, 1.0), roughness=0.98, metallic=0.0)
mat_grille      = create_material("Vent_OffWhitePaint",   (0.82, 0.81, 0.78, 1.0), roughness=0.62, metallic=0.05)

vent_frame  = build_vent_frame(mat_frame_metal, mat_duct_dark)
vent_grille = build_vent_grille(mat_grille)

# Export saat keduanya masih di origin (0, 0, 0)
export_glb(vent_frame,  "ventilasi_bingkai.glb")
export_glb(vent_grille, "ventilasi_kisi.glb")

# Geser kisi sedikit ke bawah khusus untuk preview di viewport Blender
vent_grille.location = (0.0, 0.0, -0.16)
vent_grille.rotation_euler = (math.radians(10.0), 0.0, 0.0)

print("Selesai! 2 file ventilasi berhasil di-export.")