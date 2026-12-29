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


def balok(nama, ukuran, lokasi, mat, rot=(0, 0, 0), smooth=False):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    if smooth:
        bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def balok_empuk(nama, ukuran, lokasi, mat, rot=(0, 0, 0), bevel_w=0.036, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    mod.width = bevel_w
    mod.segments = seg
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.rotation_euler = rot
    obj.location = lokasi
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def silinder(nama, radius, depth, lokasi, mat, rot=(0, 0, 0), verts=20, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    bpy.ops.object.transform_apply(rotation=True)
    if smooth:
        bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def bola(nama, skala, lokasi, mat, rot=(0, 0, 0), seg=18, ring=12, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1.0, location=lokasi, rotation=rot)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = skala
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    if smooth:
        bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def batang_antar(nama, p1, p2, tebal_x, tebal_y, mat, smooth=False):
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
    if smooth:
        bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def buat_kursi_eksekutif():
    bersihkan_scene()
    os.makedirs(EXPORT_DIR, exist_ok=True)

    mat_kulit = buat_material("KulitChesterfield", (0.12, 0.048, 0.042, 1.0), roughness=0.40)
    mat_kayu = buat_material("KayuMahoniKursi", (0.20, 0.052, 0.032, 1.0), roughness=0.30)
    mat_kuningan = buat_material("KuninganPakuKursi", (0.70, 0.53, 0.22, 1.0), metallic=0.88, roughness=0.28)
    mat_besi = buat_material("BesiHitamKursi", (0.05, 0.05, 0.055, 1.0), metallic=0.55, roughness=0.42)

    bagian = []

    # ==========================================================
    # 1. DUDUKAN KULIT MULUS EMPUK (Surface 0 = KulitChesterfield)
    # ==========================================================
    bagian.append(balok("RokDudukan", (0.54, 0.52, 0.068), (0.0, -0.02, 0.420), mat_kulit))
    bagian.append(balok_empuk("BantalDudukan", (0.55, 0.54, 0.095), (0.0, -0.025, 0.478), mat_kulit, bevel_w=0.038, seg=5))

    # Deretan paku kuningan mengelilingi bagian bawah dudukan (depan & samping)
    for i in range(25):
        sx = -0.26 + i * (0.52 / 24.0)
        bagian.append(bola("PakuDudukanDepan", (0.0055, 0.0055, 0.0055), (sx, -0.283, 0.395), mat_kuningan, seg=8, ring=6))
    for sisi in (-1, 1):
        for i in range(22):
            sy = -0.27 + i * (0.50 / 21.0)
            bagian.append(bola("PakuDudukanSamping", (0.0055, 0.0055, 0.0055), (sisi * 0.273, sy, 0.395), mat_kuningan, seg=8, ring=6))

    # ==========================================================
    # 2. SANDARAN TINGGI KULIT MULUS (High-Back Miring 12 derajat)
    # ==========================================================
    tilt = math.radians(12.0)

    def pos_sandaran(x, h, offset_depan=0.0):
        y = 0.21 + h * math.sin(tilt) - offset_depan * math.cos(tilt)
        z = 0.49 + h * math.cos(tilt) + offset_depan * math.sin(tilt)
        return (x, y, z)

    # Badan sandaran empuk mulus tanpa tonjolan bulat
    bagian.append(balok_empuk("BadanSandaran", (0.55, 0.115, 0.65), pos_sandaran(0.0, 0.32, 0.008), mat_kulit, rot=(-tilt, 0, 0), bevel_w=0.036, seg=5))

    # Gulungan puncak sandaran (Rolled Crest Top)
    puncak = pos_sandaran(0.0, 0.655, 0.012)
    bagian.append(silinder("PuncakGulungan", 0.068, 0.58, puncak, mat_kulit, rot=(0, math.radians(90), 0), verts=22))
    for sisi in (-1, 1):
        bagian.append(bola("UjungPuncak", (0.045, 0.068, 0.068), (sisi * 0.29, puncak[1], puncak[2]), mat_kulit, seg=14, ring=10))
        bagian.append(silinder("ScrollAtasKayu", 0.056, 0.036, (sisi * 0.305, puncak[1] - 0.012, puncak[2] - 0.01), mat_kayu, rot=(0, math.radians(90), 0), verts=18))
        bagian.append(silinder("ScrollAtasInti", 0.028, 0.044, (sisi * 0.312, puncak[1] - 0.018, puncak[2] - 0.014), mat_kayu, rot=(0, math.radians(90), 0), verts=14))

    # Bingkai kayu mahoni samping sandaran + deretan paku kuningan
    for sisi in (-1, 1):
        p_bawah = pos_sandaran(sisi * 0.285, 0.04, 0.015)
        p_atas = pos_sandaran(sisi * 0.302, 0.62, 0.015)
        lis = batang_antar("LisKayuSandaran", p_bawah, p_atas, 0.038, 0.055, mat_kayu, smooth=True)
        if lis:
            bagian.append(lis)
        lis2 = batang_antar("AlurKayuSandaran", pos_sandaran(sisi * 0.296, 0.06, 0.042), pos_sandaran(sisi * 0.312, 0.61, 0.042), 0.014, 0.018, mat_kayu, smooth=True)
        if lis2:
            bagian.append(lis2)
        for i in range(20):
            hf = 0.06 + i * (0.56 / 19.0)
            bagian.append(bola("PakuSandaran", (0.0052, 0.0052, 0.0052), pos_sandaran(sisi * 0.268, hf, 0.048), mat_kuningan, seg=8, ring=6))

    # ==========================================================
    # 3. SANDARAN TANGAN GULUNG & UKIRAN KAYU (Rolled Scroll Arms)
    # ==========================================================
    for sisi in (-1, 1):
        bagian.append(balok("PanelSampingLengan", (0.055, 0.42, 0.22), (sisi * 0.275, 0.00, 0.54), mat_kulit))
        bagian.append(silinder("BantalLengan", 0.052, 0.44, (sisi * 0.295, -0.01, 0.655), mat_kulit, rot=(math.radians(90), 0, 0), verts=18))
        bagian.append(bola("BantalLenganDepan", (0.055, 0.045, 0.050), (sisi * 0.295, -0.225, 0.655), mat_kulit, seg=14, ring=10))

        pts_scroll = [
            (sisi * 0.275, -0.235, 0.435),
            (sisi * 0.292, -0.245, 0.505),
            (sisi * 0.305, -0.235, 0.585),
            (sisi * 0.312, -0.255, 0.642),
        ]
        for s in range(len(pts_scroll) - 1):
            seg_kayu = batang_antar("UkiranLenganKayu", pts_scroll[s], pts_scroll[s + 1], 0.048, 0.042, mat_kayu, smooth=True)
            if seg_kayu:
                bagian.append(seg_kayu)
        bagian.append(silinder("SpiralLenganLuar", 0.050, 0.048, (sisi * 0.315, -0.255, 0.645), mat_kayu, rot=(0, math.radians(90), 0), verts=18))
        bagian.append(silinder("SpiralLenganDalam", 0.026, 0.056, (sisi * 0.320, -0.262, 0.640), mat_kayu, rot=(0, math.radians(90), 0), verts=14))

        bagian.append(balok("LisKayuLengan", (0.022, 0.40, 0.022), (sisi * 0.305, -0.02, 0.618), mat_kayu))
        for i in range(16):
            ay = -0.21 + i * (0.39 / 15.0)
            bagian.append(bola("PakuLengan", (0.005, 0.005, 0.005), (sisi * 0.318, ay, 0.602), mat_kuningan, seg=8, ring=6))

    # ==========================================================
    # 4. HIDROLIK, MEKANISME BAWAH, KAKI KAYU BINTANG 5 + RODA
    # ==========================================================
    bagian.append(balok("KotakMekanisme", (0.17, 0.19, 0.058), (0.0, -0.01, 0.370), mat_besi))
    bagian.append(silinder("KenopPutar", 0.024, 0.055, (0.0, -0.105, 0.335), mat_besi, rot=(math.radians(22), 0, 0), verts=14))
    tuas = batang_antar("TuasTilt", (-0.07, -0.02, 0.365), (-0.21, -0.05, 0.330), 0.012, 0.012, mat_besi)
    if tuas:
        bagian.append(tuas)
    bagian.append(bola("GagangTuas", (0.024, 0.016, 0.014), (-0.22, -0.052, 0.326), mat_besi, seg=10, ring=8))

    bagian.append(silinder("TabungHidrolikLuar", 0.032, 0.19, (0.0, 0.0, 0.235), mat_besi, verts=20))
    bagian.append(silinder("TabungHidrolikDalam", 0.022, 0.12, (0.0, 0.0, 0.335), mat_besi, verts=18))

    bagian.append(silinder("HubKakiKayu", 0.052, 0.075, (0.0, 0.0, 0.130), mat_kayu, verts=20))
    for i in range(5):
        ang = math.radians(90 + i * 72)
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (0.035 * ca, 0.035 * sa, 0.142)
        p1 = (0.175 * ca, 0.175 * sa, 0.125)
        p2 = (0.310 * ca, 0.310 * sa, 0.082)
        k1 = batang_antar("KakiMahoniPangkal", p0, p1, 0.046, 0.042, mat_kayu, smooth=True)
        k2 = batang_antar("KakiMahoniUjung", p1, p2, 0.038, 0.036, mat_kayu, smooth=True)
        if k1:
            bagian.append(k1)
        if k2:
            bagian.append(k2)
        bagian.append(silinder("UjungKaki", 0.020, 0.036, (0.305 * ca, 0.305 * sa, 0.078), mat_kayu, verts=12))
        bagian.append(silinder("PorosRoda", 0.008, 0.030, (0.305 * ca, 0.305 * sa, 0.052), mat_kuningan, verts=10))
        bagian.append(bola("KapKuninganRoda", (0.025, 0.025, 0.018), (0.305 * ca, 0.305 * sa, 0.040), mat_kuningan, seg=12, ring=8))
        bagian.append(silinder("RodaKastor", 0.025, 0.038, (0.305 * ca, 0.305 * sa, 0.025), mat_besi, rot=(0, math.radians(90), ang), verts=16))

    bpy.ops.object.select_all(action='DESELECT')
    for b in bagian:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()

    hasil = bpy.context.active_object
    hasil.name = "KursiEksekutif"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    out_path = os.path.join(EXPORT_DIR, "kursi_eksekutif.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format='GLB', use_selection=True)
    print("Berhasil ekspor:", out_path)


buat_kursi_eksekutif()