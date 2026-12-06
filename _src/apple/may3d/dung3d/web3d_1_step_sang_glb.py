# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 1: 14 cum STEP (04_Xem-doi-chieu, truc Z dung, cua tu mo 90) -> 14 GLB tho.

  python -I web3d_1_step_sang_glb.py <thu-muc-ra> [tol_linear=0.5] [tol_angular=0.4]

Hop dieu khien dung ban DAY DU (co man HMI, nut E-Stop) thay ban gon - web can thay man hinh.
Ra: <ra>/<ma>.glb (mm, Y dung theo glTF - cascadio tu doi truc).
"""
import sys
import time
from pathlib import Path

import cascadio

GOC = Path(__file__).resolve().parent.parent / "04_Xem-doi-chieu"
CUM = GOC / "14-cum-rieng_khong-nhap-EPLAN"
DS = [
    ("01-khung-duoi", CUM / "OTL30_Khung-duoi_1-Khung_R00.step"),
    ("02-khung-tren", CUM / "OTL30_Khung-tren_2-Khung-bon-trong_R00.step"),
    ("03-bep", CUM / "OTL30_Bep_3-Bep_R00.step"),
    ("04-mat-gang", CUM / "OTL30_Mat-gang_4-Mat-gang-cay-rut-may_R00.step"),
    ("05-nia", CUM / "OTL30_Lam-nguoi_5-Nia_R00.step"),
    ("06-pheu", CUM / "OTL30_Nap-lieu_6-Pheu_R00.step"),
    ("07-quat-nguoi", CUM / "OTL30_Lam-nguoi_7-Quat_R00.step"),
    ("08-cyclone", CUM / "OTL30_Cyclone_8-Cyclone_R00.step"),
    ("09-motor-trong", CUM / "OTL30_Trong_9-Motor-tay-quay_R00.step"),
    ("10-xilanh", CUM / "OTL30_Xilanh_10-Xilanh-cua-xa_R00.step"),
    ("11-hop-dieu-khien", GOC / "OTL30_Tu-dieu-khien_Hop-dieu-khien-day-du_R00.step"),
    ("12-tu-vo", CUM / "OTL30_Tu-dien_12-Vo_R00.step"),
    ("13-tu-cua", CUM / "OTL30_Tu-dien_13-Cua_Cua-mo-90_R00.step"),
    ("14-tu-bang-dien", CUM / "OTL30_Tu-dien_14-Bang-dien_R00.step"),
]

ra = Path(sys.argv[1])
ra.mkdir(parents=True, exist_ok=True)
tl = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
ta = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
for ma, f in DS:
    assert f.exists(), f"thieu {f}"
    t = time.time()
    out = ra / f"{ma}.glb"
    assert cascadio.step_to_glb(str(f), str(out), tol_linear=tl, tol_angular=ta) == 0, f"cascadio loi {f.name}"
    print(f"{ma}: {out.stat().st_size / 1e6:.2f} MB  {time.time() - t:.0f} s", flush=True)
