# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 7: lop anh Cycles tuyen tinh (web3d_6, EXR) -> webp ma hoa cho web tu GHEP moi mau son / xi.

  python -I web3d_7_lop_web.py <thu-muc-exr R03> <_src/apple/3d/otl30> [<anh-home-4k.png>]

Nguyen ly (anh tuyen tinh, premultiplied, cung 1 canh / camera / anh sang):
  I(son a, xi F) = I0 + a/0.5 * (Ip - I0) + F/0.8 * (Ix - I0)
  I0 = son den tuyet doi + xi F0 = 0 ; Ip = son xam 0,5 ; Ix = xi F0 0,8   (tung kenh R G B)
  -> anh = Khronos PBR Neutral(I / alpha) tron tren nen #e4e5e8 (y het Blender, xem web3d_tonemap.py)
Ma hoa 8 bit: e = (v * 2^EV / M)^(1/3), M = 4, EV = -1,6 (do sang da chot trong web3d_6) -> den sau van du muc.
Lop 0 kem alpha (bong do san). Moi goc x hoan thien (tron/san) x lop xi (bong/xuoc) = 3 file x 2 co (800, 1920).
Kiem: ghep lai tu chinh file webp roi so voi anh Cycles that (KIEM_*.exr) -> in sai so trung binh (thang 0-255).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import web3d_tonemap as tm  # noqa: E402

EV, M = -1.6, 4.0
VAO, RA = Path(sys.argv[1]), Path(sys.argv[2])
HOME = Path(sys.argv[3]) if len(sys.argv) > 3 else None
LOP = RA / "lop"
LOP.mkdir(parents=True, exist_ok=True)
CO = {1920: (1920, 1080), 800: (800, 450)}
GOC = ("truoc", "sau-trai", "chi-tiet")


def co_lai(a, wh):
    if a.shape[1] == wh[0]:
        return a
    return np.dstack([np.asarray(Image.fromarray(a[..., i].astype(np.float32), "F").resize(wh, Image.LANCZOS))
                      for i in range(a.shape[2])])


def ma_hoa(v):
    return (np.clip(np.maximum(v, 0) * 2.0 ** EV / M, 0, 1) ** (1 / 3) * 255 + 0.5).astype(np.uint8)


def giai_ma(e):
    return (e.astype(np.float32) / 255) ** 3 * M


def ghi(a, f, alpha=None):
    rgb = ma_hoa(a[..., :3])
    if alpha is not None:
        im = Image.fromarray(np.dstack([rgb, (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)]), "RGBA")
        im.save(f, quality=92, alpha_quality=100, method=6)
    else:
        Image.fromarray(rgb, "RGB").save(f, quality=92, method=6)


def lin(h):
    c = np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ghep(ten, son_lin, xi_f0, w):
    """Ghep tu CHINH file webp da ghi (dung y nhu trinh duyet se lam) -> anh sRGB uint8."""
    L = {k: np.asarray(Image.open(LOP / f"{ten}__{k}_{w}.webp")) for k in "0p"}
    L["x"] = L["0"][..., :3] if ten.endswith("__son") else np.asarray(Image.open(LOP / f"{ten}__x_{w}.webp"))
    a = L["0"][..., 3:4].astype(np.float32) / 255
    i0, ip, ix = (giai_ma(L[k][..., :3]) for k in "0px")
    rgb = i0 + (son_lin / 0.5) * (ip - i0) + (np.array(xi_f0) / 0.8) * (ix - i0)
    return tm.ra_anh(np.dstack([rgb, a]), 0.0)


tong = 0
# lop xi "son" (07/12: son toan bo, chua oc inox) chi co 0 + p: xi khong con tac dung -> web dung lop 0 thay lop x
KHOA = {"bong": "0px", "xuoc": "0px", "son": "0p"}
for g in GOC:
    for ht in ("tron", "san"):
        for lp, ks in KHOA.items():
            ten = f"{g}__{ht}__{lp}"
            if not (VAO / f"{ten}__0.exr").exists():     # thu muc render chi co mot phan bo lop -> bo qua phan thieu
                continue
            A = {k: tm.doc_exr(str(VAO / f"{ten}__{k}.exr")) for k in ks}
            for w, wh in CO.items():
                a0 = co_lai(A["0"], wh)
                ghi(a0, LOP / f"{ten}__0_{w}.webp", alpha=a0[..., 3])
                for k in ks[1:]:
                    ghi(co_lai(A[k], wh)[..., :3], LOP / f"{ten}__{k}_{w}.webp")
            print("lop", ten, flush=True)
        # 07/12 phoi 2-3 mau: lop rieng tung vung son (vung do son 0,5, vung khac den) - thu muc R10 chi co cac lop nay
        # 07/12 tung chi tiet (12 chi tiet, R11; c12 = ong thoat khoi): lop __c01..__c12 bo xuoc (+ c01 bo son) - cung cach ma hoa
        for lp in KHOA:
            for z in ["1", "2", "3"] + [f"c{i:02d}" for i in range(1, 13)]:
                ten = f"{g}__{ht}__{lp}__{z if z[0] == 'c' else 'p' + z}"
                if not (VAO / f"{ten}.exr").exists():
                    continue
                A = tm.doc_exr(str(VAO / f"{ten}.exr"))
                for w, wh in CO.items():
                    ghi(co_lai(A, wh)[..., :3], LOP / f"{ten}_{w}.webp")
                print("lop", ten, flush=True)


