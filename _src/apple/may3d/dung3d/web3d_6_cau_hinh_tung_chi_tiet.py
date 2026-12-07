"""Cấu hình render lớp TỪNG CHI TIẾT (12 chi tiết sơn riêng, 07/12; c12 = ống thoát khói tách khỏi thân): chi tiết đó sơn 0,5, chỗ khác đen.

Chỉ render bộ xi "xuoc" (inox F0 = 0 → không phản chiếu, lớp dùng chung cho xi bóng / xước — web trừ nền cùng bộ xuoc);
chi tiết 01 (thân máy) thêm bộ xi "son" vì inox sơn theo thân. 3 góc × 2 hoàn thiện × (12 + 1) = 78 việc.
lop_ong_khoi.json: chỉ phần đổi khi tách ống (c01 xuoc + son, c12) = 18 việc + ảnh kiểm.
"""
import json
from pathlib import Path

RA = r"F:\Kho-anh\07_Render-3D\261206_OTL30-Blender\R11_tung-chi-tiet"
CT = [f"{i:02d}" for i in range(1, 13)]
viec = []
for g in ("truoc", "sau-trai", "chi-tiet"):
    for ht in ("tron", "san"):
        for c in CT:
            viec.append({"ten": f"{g}__{ht}__xuoc__c{c}", "goc": g, "son": [0.5, 0.5, 0.5], "hoan_thien": ht,
                         "xi": [0, 0, 0], "xi_r": 0.18, "ct": c, "exr": True})
        viec.append({"ten": f"{g}__{ht}__son__c01", "goc": g, "son": [0.5, 0.5, 0.5], "hoan_thien": ht,
                     "xi": [0, 0, 0], "xi_r": 0.06, "inox_son": True, "ct": "01", "exr": True})
MAU11 = ["#8a1c1c", "#d8d2c4", "#1d3b2a", "#c9a227", "#2b4c8c", "#5a5a5a", "#7a3e9d", "#e07b39", "#2e8b57", "#b0b7c0", "#3a2418", "#14a0a0"]
kiem = {"ten": "KIEM_truoc__12ct", "goc": "truoc", "son": {"c" + c: h for c, h in zip(CT, MAU11)},
        "hoan_thien": "tron", "xi": [0.8, 0.8, 0.8], "xi_r": 0.18, "exr": True}
viec.append(kiem)
f = Path(__file__).with_name("lop_tung_chi_tiet.json")
f.write_text(json.dumps({"ra": RA, "w": 1920, "h": 1080, "spp": 1024, "viec": viec}, ensure_ascii=False), encoding="utf-8")
ong = [v for v in viec if v.get("ct") in ("01", "12")] + [kiem]
# thu muc rieng R12 (khong ghi de R11 trong kho anh); lop web ma hoa tu R12 thay c01 cu (con ong)
Path(__file__).with_name("lop_ong_khoi.json").write_text(
    json.dumps({"ra": RA.replace("R11_tung-chi-tiet", "R12_ong-khoi"), "w": 1920, "h": 1080, "spp": 1024, "viec": ong}, ensure_ascii=False), encoding="utf-8")
t = Path(__file__).with_name("lop_tung_chi_tiet_thu.json")
t.write_text(json.dumps({"ra": RA + r"\_thu", "w": 640, "h": 360, "spp": 32,
                         "viec": [dict(kiem, ten="THU_12ct_ro", exr=False)]}, ensure_ascii=False), encoding="utf-8")
print(len(viec))
