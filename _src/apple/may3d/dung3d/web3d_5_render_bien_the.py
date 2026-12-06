# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 5: render Cycles MOI PHOI MAU (mau son x mau xi) cho dai anh duoi khung 3D tren web.

  blender -b <OTL30_Web-3D_Nguon-mau.blend> -P web3d_5_render_bien_the.py -- <mau_otl30.json> <thu-muc-ra> <rong> <cao> <samples>

- dung canh bang web3d_3_blender_render.py (den, HDRI chi phan chieu, san bat bong, camera) - khong lap lai code
- son: OTL_SonVo + OTL_SonTu + OTL_Gang (bo phan son ngoai quan); xi: OTL_Inox (mau + do nham)
- ra: <goc>__<son>__<xi>.png (nen trong); bo qua file da co (chay lai tiep tuc duoc)
- Thanh 06/12: "chon duoc mau son la o duoi co hinh render luon lien luon", "render dep len nha, blender"
"""
import bpy, sys, os, json, time, runpy

a = sys.argv[sys.argv.index("--") + 1:]
JS, RA, W, H, SPP = a[0], a[1], int(a[2]), int(a[3]), int(a[4])
os.makedirs(RA, exist_ok=True)
CFG = json.load(open(JS, encoding="utf-8"))

# dung canh tu script render chung (GOC "khong" = chi dung, khong render)
sys.argv = [sys.argv[0], "--", RA, str(W), str(H), str(SPP), "khong"]
ns = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web3d_3_blender_render.py"))
sc = bpy.context.scene
sc.render.use_persistent_data = True          # giu BVH giua cac lan render: doi mau khong dung lai canh
cy = sc.cycles
cy.adaptive_threshold = 0.005


def srgb_lin(x):
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def hex_lin(h):
    h = h.lstrip("#")
    return tuple(srgb_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def p(ten):
    m = bpy.data.materials.get(ten)
    return m.node_tree.nodes["Principled BSDF"] if m else None


SON = [p(n) for n in ("OTL_SonVo", "OTL_SonTu", "OTL_Gang") if p(n)]
GOC_SON = [tuple(x.inputs["Base Color"].default_value) for x in SON]
INOX = p("OTL_Inox")
assert SON and INOX, "thieu vat lieu OTL_* trong .blend"


def dat_son(s):
    for x, g in zip(SON, GOC_SON):
        x.inputs["Base Color"].default_value = g if s.get("goc") else (*hex_lin(s["hex"]), 1)


def dat_xi(x):
    INOX.inputs["Base Color"].default_value = (*x["c"], 1)
    INOX.inputs["Roughness"].default_value = x["r"]


GOCS, dat_cam, gom = ns["GOCS"], ns["dat_cam"], ns["gom"]
cua = bpy.data.objects.get("BanLeCuaTu")
if cua:
    import math
    cua.rotation_euler = (0, 0, math.radians(90))
from mathutils import Vector

t0 = time.time()
dem = 0
tong = len(CFG["goc_anh"]) * len(CFG["son"]) * len(CFG["xi"])
for g, _ in CFG["goc_anh"]:            # theo goc truoc: camera dung yen, chi doi mau -> persistent data hieu qua nhat
    cfg = GOCS[g]
    if cfg == "mat":
        t, r = gom("04")
        dat_cam((0.5, -1, 0.3), tam=t, ban_kinh=r * 1.05, fov_doc=30.0, them=0.9)
    else:
        dat_cam(**cfg)
    for s in CFG["son"]:
        dat_son(s)
        for x in CFG["xi"]:
            dem += 1
            f = os.path.join(RA, f"{g}__{s['k']}__{x['k']}.png")
            if os.path.exists(f):
                continue
            dat_xi(x)
            sc.render.filepath = f
            bpy.ops.render.render(write_still=True)
            print(f"XONG {dem}/{tong} {os.path.basename(f)}  {time.time() - t0:.0f} s", flush=True)
print("HET", round(time.time() - t0), "s", flush=True)
