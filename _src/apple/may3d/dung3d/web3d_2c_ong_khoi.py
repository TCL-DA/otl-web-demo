# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 2c: tach ONG THOAT KHOI (ong hut khi tu trong sang cyclone) thanh chi tiet son rieng.

07/12/2026 Thanh: "doan ong khoi airflow ko co chon mau dc a" -> ong nam chung cum C02 (khung tren + trong) nen
truoc day an theo mau than may. Tach bang ten doi tuong trong C02 (do tu file .blend, z 1,88..2,15 m):
  CT32-2-1 (3 doan U) + CT33-2-1 (4 doan U) = than ong; CT18-3-9 (4 mat bich). Gioang amiang + oc giu vat lieu rieng.
Gia do ong ben duoi (CT3-1-1, CT4-1-1, CT25/26/27) van theo than may.

Dung 2 cach:
  - exec / import tu web3d_2 (truoc khi xuat GLB) va web3d_6 (truoc khi tach vung): goi tach_ong()
  - doc lap, xuat rieng cum 02 cho web:
      blender -b <blend> -P web3d_2c_ong_khoi.py -- <ra.glb>
Vat lieu moi ten "OTL_SonVo_Ong" (web: /^OTL_SonVo/ van la son; ten rieng -> chi tiet 12).
"""
import bpy
import sys

TEN_VL = "OTL_SonVo_Ong"
TIEN_TO = ("CT32-2-1", "CT33-2-1", "CT18-3-9")


def la_ong(o):
    return o.type == "MESH" and o.name.startswith(TIEN_TO)


def tach_ong():
    """Gan ban sao OTL_SonVo ten OTL_SonVo_Ong cho cac doi tuong ong trong C02. Tra ve so doi tuong."""
    col = next((c for c in bpy.data.collections if c.name.startswith("C02")), None)
    if col is None or "OTL_SonVo" not in bpy.data.materials:
        return 0
    vl = bpy.data.materials.get(TEN_VL) or bpy.data.materials["OTL_SonVo"].copy()
    vl.name = TEN_VL
    # gltf-transform dedup gop vat lieu giong het (bo qua ten) -> lech do nham 0,001 de giu rieng;
    # web (xem3d.js) va render (dat_son) deu tu dat lai do nham nen khong doi hinh
    p = next((nd for nd in vl.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None) if vl.use_nodes else None
    if p is not None:
        p.inputs["Roughness"].default_value = min(1.0, p.inputs["Roughness"].default_value + 0.001)
    n = 0
    for o in col.all_objects:
        if not la_ong(o):
            continue
        for sl in o.material_slots:
            if sl.material and sl.material.name == "OTL_SonVo":
                sl.link = "OBJECT"            # mesh co the dung chung -> gan theo doi tuong
                sl.material = vl
                n += 1
    return n


if __name__ == "__main__" and "--" in sys.argv:
    ra = sys.argv[sys.argv.index("--") + 1]
    n = tach_ong()
    print("tach ong:", n, "o vat lieu", flush=True)
    assert n >= 11, n
    col = next(c for c in bpy.data.collections if c.name.startswith("C02"))
    bpy.ops.object.select_all(action="DESELECT")
    for o in col.all_objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ra, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_cameras=False, export_lights=False,
                              export_extras=False, export_animations=False)
    print("xuat", ra, flush=True)
