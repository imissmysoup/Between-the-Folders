import bpy
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def balok(nama, ukuran, lokasi, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj

def gabung_dan_ekspor(daftar, nama_obj, nama_file, pos_preview):
    bpy.ops.object.select_all(action='DESELECT')
    for o in daftar:
        o.select_set(True)
    bpy.context.view_layer.objects.active = daftar[0]
    bpy.ops.object.join()
    hasil = bpy.context.active_object
    hasil.name = nama_obj
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.export_scene.gltf(filepath=os.path.join(EXPORT_DIR, nama_file), export_format='GLB', use_selection=True)
    hasil.location = pos_preview
    print("Berhasil ekspor:", nama_file)

def buat_semua_detail():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_besi = buat_material("BesiSampahHitam", (0.09, 0.09, 0.10, 1.0), metallic=0.82, roughness=0.42)
    mat_keramik = buat_material("KeramikMugKrem", (0.82, 0.79, 0.72, 1.0), roughness=0.22)
    mat_kopi = buat_material("KopiGelap", (0.05, 0.025, 0.012, 1.0), roughness=0.12)
    mat_kayu = buat_material("KayuDetailTua", (0.16, 0.09, 0.05, 1.0), roughness=0.55)
    mat_kuningan = buat_material("KuninganJam", (0.76, 0.57, 0.20, 1.0), metallic=0.90, roughness=0.28)
    mat_pensil_k = buat_material("PensilKuning", (0.78, 0.58, 0.10, 1.0), roughness=0.50)
    mat_pensil_m = buat_material("PensilMarun", (0.45, 0.09, 0.09, 1.0), roughness=0.50)
    mat_muka_jam = buat_material("MukaJamKrem", (0.88, 0.84, 0.74, 1.0), roughness=0.75)
    mat_jarum = buat_material("JarumHitam", (0.04, 0.04, 0.05, 1.0), roughness=0.40)

    # --- 1. TEMPAT SAMPAH KISI BESI (tinggi 0.30 m) ---
    ts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.095, depth=0.012, location=(0, 0, 0.006))
    o = bpy.context.active_object; o.data.materials.append(mat_besi); ts.append(o)
    for zc, rc in [(0.012, 0.095), (0.15, 0.110), (0.295, 0.125)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=rc, minor_radius=0.005, major_segments=24, minor_segments=8, location=(0, 0, zc))
        o = bpy.context.active_object; o.data.materials.append(mat_besi); ts.append(o)
    for i in range(16):
        ang = (2 * math.pi / 16) * i
        ca, sa = math.cos(ang), math.sin(ang)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=6, radius=0.0035, depth=0.29,
            location=(0.110 * ca, 0.110 * sa, 0.152),
            rotation=(-math.radians(6) * sa, math.radians(6) * ca, 0)
        )
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_besi); ts.append(o)
    gabung_dan_ekspor(ts, "TempatSampah", "tempat_sampah.glb", pos_preview=(-0.45, 0, 0))

    # --- 2. MUG KOPI KERAMIK (tinggi 0.095 m) ---
    mg = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.040, depth=0.095, location=(0, 0, 0.0475))
    o = bpy.context.active_object; o.data.materials.append(mat_keramik); mg.append(o)
    # Permukaan kopi di bagian atas mug
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.035, depth=0.004, location=(0, 0, 0.094))
    o = bpy.context.active_object; o.data.materials.append(mat_kopi); mg.append(o)
    # Gagang C di samping kanan
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.006, major_segments=20, minor_segments=8, location=(0.038, 0, 0.048), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_keramik); mg.append(o)
    gabung_dan_ekspor(mg, "MugKopi", "mug_kopi.glb", pos_preview=(-0.10, 0, 0))

    # --- 3. TEMPAT PENSIL + 4 PENSIL (tinggi 0.16 m) ---
    tp = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.042, depth=0.105, location=(0, 0, 0.0525))
    o = bpy.context.active_object; o.data.materials.append(mat_kayu); tp.append(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.042, minor_radius=0.004, major_segments=20, minor_segments=8, location=(0, 0, 0.103))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); tp.append(o)
    for px, py, rx, ry, m_p in [
        (-0.015, 0.008, 10, -8, mat_pensil_k),
        (0.014, -0.006, -8, 12, mat_pensil_m),
        (0.005, 0.015, -11, -5, mat_pensil_k),
        (-0.008, -0.014, 9, 10, mat_pensil_m),
    ]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0042, depth=0.16, location=(px, py, 0.095), rotation=(math.radians(rx), math.radians(ry), 0))
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(m_p); tp.append(o)
    gabung_dan_ekspor(tp, "TempatPensil", "tempat_pensil.glb", pos_preview=(0.15, 0, 0))

    # --- 4. JAM DINDING KLASIK (diameter 0.42 m, origin di belakang y = 0, menghadap -Y = +Z Godot) ---
    jd = []
    # Bingkai kayu bulat + lis kuningan + muka jam krem
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.21, depth=0.05, location=(0, -0.025, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_kayu); jd.append(o)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.012, major_segments=36, minor_segments=10, location=(0, -0.050, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_kuningan); jd.append(o)

    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.18, depth=0.008, location=(0, -0.048, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_muka_jam); jd.append(o)

    # 12 penanda jam mengelilingi tepi muka jam
    for i in range(12):
        ang = math.radians(i * 30)
        p_tanda = 0.024 if i % 3 == 0 else 0.014
        w_tanda = 0.009 if i % 3 == 0 else 0.005
        jd.append(balok("PenandaJam", (w_tanda, 0.004, p_tanda), (0.148 * math.sin(ang), -0.054, 0.148 * math.cos(ang)), mat_jarum, rot=(0, -ang, 0)))

    # Jarum jam (menunjuk ke ~11:45 malam) & poros kuningan tengah
    jd.append(balok("JarumJam", (0.010, 0.004, 0.095), (-0.015, -0.056, 0.036), mat_jarum, rot=(0, math.radians(-22), 0)))
    jd.append(balok("JarumMenit", (0.007, 0.004, 0.135), (-0.058, -0.058, 0.000), mat_jarum, rot=(0, math.radians(-90), 0)))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.010, location=(0, -0.059, 0))
    o = bpy.context.active_object; o.data.materials.append(mat_kuningan); jd.append(o)

    gabung_dan_ekspor(jd, "JamDinding", "jam_dinding.glb", pos_preview=(0.55, 0, 0.25))

buat_semua_detail()