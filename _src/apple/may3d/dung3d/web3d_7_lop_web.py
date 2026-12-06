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
    L = {k: np.asarray(Image.open(LOP / f"{ten}__{k}_{w}.webp")) for k in "0px"}
    a = L["0"][..., 3:4].astype(np.float32) / 255
    i0, ip, ix = (giai_ma(L[k][..., :3]) for k in "0px")
    rgb = i0 + (son_lin / 0.5) * (ip - i0) + (np.array(xi_f0) / 0.8) * (ix - i0)
    return tm.ra_anh(np.dstack([rgb, a]), 0.0)


tong = 0
for g in GOC:
    for ht in ("tron", "san"):
        for lp in ("bong", "xuoc"):
            ten = f"{g}__{ht}__{lp}"
            A = {k: tm.doc_exr(str(VAO / f"{ten}__{k}.exr")) for k in "0px"}
            for w, wh in CO.items():
                a0 = co_lai(A["0"], wh)
                ghi(a0, LOP / f"{ten}__0_{w}.webp", alpha=a0[..., 3])
                for k in "px":
                    ghi(co_lai(A[k], wh)[..., :3], LOP / f"{ten}__{k}_{w}.webp")
            print("lop", ten, flush=True)

# anh mac dinh (khong JS / truoc khi ghep): den OTL + inox xuoc HL nhu may that (06/12: doi tu bong guong)
for g in GOC:
    for w in CO:
        Image.fromarray(ghep(f"{g}__tron__xuoc", lin("#1d1e20"), (0.63, 0.62, 0.6), w)).save(
            LOP / f"{g}__mac-dinh_{w}.webp", quality=88, method=6)

# kiem cong thuc: so voi anh Cycles that
for ten, goc, son, xi, ht, lp in (("KIEM_truoc__do_vang", "truoc", "#a51e22", (1.0, .766, .336), "tron", "bong"),
                                  ("KIEM_truoc__kem_xuoc", "truoc", "#d8ccb2", (.63, .62, .6), "san", "xuoc")):
    f = VAO / f"{ten}.exr"
    if not f.exists():
        continue
    that = tm.ra_anh(co_lai(tm.doc_exr(str(f)), CO[1920]), EV).astype(int)
    gh = ghep(f"{goc}__{ht}__{lp}", lin(son), xi, 1920).astype(int)
    d = np.abs(that - gh)
    print(f"KIEM {ten}: sai so TB {d.mean():.2f}/255, 99% diem <= {np.percentile(d, 99):.0f}", flush=True)
    Image.fromarray(np.hstack([that, gh]).astype(np.uint8)).resize((1920, 540)).save(VAO / f"{ten}__so_sanh.jpg", quality=88)

if HOME:
    im = Image.open(HOME).convert("RGBA")
    bg = Image.new("RGBA", im.size, (228, 229, 232, 255))
    Image.alpha_composite(bg, im).convert("RGB").resize((1920, 1080), Image.LANCZOS).save(RA / "home_1920.webp", quality=88, method=6)
    print("home_1920.webp")

for f in LOP.iterdir():
    tong += f.stat().st_size
print(f"lop: {len(list(LOP.iterdir()))} file, {tong / 1e6:.1f} MB")
