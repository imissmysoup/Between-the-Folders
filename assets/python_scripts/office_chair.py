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

def buat_material(nama, rgba, metallic=0.0, roughness=0.75):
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

def batang_antar(nama, p1, p2, tebal_x, tebal_y, mat):
    v1, v2 = Vector(p1), Vector(p2)
    arah = v2 - v1
    if arah.length < 1e-4:
        return None
    up = 'X' if abs(arah.normalized().dot(Vector((0, 1, 0)))) > 0.9 else 'Y'
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(v1 + v2) * 0.5)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = (tebal_x, tebal_y, arah.length)
    obj.rotation_euler = arah.to_track_quat('Z', up).to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(mat)
    return obj

def buat_office_chair():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    # Biru tua kusam agar cocok suasana malam (mudah diganti di Surface 0 jika mau warna lain)
    mat_kain = buat_material("KainKursiBiru", (0.14, 0.28, 0.56, 1.0), roughness=0.88)
    mat_plastik = buat_material("PlastikHitamKursi", (0.06, 0.06, 0.07, 1.0), roughness=0.45)
    mat_besi = buat_material("BesiHidrolik", (0.18, 0.19, 0.21, 1.0), metallic=0.82, roughness=0.35)
    bagian = []

    # 1. DUDUKAN & SANDARAN BUSA BIRU (diletakkan pertama agar jadi Surface 0)
    # Dudukan ergonomis (z = 0.45 m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1.0, location=(0.0, -0.01, 0.45))
    duduk = bpy.context.active_object
    duduk.scale = (0.24, 0.23, 0.048)
    bpy.ops.object.transform_apply(scale=True)
    duduk.data.materials.append(mat_kain)
    bagian.append(duduk)

    # Sandaran punggung oval miring sedikit ke belakang (+Y)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(0.0, 0.21, 0.74), rotation=(math.radians(-8), 0, 0))
    sandar = bpy.context.active_object
    sandar.scale = (0.21, 0.042, 0.24)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    sandar.data.materials.append(mat_kain)
    bagian.append(sandar)

    # Cangkang plastik hitam di bawah dudukan & belakang sandaran
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1.0, location=(0.0, -0.01, 0.422))
    o = bpy.context.active_object; o.scale = (0.22, 0.21, 0.025); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_plastik); bagian.append(o)

    # 2. KAKI BINTANG 5 JARI + 5 RODA KASTOR (menapak z = 0.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.042, depth=0.08, location=(0, 0, 0.11))
    o = bpy.context.active_object; o.data.materials.append(mat_plastik); bagian.append(o)

    for i in range(5):
        ang = math.radians(90 + i * 72)
        ca, sa = math.cos(ang), math.sin(ang)
        p_tengah = (0.03 * ca, 0.03 * sa, 0.115)
        p_ujung = (0.275 * ca, 0.275 * sa, 0.068)
        kaki = batang_antar("KakiKursi", p_tengah, p_ujung, 0.032, 0.028, mat_plastik)
        if kaki:
            bagian.append(kaki)
        # Poros & roda kastor
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.008, depth=0.03, location=(0.27 * ca, 0.27 * sa, 0.048))
        o = bpy.context.active_object; o.data.materials.append(mat_besi); bagian.append(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.024, depth=0.036, location=(0.27 * ca, 0.27 * sa, 0.024), rotation=(0, math.radians(90), ang))
        o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_plastik); bagian.append(o)

    # 3. TABUNG HIDROLIK, MEKANISME BAWAH, & TUAS PENGATUR
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.024, depth=0.25, location=(0, 0, 0.26))
    o = bpy.context.active_object; o.data.materials.append(mat_besi); bagian.append(o)
    bagian.append(balok("KotakMekanisme", (0.14, 0.16, 0.055), (0.0, 0.0, 0.40), mat_plastik))
    # Kenop putar depan & tuas samping kanan
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.020, depth=0.05, location=(0.0, -0.09, 0.365), rotation=(math.radians(25), 0, 0))
    o = bpy.context.active_object; bpy.ops.object.transform_apply(rotation=True); o.data.materials.append(mat_plastik); bagian.append(o)
    bagian.append(balok("TuasKursi", (0.12, 0.012, 0.012), (-0.11, -0.02, 0.39), mat_plastik))

    # Penyangga melengkung belakang menghubungkan dudukan ke sandaran
    pts_spine = [(0.0, 0.06, 0.40), (0.0, 0.22, 0.42), (0.0, 0.255, 0.56), (0.0, 0.23, 0.68)]
    for s in range(len(pts_spine) - 1):
        sp = batang_antar("PenyanggaSandaran", pts_spine[s], pts_spine[s + 1], 0.065, 0.024, mat_plastik)
        if sp:
            bagian.append(sp)

    # 4. SEPASANG SANDARAN TANGAN MELENGKUNG (Loop Armrests persis Gambar 2)
    for sisi in (-1, 1):
        xa = sisi * 0.245
        pts_arm = [
            (sisi * 0.19, 0.05, 0.42),
            (xa,          0.08, 0.48),
            (xa,          0.11, 0.60),
            (xa,         -0.02, 0.64),
            (xa,         -0.14, 0.62),
            (xa,         -0.16, 0.52),
            (sisi * 0.19, -0.08, 0.42),
        ]
        for s in range(len(pts_arm) - 1):
            seg = batang_antar("SandaranTangan", pts_arm[s], pts_arm[s + 1], 0.036, 0.026, mat_plastik)
            if seg:
                bagian.append(seg)

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "OfficeChair"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "office_chair.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_office_chair()