import bpy
import bmesh
import os
import math

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"

def bersihkan_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

def buat_material(nama, rgba, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name=nama)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def buat_desk_nameplate():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kayu = buat_material("KayuNameplateGelap", (0.11, 0.06, 0.035, 1.0), roughness=0.45)
    mat_kuningan = buat_material("KuninganNameplate", (0.84, 0.66, 0.28, 1.0), metallic=0.88, roughness=0.26)

    w = 0.260          # Lebar total 26 cm
    d = 0.064          # Kedalaman alas 6.4 cm
    h = 0.060          # Tinggi puncak 6.0 cm
    sudut_deg = 22.0   # Kemiringan muka depan 22 derajat
    rad = math.radians(sudut_deg)

    y_depan = -d / 2.0
    y_belakang = d / 2.0
    y_puncak = y_depan + h * math.tan(rad)  # ~ -0.00776 m

    # --- 1. PRISMA SEGITIGA KAYU GELAP (bmesh presisi) ---
    mesh_kayu = bpy.data.meshes.new("PrismaKayu")
    obj_kayu = bpy.data.objects.new("PrismaKayu", mesh_kayu)
    bpy.context.collection.objects.link(obj_kayu)

    bm = bmesh.new()
    v_fl = bm.verts.new((-w / 2, y_depan, 0.0))
    v_fr = bm.verts.new(( w / 2, y_depan, 0.0))
    v_bl = bm.verts.new((-w / 2, y_belakang, 0.0))
    v_br = bm.verts.new(( w / 2, y_belakang, 0.0))
    v_tl = bm.verts.new((-w / 2, y_puncak, h))
    v_tr = bm.verts.new(( w / 2, y_puncak, h))

    bm.faces.new((v_fl, v_bl, v_br, v_fr))  # Alas bawah
    bm.faces.new((v_fl, v_fr, v_tr, v_tl))  # Bidang miring depan
    bm.faces.new((v_br, v_bl, v_tl, v_tr))  # Bidang miring belakang
    bm.faces.new((v_bl, v_fl, v_tl))        # Segitiga sisi kiri
    bm.faces.new((v_fr, v_br, v_tr))        # Segitiga sisi kanan
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh_kayu)
    bm.free()
    obj_kayu.data.materials.append(mat_kayu)

    # --- 2. PLAT KUNINGAN MIRING 22 DERAJAT DI MUKA DEPAN ---
    y_mid = (y_depan + y_puncak) / 2.0
    z_mid = h / 2.0
    nx, ny, nz = 0.0, -math.cos(rad), math.sin(rad)  # Normal arah luar muka depan
    tebal_plat = 0.003

    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.0, y_mid + ny * (tebal_plat / 2.0), z_mid + nz * (tebal_plat / 2.0))
    )
    obj_plat = bpy.context.active_object
    obj_plat.name = "PlatKuningan"
    obj_plat.scale = (w - 0.014, tebal_plat, (h / math.cos(rad)) - 0.012)
    obj_plat.rotation_euler = (math.radians(-sudut_deg), 0.0, 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj_plat.data.materials.append(mat_kuningan)

    # Gabungkan dengan origin di tengah alas bawah (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    obj_kayu.select_set(True)
    obj_plat.select_set(True)
    bpy.context.view_layer.objects.active = obj_kayu
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "DeskNameplate"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "desk_nameplate.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)

buat_desk_nameplate()