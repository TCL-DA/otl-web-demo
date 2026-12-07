"""Cấu hình render lớp phối 3 màu: mỗi vùng một lớp p (vùng đó sơn 0,5, vùng khác đen) × 3 góc × 2 hoàn thiện × 3 bộ xi."""
import json, sys
from pathlib import Path

RA = r"F:\Kho-anh\07_Render-3D\261206_OTL30-Blender\R10_phoi-3-mau"
BO = {"bong": dict(xi_r=0.06), "xuoc": dict(xi_r=0.18), "son": dict(xi_r=0.06, inox_son=True)}
viec = []
for g in ("truoc", "sau-trai", "chi-tiet"):
    for ht in ("tron", "san"):
        for lp, th in BO.items():
            for z in "123":
                viec.append({"ten": f"{g}__{ht}__{lp}__p{z}", "goc": g, "son": [0.5, 0.5, 0.5], "hoan_thien": ht,
                             "xi": [0, 0, 0], "vung": z, "exr": True, **th})
kiem = {"ten": "KIEM_truoc__3mau", "goc": "truoc", "son": {"1": "#8a1c1c", "2": "#d8d2c4", "3": "#1d3b2a"},
        "hoan_thien": "tron", "xi": [0.8, 0.8, 0.8], "xi_r": 0.18, "exr": True}
viec.append(kiem)
f = Path(__file__).with_name("lop_vung.json")
f.write_text(json.dumps({"ra": RA, "w": 1920, "h": 1080, "spp": 1024, "viec": viec}, ensure_ascii=False), encoding="utf-8")
t = Path(__file__).with_name("lop_vung_thu.json")
t.write_text(json.dumps({"ra": RA + r"\_thu", "w": 640, "h": 360, "spp": 32,
                         "viec": [dict(kiem, ten="THU_3mau_ro", exr=False, son={"1": "#ff0000", "2": "#00ff00", "3": "#0000ff"})]}), encoding="utf-8")
print(len(viec))
