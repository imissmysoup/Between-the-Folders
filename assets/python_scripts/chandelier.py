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

def buat_material(nama, rgba, metallic=0.0, roughness=0.4, emission_rgba=None, emission_strength=0.0):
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

def tabung_antar(nama, p1, p2, radius, mat, segmen=8):
    v1, v2 = Vector(p1), Vector(p2)
    arah = v2 - v1
    if arah.length < 1e-4:
        return None
    up = 'X' if abs(arah.normalized().dot(Vector((0, 1, 0)))) > 0.9 else 'Y'
    bpy.ops.mesh.primitive_cylinder_add(vertices=segmen, radius=radius, depth=arah.length, location=(v1 + v2) * 0.5)
    obj = bpy.context.active_object
    obj.name = nama
    obj.rotation_euler = arah.to_track_quat('Z', up).to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.data.materials.append(mat)
    return obj

def buat_kristal_tetes(lokasi, skala, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.scale = (skala * 0.65, skala * 0.65, skala * 1.35)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj

def buat_chandelier():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_emas = buat_material("EmasChandelier", (0.76, 0.58, 0.24, 1.0), metallic=0.92, roughness=0.26)
    mat_kristal = buat_material(
        "KristalChandelier", (0.90, 0.93, 0.98, 1.0),
        metallic=0.15, roughness=0.08,
        emission_rgba=(1.0, 0.90, 0.72, 1.0), emission_strength=0.25
    )
    mat_lilin = buat_material(
        "BohlamLilinNyala", (1.0, 0.94, 0.80, 1.0),
        roughness=0.20,
        emission_rgba=(1.0, 0.84, 0.52, 1.0), emission_strength=4.0
    )

    bagian = []

    # 1. DUDUKAN PLAFON, RANTAI GANTUNG, & TIANG POROS TENGAH (z = 0 turun ke -2.20 m)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.12, radius2=0.04, depth=0.07, location=(0, 0, -0.035))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); bagian.append(o)

    # Batang & cincin rantai atas (z = -0.07 s.d. -0.68)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.62, location=(0, 0, -0.38))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); bagian.append(o)
    for zc in (-0.14, -0.24, -0.34, -0.44, -0.54, -0.64):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.005, major_segments=12, minor_segments=6, location=(0, 0, zc), rotation=(math.radians(90), 0, 0))
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_emas); bagian.append(o)

    # Tiang tengah utama & ornamen bola-bola kuningan berundak
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.024, depth=1.50, location=(0, 0, -1.42))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); bagian.append(o)
    for zb, rb in [(-0.74, 0.08), (-1.10, 0.065), (-1.42, 0.085), (-1.74, 0.10), (-2.08, 0.12)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=rb, location=(0, 0, zb))
        o = bpy.context.active_object; o.scale = (1.0, 1.0, 0.65); bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mat_emas); bagian.append(o)

    # 2. MAHKOTA ATAS (Crown di z = -0.72 s.d. -0.98 seperti bagian puncak Gambar 2)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.010, major_segments=24, minor_segments=8, location=(0, 0, -0.82))
    o = bpy.context.active_object; o.data.materials.append(mat_emas); bagian.append(o)
    for i in range(8):
        ang = (2 * math.pi / 8) * i
        p_bawah = (0.16 * math.cos(ang), 0.16 * math.sin(ang), -0.88)
        p_atas = (0.22 * math.cos(ang), 0.22 * math.sin(ang), -0.68)
        sp = tabung_antar("Mahkota", p_bawah, p_atas, 0.008, mat_emas, segmen=6)
        if sp:
            bagian.append(sp)
        bagian.append(buat_kristal_tetes((0.20 * math.cos(ang), 0.20 * math.sin(ang), -0.92), 0.022, mat_kristal))

    # 3. TIGA TINGKAT LENGAN LENGKUNG + CAWAN KRISTAL + BOHLAM LILIN MENYALA
    # Format tier: (jumlah_lengan, radius_ujung, z_pangkal, z_cawan, rotasi_offset)
    daftar_tier = [
        (6,  0.36, -1.16, -1.26, 0.0),
        (10, 0.58, -1.50, -1.60, math.pi / 10),
        (14, 0.80, -1.86, -1.94, 0.0),
    ]

    for jumlah, r_ujung, z_hub, z_cawan, offset_ang in daftar_tier:
        ujung_list = []

        # Cincin pengikat horizontal di tiap tingkat
        bpy.ops.mesh.primitive_torus_add(major_radius=r_ujung * 0.72, minor_radius=0.009, major_segments=28, minor_segments=8, location=(0, 0, z_cawan - 0.12))
        o = bpy.context.active_object; o.data.materials.append(mat_emas); bagian.append(o)

        for i in range(jumlah):
            ang = offset_ang + (2 * math.pi / jumlah) * i
            ca, sa = math.cos(ang), math.sin(ang)

            # Lengan lengkung S dari poros ke cawan lilin (4 segmen halus)
            titik_lengan = [
                (0.06 * ca,           0.06 * sa,           z_hub - 0.10),
                (r_ujung * 0.35 * ca, r_ujung * 0.35 * sa, z_cawan - 0.20),
                (r_ujung * 0.70 * ca, r_ujung * 0.70 * sa, z_cawan - 0.16),
                (r_ujung * 0.94 * ca, r_ujung * 0.94 * sa, z_cawan - 0.06),
                (r_ujung * ca,        r_ujung * sa,        z_cawan),
            ]
            for s in range(len(titik_lengan) - 1):
                seg = tabung_antar("Lengan", titik_lengan[s], titik_lengan[s + 1], 0.009, mat_emas, segmen=6)
                if seg:
                    bagian.append(seg)

            tx, ty = r_ujung * ca, r_ujung * sa
            ujung_list.append((tx, ty, z_cawan))

            # Cawan kristal (Bobeche)
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.025, radius2=0.062, depth=0.024, location=(tx, ty, z_cawan + 0.012))
            o = bpy.context.active_object; o.data.materials.append(mat_kristal); bagian.append(o)

            # Selongsong lilin emas
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.013, depth=0.065, location=(tx, ty, z_cawan + 0.055))
            o = bpy.context.active_object; o.data.materials.append(mat_emas); bagian.append(o)

            # Bohlam bentuk api lilin menyala hangat
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.016, location=(tx, ty, z_cawan + 0.105))
            o = bpy.context.active_object; o.scale = (0.85, 0.85, 1.85); bpy.ops.object.transform_apply(scale=True)
            o.data.materials.append(mat_lilin); bagian.append(o)

            # Tetes kristal menggantung di bawah tiap cawan
            bagian.append(buat_kristal_tetes((tx, ty, z_cawan - 0.045), 0.024, mat_kristal))

        # Untaian manik kristal melengkung (swag) di antara setiap 2 lengan bersebelahan
        for i in range(jumlah):
            pA = Vector(ujung_list[i])
            pB = Vector(ujung_list[(i + 1) % jumlah])
            for m in range(1, 5):
                t = m / 5.0
                pos = pA.lerp(pB, t)
                pos.z -= math.sin(t * math.pi) * 0.13 + 0.02
                bagian.append(buat_kristal_tetes(pos, 0.015, mat_kristal))

    # 4. RANGKAIAN KRISTAL PENUTUP DI BAGIAN PALING BAWAH (z = -2.14 s.d. -2.35 m)
    for i in range(10):
        ang = (2 * math.pi / 10) * i
        bagian.append(buat_kristal_tetes((0.18 * math.cos(ang), 0.18 * math.sin(ang), -2.18), 0.028, mat_kristal))
    bagian.append(buat_kristal_tetes((0.0, 0.0, -2.28), 0.050, mat_kristal))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "ChandelierMainHall"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "chandelier.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_chandelier()