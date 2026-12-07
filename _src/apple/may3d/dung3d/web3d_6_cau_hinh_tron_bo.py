# -*- coding: utf-8 -*-
"""Cau hinh render TRON BO lop anh web (07/12/2026) - gom R08 (nen) + R09 (son toan bo) + R10 (3 vung) + R11 (tung chi tiet)
vao MOT thu muc moi, sau khi doi mo hinh (ong thoat khoi tach rieng, tay gat mat gang thanh inox).

  python web3d_6_cau_hinh_tron_bo.py <ten-thu-muc vd R13_tay-gat-inox>
  -> lop_tron_bo.json (1920x1080, 1024 spp) + lop_home_4k.json (anh home 3840x2160 PNG cho web3d_7)
  blender -b <blend> -P web3d_6_render_dep.py -- lop_tron_bo.json
  python web3d_7_lop_web.py <thu-muc> <_src/apple/3d/otl30> <thu-muc>/home_4k.png

Lop (cong thuc ghep web3d_7): I = I0 + a/0,5 (P - I0) + F/0,8 (Ix - I0)
  nen    : <goc>__<ht>__<bong|xuoc>__{0,p,x}  (0 = son 0 xi 0, p = son 0,5, x = xi F0 0,8)
  son    : <goc>__<ht>__son__{0,p}            (inox son theo than, xi khong tac dung)
  vung   : <goc>__<ht>__<bong|xuoc|son>__p{1,2,3}
  chi tiet: <goc>__<ht>__xuoc__c01..c12 + <goc>__<ht>__son__c01
Khong ghi de thu muc cu trong kho anh (luat 01-09): moi lan doi mo hinh -> thu muc R moi.
"""
import json
import sys
from pathlib import Path

GOC_RA = r"F:\Kho-anh\07_Render-3D\261206_OTL30-Blender"
TEN = sys.argv[1] if len(sys.argv) > 1 else "R13_tay-gat-inox"
RA = GOC_RA + "\\" + TEN
BO = {"bong": dict(xi_r=0.06), "xuoc": dict(xi_r=0.18), "son": dict(xi_r=0.06, inox_son=True)}
CT = [f"{i:02d}" for i in range(1, 13)]
X5 = [0.5, 0.5, 0.5]


def lop(ten, g, ht, lp, son, xi=(0, 0, 0), **k):
    return {"ten": ten, "goc": g, "son": son, "hoan_thien": ht, "xi": list(xi), "exr": True, **BO[lp], **k}


viec = []
for g in ("truoc", "sau-trai", "chi-tiet"):
    for ht in ("tron", "san"):
        for lp in ("bong", "xuoc"):
            viec += [lop(f"{g}__{ht}__{lp}__0", g, ht, lp, [0, 0, 0]),
                     lop(f"{g}__{ht}__{lp}__p", g, ht, lp, X5),
                     lop(f"{g}__{ht}__{lp}__x", g, ht, lp, [0, 0, 0], (0.8, 0.8, 0.8))]
        viec += [lop(f"{g}__{ht}__son__0", g, ht, "son", [0, 0, 0]), lop(f"{g}__{ht}__son__p", g, ht, "son", X5)]
        for lp in BO:
            viec += [lop(f"{g}__{ht}__{lp}__p{z}", g, ht, lp, X5, vung=z) for z in "123"]
        viec += [lop(f"{g}__{ht}__xuoc__c{c}", g, ht, "xuoc", X5, ct=c) for c in CT]
        viec.append(lop(f"{g}__{ht}__son__c01", g, ht, "son", X5, ct="01"))
MAU12 = ["#8a1c1c", "#d8d2c4", "#1d3b2a", "#c9a227", "#2b4c8c", "#5a5a5a", "#7a3e9d", "#e07b39", "#2e8b57", "#b0b7c0", "#3a2418", "#14a0a0"]
viec += [lop("KIEM_truoc__do_vang", "truoc", "tron", "bong", "#a51e22", (1.0, .766, .336)),
         lop("KIEM_truoc__kem_xuoc", "truoc", "san", "xuoc", "#d8ccb2", (.63, .62, .6)),
         lop("KIEM_truoc__son_xanh", "truoc", "tron", "son", "#101d50"),
         lop("KIEM_truoc__3mau", "truoc", "tron", "xuoc", {"1": "#8a1c1c", "2": "#d8d2c4", "3": "#1d3b2a"}, (.8, .8, .8)),
         lop("KIEM_truoc__12ct", "truoc", "tron", "xuoc", {"c" + c: h for c, h in zip(CT, MAU12)}, (.8, .8, .8))]
d = Path(__file__).parent
(d / "lop_tron_bo.json").write_text(json.dumps({"ra": RA, "w": 1920, "h": 1080, "spp": 1024, "viec": viec},
                                               ensure_ascii=False), encoding="utf-8")
home = [{"ten": "home_4k", "goc": "home", "son": "#1d1e20", "hoan_thien": "tron", "xi": [0.63, 0.62, 0.6], "xi_r": 0.18,
         "exr": False}]
(d / "lop_home_4k.json").write_text(json.dumps({"ra": RA, "w": 3840, "h": 2160, "spp": 1024, "viec": home},
                                               ensure_ascii=False), encoding="utf-8")
print(TEN, len(viec), "viec + 1 home 4K")