def ghep_vung(ten, mau3, xi_f0, w):
    """Ghep nhieu mau nhu mau3d.js: I = I0 + sum_z c_z/0,5 (P_z - I0) + F/0,8 (Ix - I0) (cung hoan thien)."""
    L0 = np.asarray(Image.open(LOP / f"{ten}__0_{w}.webp"))
    a = L0[..., 3:4].astype(np.float32) / 255
    i0 = giai_ma(L0[..., :3])
    ix = i0 if ten.endswith("__son") else giai_ma(np.asarray(Image.open(LOP / f"{ten}__x_{w}.webp"))[..., :3])
    rgb = i0 + (np.array(xi_f0) / 0.8) * (ix - i0)
    for z, h in zip("123", mau3):
        rgb = rgb + (lin(h) / 0.5) * (giai_ma(np.asarray(Image.open(LOP / f"{ten}__p{z}_{w}.webp"))[..., :3]) - i0)
    return tm.ra_anh(np.dstack([rgb, a]), 0.0)


# anh mac dinh (khong JS / truoc khi ghep): den OTL + inox xuoc HL nhu may that (06/12: doi tu bong guong)
for g in GOC:
    if not (VAO / f"{g}__tron__xuoc__0.exr").exists():
        continue
    for w in CO:
        Image.fromarray(ghep(f"{g}__tron__xuoc", lin("#1d1e20"), (0.63, 0.62, 0.6), w)).save(
            LOP / f"{g}__mac-dinh_{w}.webp", quality=88, method=6)

# kiem cong thuc: so voi anh Cycles that
for ten, goc, son, xi, ht, lp in (("KIEM_truoc__do_vang", "truoc", "#a51e22", (1.0, .766, .336), "tron", "bong"),
                                  ("KIEM_truoc__kem_xuoc", "truoc", "#d8ccb2", (.63, .62, .6), "san", "xuoc"),
                                  ("KIEM_truoc__son_xanh", "truoc", "#101d50", (0, 0, 0), "tron", "son")):
    f = VAO / f"{ten}.exr"
    if not f.exists():
        continue
    that = tm.ra_anh(co_lai(tm.doc_exr(str(f)), CO[1920]), EV).astype(int)
    gh = ghep(f"{goc}__{ht}__{lp}", lin(son), xi, 1920).astype(int)
    d = np.abs(that - gh)
    print(f"KIEM {ten}: sai so TB {d.mean():.2f}/255, 99% diem <= {np.percentile(d, 99):.0f}", flush=True)
    Image.fromarray(np.hstack([that, gh]).astype(np.uint8)).resize((1920, 540)).save(VAO / f"{ten}__so_sanh.jpg", quality=88)

f = VAO / "KIEM_truoc__3mau.exr"
if f.exists() and (LOP / "truoc__tron__xuoc__p1_1920.webp").exists():
    that = tm.ra_anh(co_lai(tm.doc_exr(str(f)), CO[1920]), EV).astype(int)
    gh = ghep_vung("truoc__tron__xuoc", ("#8a1c1c", "#d8d2c4", "#1d3b2a"), (.8, .8, .8), 1920).astype(int)
    d = np.abs(that - gh)
    print(f"KIEM 3 mau: sai so TB {d.mean():.2f}/255, 99% diem <= {np.percentile(d, 99):.0f}", flush=True)
    Image.fromarray(np.hstack([that, gh]).astype(np.uint8)).resize((1920, 540)).save(VAO / "KIEM_truoc__3mau__so_sanh.jpg", quality=88)

f = VAO / "KIEM_truoc__12ct.exr"
if f.exists() and (LOP / "truoc__tron__xuoc__c01_1920.webp").exists():
    MAU11 = ["#8a1c1c", "#d8d2c4", "#1d3b2a", "#c9a227", "#2b4c8c", "#5a5a5a", "#7a3e9d", "#e07b39", "#2e8b57", "#b0b7c0", "#3a2418", "#14a0a0"]
    L0 = np.asarray(Image.open(LOP / "truoc__tron__xuoc__0_1920.webp"))
    a = L0[..., 3:4].astype(np.float32) / 255
    i0 = giai_ma(L0[..., :3])
    rgb = i0 + (np.array((.8, .8, .8)) / 0.8) * (giai_ma(np.asarray(Image.open(LOP / "truoc__tron__xuoc__x_1920.webp"))[..., :3]) - i0)
    for i, h in enumerate(MAU11):
        rgb = rgb + (lin(h) / 0.5) * (giai_ma(np.asarray(Image.open(LOP / f"truoc__tron__xuoc__c{i + 1:02d}_1920.webp"))[..., :3]) - i0)
    that = tm.ra_anh(co_lai(tm.doc_exr(str(f)), CO[1920]), EV).astype(int)
    gh = tm.ra_anh(np.dstack([rgb, a]), 0.0).astype(int)
    d = np.abs(that - gh)
    print(f"KIEM 12 chi tiet: sai so TB {d.mean():.2f}/255, 99% diem <= {np.percentile(d, 99):.0f}", flush=True)
    Image.fromarray(np.hstack([that, gh]).astype(np.uint8)).resize((1920, 540)).save(VAO / "KIEM_truoc__12ct__so_sanh.jpg", quality=88)

if HOME:
    im = Image.open(HOME).convert("RGBA")
    bg = Image.new("RGBA", im.size, (228, 229, 232, 255))
    Image.alpha_composite(bg, im).convert("RGB").resize((1920, 1080), Image.LANCZOS).save(RA / "home_1920.webp", quality=88, method=6)
    print("home_1920.webp")

for f in LOP.iterdir():
    tong += f.stat().st_size
print(f"lop: {len(list(LOP.iterdir()))} file, {tong / 1e6:.1f} MB")
