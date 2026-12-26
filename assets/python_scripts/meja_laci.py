import bpy
import os

EXPORT_DIR = r"C:\Users\Aisy\OneDrive\Documents\.kuliah aisy\Semester 3\Komputer Grafik\Between the Folders\Between-the-Folders\assets\models"
os.makedirs(EXPORT_DIR, exist_ok=True)

if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

# Hapus KabinetLaci lama saja jika skrip ini dijalankan ulang (MejaResepsi & LaciArsip aman)
lama = bpy.data.objects.get("KabinetLaci")
if lama:
    bpy.data.objects.remove(lama, do_unlink=True)

# Pakai material KayuMejaTua yang sudah ada di scene
mat_meja = bpy.data.materials.get("KayuMejaTua")
if not mat_meja:
    mat_meja = bpy.data.materials.new(name="KayuMejaTua")
    mat_meja.use_nodes = True

def balok(nama, ukuran, lokasi, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = ukuran
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj

# Bangun Kabinet 3 Slot Laci berpusat di (0, 0, 0) dengan ukuran lubang persis sama (lebar dalam 0.52 m)
k_parts = [
    balok("AtapKabinet", (0.64, 0.75, 0.04), (0.0, 0.0, 0.76), mat_meja),
    balok("SisiKiriKabinet", (0.04, 0.70, 0.74), (-0.28, 0.0, 0.37), mat_meja),
    balok("SisiKananKabinet", (0.04, 0.70, 0.74), (0.28, 0.0, 0.37), mat_meja),
    balok("BelakangKabinet", (0.56, 0.03, 0.68), (0.0, 0.335, 0.40), mat_meja),
]
for z_sekat in (0.14, 0.34, 0.54):
    k_parts.append(balok("SekatKabinet", (0.52, 0.66, 0.02), (0.0, 0.01, z_sekat), mat_meja))

bpy.ops.object.select_all(action='DESELECT')
for p in k_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = k_parts[0]
bpy.ops.object.join()
kabinet = bpy.context.active_object
kabinet.name = "KabinetLaci"
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

# Fungsi bantu ekspor per objek dengan pivot bersih di (0, 0, 0)
def ekspor_objek(nama_obj, nama_file):
    obj = bpy.data.objects.get(nama_obj)
    if not obj:
        return
    pos_awal = obj.location.copy()
    obj.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(EXPORT_DIR, nama_file),
        export_format='GLB',
        use_selection=True
    )
    obj.location = pos_awal

ekspor_objek("MejaResepsi", "meja_resepsi.glb")
ekspor_objek("KabinetLaci", "kabinet_laci.glb")
ekspor_objek("LaciArsip", "laci.glb")

# Geser KabinetLaci ke samping di viewport Blender supaya tidak menumpuk dengan MejaResepsi
kabinet.location = (-1.3, 0.0, 0.0)
print("Selesai ekspor meja_resepsi.glb, kabinet_laci.glb, dan laci.glb!")