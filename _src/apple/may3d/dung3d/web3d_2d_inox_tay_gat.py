# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 2d: co cau tay gat o mat gang la INOX (khong son).

07/12/2026 Thanh khoanh anh mat truoc: tay cam doc + thanh ngang + num dau thanh ben trai, dau truc canh banh xe
ben phai -> "cai nay la inox a". STEP R00 gan nham OTL_SonVo. Doi sang OTL_Inox (xi theo mau xi khach chon,
nhu banh xe CT1-3 ben canh).

  blender -b <blend> -P web3d_2d_inox_tay_gat.py -- luu      # sua va LUU file .blend (Blender giu ban cu .blend1)
  exec/runpy tu web3d_2 truoc khi luu .blend: goi sua_tay_gat()
"""
import bpy
import sys

TEN = ("CT1-1", "CT1-1 - Copy", "CT1-2", "CT1-2.001", "CT1-4", "CT1-4.001", "Bac tay tu dong")


def sua_tay_gat():
    col = next((c for c in bpy.data.collections if c.name.startswith("C04")), None)
    if col is None or "OTL_Inox" not in bpy.data.materials:
        return []
    inox = bpy.data.materials["OTL_Inox"]
    da = []
    for o in col.all_objects:
        if o.type != "MESH" or o.name not in TEN:
            continue
        for sl in o.material_slots:
            if sl.material and sl.material.name.startswith("OTL_Son"):
                sl.link = "OBJECT"            # mesh co the dung chung voi chi tiet khac -> chi doi doi tuong nay
                sl.material = inox
                da.append(o.name)
    return sorted(set(da))


if __name__ == "__main__" and "--" in sys.argv and "luu" in sys.argv[sys.argv.index("--") + 1:]:
    da = sua_tay_gat()
    print("inox tay gat:", len(da), da, flush=True)
    assert len(da) == len(TEN), da
    bpy.ops.wm.save_mainfile()
    print("da luu", bpy.data.filepath, flush=True)
