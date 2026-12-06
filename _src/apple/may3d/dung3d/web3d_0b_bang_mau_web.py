# Dung bang mau web/Blender tu ket qua do 6 to bang mau son tinh dien TNP & HD (anh F:\Kho-anh\iphone-photo\Mau)
import json, colorsys, re, sys
DO = json.load(open(sys.argv[1], encoding="utf-8"))
KIM = {"M8009A","M8024A","M8766A","M8902A","M3005A","M7244B","M4026A","M4004A-TRS","P2300A-TRS","M8182W","M8184W",
       "M8187W","M7246W","M8180W","P8007H","M8008H","M8033H"}
def ht(ma):
    duoi = re.sub(r"^[A-Z]+\d+", "", ma).split("-")[0]
    return "san" if duoi in ("W", "WS", "H", "L") else "tron"
TAY = {"M2089A": "do", "M2094A": "do", "M6085A": "xanhla", "M6090WS": "xanhla", "M7237A": "nau", "M7260D": "nau", "M7697A": "nau"}
def nhom(ma, h):
    if ma in KIM: return "kim"
    if ma in TAY: return TAY[ma]
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    if l < 0.17: return "den"
    if l > 0.84 and (s < 0.75 or 30 < hh * 360 < 75): return "trang"
    if s < 0.13 or (s < 0.2 and l < 0.5):
        return "trang" if l > 0.78 else "xam"
    d = hh * 360
    if l > 0.74 and s < 0.45 and 25 < d < 75: return "trang"
    if d < 18 or d >= 330:
        return "nau" if l < 0.32 and s < 0.5 else "do"
    if d < 48: return "nau" if (l < 0.45 or s < 0.42) else "cam"
    if d < 70: return "nau" if s < 0.3 else "cam"
    if d < 170: return "xanhla"
    if d < 285: return "xanhduong"
    return "do"
son = [dict(k="otl", ma="OTL", ten="Đen nhám OTL — màu máy thật", hex="#1d1e20", ht="tron", nhom="den")]
def bot_choi(h):      # o son bong bi choa den khi chup -> do ra trang tuyet doi; giu toi da 244 nhu son trang that
    c = [int(h[i:i+2], 16) for i in (1, 3, 5)]
    if min(c) > 238:
        k = 244 / max(c); c = [round(v * k) for v in c]
    return "#%02x%02x%02x" % tuple(c)
for x in DO:
    x["hex"] = bot_choi(x["hex"])
    son.append(dict(k=x["ma"], ma=x["ma"], hex=x["hex"], ht=ht(x["ma"]), nhom=nhom(x["ma"], x["hex"])))
NHOM = [["den","Đen"],["xam","Xám"],["trang","Trắng · kem"],["nau","Nâu · be"],["do","Đỏ · hồng"],["cam","Cam · vàng"],
        ["xanhla","Xanh lá"],["xanhduong","Xanh dương · tím"],["kim","Ánh kim · vân búa"]]
XI = [
 # 06/12 so ~5000 anh may that trong kho: vo trong OTL la inox XUOC HL sang bac -> mac dinh; tay dao / long khay luon bong
 dict(k="xuoc", ten="Inox xước HL (như máy thật)", c=[.63,.62,.6], r=.18, lop="xuoc", hex="#c4c3c0"),
 dict(k="bong", ten="Inox bóng gương", c=[.63,.62,.6], r=.06, lop="bong", hex="#d4d3d0"),
 dict(k="crom", ten="Xi crôm", c=[.55,.556,.554], r=.04, lop="bong", hex="#e3e5e8"),
 dict(k="vang", ten="Xi vàng", c=[1.0,.766,.336], r=.06, lop="bong", hex="#f1cf7e"),
 dict(k="vangdong", ten="Xi vàng đồng", c=[.887,.789,.434], r=.08, lop="bong", hex="#e3d49f"),
 dict(k="dongdo", ten="Xi đồng đỏ", c=[.955,.638,.538], r=.08, lop="bong", hex="#f2b7a6"),
 dict(k="hong", ten="Xi vàng hồng", c=[.975,.68,.47], r=.07, lop="bong", hex="#f5c4a0"),
 dict(k="den", ten="Xi đen bóng", c=[.045,.045,.05], r=.06, lop="bong", hex="#3a3a3d"),
]
out = dict(nguon="Màu sơn đo từ ảnh chụp 6 tờ bảng màu sơn tĩnh điện TNP & HD (06/12/2026), đã cân bằng trắng theo nền giấy — gần đúng, đối chiếu tấm mẫu thật trước khi chốt.",
           nhom=NHOM, son=son, xi=XI,
           goc_anh=[["truoc","Mặt trước"],["sau-trai","Phía sau, bên trái"],["chi-tiet","Mặt gang và cửa xả"]])
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(son), Counter(s["nhom"] for s in son), Counter(s["ht"] for s in son))
