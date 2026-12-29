import bpy
import os
import math
from mathutils import Vector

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

def tabung_antar(p1, p2, radius, mat, segmen=14):
    v1, v2 = Vector(p1), Vector(p2)
    arah = v2 - v1
    if arah.length < 1e-4:
        return None
    up = 'X' if abs(arah.normalized().dot(Vector((0, 1, 0)))) > 0.9 else 'Y'
    bpy.ops.mesh.primitive_cylinder_add(vertices=segmen, radius=radius, depth=arah.length, location=(v1 + v2) * 0.5)
    obj = bpy.context.active_object
    obj.rotation_euler = arah.to_track_quat('Z', up).to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.data.materials.append(mat)
    return obj

def tambah_bagian_tiang(daftar, x_pos, mat_emas, mat_karet):
    # 1. Alas karet tipis + piringan pemberat kuningan berundak (diameter 0.32 m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.160, depth=0.008, location=(x_pos, 0, 0.004))
    o = bpy.context.active_object; o.data.materials.append(mat_karet); daftar.append(o)

    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.156, depth=0.024, location=(x_pos, 0, 0.020))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.156, radius2=0.048, depth=0.024, location=(x_pos, 0, 0.044))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

    # Cincin pangkal tiang
    bpy.ops.mesh.primitive_torus_add(major_radius=0.030, minor_radius=0.007, major_segments=24, minor_segments=8, location=(x_pos, 0, 0.058))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

    # 2. Batang tiang utama (tinggi sampai z = 0.84 m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.022, depth=0.79, location=(x_pos, 0, 0.45))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

    # 3. Cincin leher & 4 ring pengait tali (z = 0.815 m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.032, depth=0.014, location=(x_pos, 0, 0.815))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        rx = x_pos + 0.038 * math.cos(ang)
        ry = 0.038 * math.sin(ang)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.011, minor_radius=0.003,
            major_segments=14, minor_segments=6,
            location=(rx, ry, 0.815),
            rotation=(math.radians(90), 0, ang)
        )
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True)
        o.data.materials.append(mat_emas); daftar.append(o)

    # 4. Leher atas & bola kuningan puncak (persis gambar referensi, tinggi total ~0.935 m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.014, depth=0.045, location=(x_pos, 0, 0.848))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.038, location=(x_pos, 0, 0.896))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); daftar.append(o)

def tambah_bagian_tali(daftar, jarak, kedalaman_lengkung, mat_tali, mat_emas):
    # Titik kait di sisi dalam cincin kiri & kanan
    x_kiri = -jarak / 2.0 + 0.046
    x_kanan = jarak / 2.0 - 0.046
    z_kait = 0.800
    r_tali = 0.018
    segmen = 26

    # Kurva lengkung halus menyerupai berat tali beludru asli (catenary-like)
    titik = []
    for i in range(segmen + 1):
        u = i / segmen  # 0.0 s.d. 1.0
        x = x_kiri + (x_kanan - x_kiri) * u
        # Kombinasi parabola + kurva cosh-like agar melengkung anggun di ujung seperti referensi
        s = (2.0 * u - 1.0)  # -1.0 s.d. +1.0
        turun = kedalaman_lengkung * (1.0 - abs(s) ** 2.3)
        z = z_kait - turun
        titik.append(Vector((x, 0.0, z)))

    # Pengait snap-hook & selongsong kuningan di kedua ujung tali
    for idx_u, idx_next in [(0, 1), (segmen, segmen - 1)]:
        p0, p1 = titik[idx_u], titik[idx_next]
        # Ring pengait kecil
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.010, minor_radius=0.0028,
            major_segments=14, minor_segments=6,
            location=(p0.x, 0.0, z_kait + 0.008),
            rotation=(math.radians(90), 0, 0)
        )
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True)
        o.data.materials.append(mat_emas); daftar.append(o)

        # Selongsong kuningan penjepit ujung tali beludru
        p_selongsong = p0.lerp(p1, 0.95)
        sel = tabung_antar(p0, p_selongsong, r_tali + 0.003, mat_emas, segmen=14)
        if sel:
            daftar.append(sel)

    # Segmen tubuh tali beludru merah marun + bola sambungan agar 100% mulus
    for i in range(1, segmen - 1):
        seg = tabung_antar(titik[i], titik[i + 1], r_tali, mat_tali, segmen=14)
        if seg:
            daftar.append(seg)
        if i < segmen - 2:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r_tali * 0.99, location=titik[i + 1])
            o = bpy.context.active_object; o.data.materials.append(mat_tali); daftar.append(o)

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

def buat_semua_stanchion():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    # Emas kuningan elegan + merah beludru marun (matching BangkuGaleri & suasana arsip malam)
    mat_emas = buat_material("EmasStanchion", (0.82, 0.64, 0.24, 1.0), metallic=0.94, roughness=0.22)
    mat_tali = buat_material("BeludruMerahGaleri", (0.48, 0.05, 0.06, 1.0), metallic=0.0, roughness=0.88)
    mat_karet = buat_material("KaretAlasStanchion", (0.06, 0.06, 0.07, 1.0), roughness=0.85)

    # 1. Tiang tunggal
    p_tiang = []
    tambah_bagian_tiang(p_tiang, 0.0, mat_emas, mat_karet)
    gabung_dan_ekspor(p_tiang, "StanchionTiang", "stanchion_tiang.glb", (-1.8, 0.0, 0.0))

    # 2. Set Lengkap 1.50 m (pas untuk Mona Lisa & Pearl Earring)
    p_set15 = []
    tambah_bagian_tiang(p_set15, -0.75, mat_emas, mat_karet)
    tambah_bagian_tiang(p_set15,  0.75, mat_emas, mat_karet)
    tambah_bagian_tali(p_set15, 1.50, 0.36, mat_tali, mat_emas)
    gabung_dan_ekspor(p_set15, "StanchionSet15m", "stanchion_set_15m.glb", (0.0, 0.0, 0.0))

    # 3. Set Lengkap 2.20 m (pas untuk Wanderer, Starry Night, & The Scream)
    p_set22 = []
    tambah_bagian_tiang(p_set22, -1.10, mat_emas, mat_karet)
    tambah_bagian_tiang(p_set22,  1.10, mat_emas, mat_karet)
    tambah_bagian_tali(p_set22, 2.20, 0.42, mat_tali, mat_emas)
    gabung_dan_ekspor(p_set22, "StanchionSet22m", "stanchion_set_22m.glb", (0.0, -1.2, 0.0))

    # 4. Tali saja 1.50 m (untuk menyambung deretan tiang panjang)
    p_tali = []
    tambah_bagian_tali(p_tali, 1.50, 0.36, mat_tali, mat_emas)
    gabung_dan_ekspor(p_tali, "StanchionTali15m", "stanchion_tali_15m.glb", (2.0, 0.0, 0.0))

buat_semua_stanchion()