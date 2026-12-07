# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 8: danh sach chi tiet SON / INOX theo cum (tu file .blend) cho phieu yeu cau son PDF (phoi3d.js).

  blender -b OTL30_Web-3D_Nguon-mau_R00.blend -P web3d_8_chi_tiet_son.py -- <_src/apple/may3d/chi_tiet_otl30.json>

Ten chi tiet = ten trong mo hinh Inventor (ma ban ve CT1-10-1, BON TRONG 30KG...) -> doi ky thuat tra duoc ban ve.
Son: OTL_SonVo / OTL_SonTu / OTL_Gang (doi mau theo vung). Inox: OTL_Inox (xuoc) / OTL_InoxBong / OTL_InoxLuoi.
Oc OTL_OcInox, mo-to OTL_SonMoTo, thep chiu nhiet... khong doi mau -> khong liet ke.
"""
import json
import re
import sys

import bpy
import os
import runpy

# 07/12: ong thoat khoi trong C02 -> vat lieu OTL_SonVo_Ong, liet ke rieng o khoa "02o" (phieu: chi tiet 12)
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web3d_2c_ong_khoi.py"), run_name="web3d_2c")["tach_ong"]()

LOAI = {"OTL_SonVo": "son", "OTL_SonTu": "son", "OTL_Gang": "son",
        "OTL_Inox": "xuoc", "OTL_InoxBong": "bong", "OTL_InoxLuoi": "luoi"}


def ten(o):
    t = re.sub(r"\.\d+$", "", o.name)
    if "Ã" in t or "Â" in t:                  # ten STEP UTF-8 bi doc nham latin-1 (vd "Ong Ã¸49" = "Ong ø49")
        try:
            t = t.encode("latin-1").decode("utf-8")
        except UnicodeError:
            pass
    if re.fullmatch(r"\d+|mat_.*", t):
        return None
    bs = "_BO_SUNG" in t                       # chi tiet dung them cho anh (CAD R00 thieu), van co tren may that
    t = t.replace("_BO_SUNG", "").replace("_", " ").strip()
    return t + (" (dựng bổ sung)" if bs else "")


ra = {}
for col in sorted(bpy.data.collections, key=lambda c: c.name):
    if not (len(col.name) > 2 and col.name[0] == "C" and col.name[1:3].isdigit()):
        continue
    ma = col.name[1:3]
    for o in col.all_objects:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m = sl.material
            k = LOAI.get(m.name.split("__V")[0]) if m else None
            n = ten(o)
            if m and m.name == "OTL_SonVo_Ong":
                k, d = "son", ra.setdefault(ma + "o", {})
            else:
                d = ra.setdefault(ma, {})
            if k and n:
                d.setdefault(k, set()).add(n)
out = {c: {k: sorted(v) for k, v in d.items()} for c, d in ra.items() if d}
f = sys.argv[sys.argv.index("--") + 1]
open(f, "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
print("chi tiet:", {c: {k: len(v) for k, v in d.items()} for c, d in out.items()})
