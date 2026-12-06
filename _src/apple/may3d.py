# may3d.py — mục "Xem 3D" kiểu Inventor trên trang máy (Claude 06/12/2026). Chạy SAU phong.py, chỉ chèn thêm, không sửa build.py.
# Mô hình: 14 cụm GLB (Blender nguồn màu → meshopt) đã xáo byte ở 3d/otl30/*.bin; lớp ảnh Cycles ghép màu ở 3d/otl30/lop/ (mau3d.js).
# Nguồn dựng: F:\Project\112_Quanly\121_Inventor_3D\19_OTL30_Khung-may-30kg\02_Inventor_R00\web3d_*.py
import json as _json
import html as _html

MAY3D = {
    "otl-30": dict(
        ten="OTL-30", thu_muc="3d/otl30/",
        cum=[
            ("01-khung-duoi", "Khung đế", "Khung chịu lực, chân tăng chỉnh"),
            ("02-khung-tren", "Khung trên và trống rang", "Vỏ trống inox, ống dẫn khí"),
            ("03-bep", "Buồng đốt", "Đầu đốt và buồng lửa dưới trống"),
            ("04-mat-gang", "Mặt gang", "Cửa xả hạt, kính quan sát, cây lấy mẫu"),
            ("05-nia", "Khay làm nguội", "Khay inox, tay đảo, xi-lanh cửa xả"),
            ("06-pheu", "Phễu nạp liệu", "Phễu chứa hạt xanh, cửa nạp khí nén"),
            ("07-quat-nguoi", "Quạt làm nguội", "Quạt hút dưới khay làm nguội"),
            ("08-cyclone", "Cyclone thu vỏ lụa", "Quạt hút khói, van xoay xả vỏ"),
            ("09-motor-trong", "Mô-tơ trống", "Hộp số và tay quay trống"),
            ("10-xilanh", "Xi-lanh cửa xả", "Mở cửa xả hạt tự động"),
            ("11-hop-dieu-khien", "Hộp điều khiển", "Màn hình cảm ứng, nút dừng khẩn"),
            ("12-tu-vo", "Tủ điện · vỏ", "Vỏ tủ sơn nhám, chân đế"),
            ("13-tu-cua", "Tủ điện · cửa", "Cửa tủ có khoá, mở được"),
            ("14-tu-bang-dien", "Tủ điện · tấm lắp", "Tấm lắp thiết bị điện"),
            ("15-ca-phe", "Cà phê đang làm nguội", "15 kg cà phê rang trên khay, tay đảo đang quay"),
        ],
        shots=[("truoc", "Mặt trước"), ("sau-trai", "Phía sau, bên trái"), ("chi-tiet", "Mặt gang và cửa xả")],
    ),
}

# 06/12 Thành: "chọn được màu sơn cho các bộ phận ngoại quan, và chọn được màu xi cho các bộ phận inox",
# "chọn màu sơn là ở dưới có hình render luôn", "màu y như thật" → bảng màu DÙNG CHUNG với Blender (web3d_5):
# may3d/mau_otl30.json — sơn hex sRGB; xi = hệ số phản xạ kim loại thật (tuyến tính) + độ nhám.
MAU = _json.loads((HERE / "may3d" / "mau_otl30.json").read_text(encoding="utf-8"))

_IC = {
    "home": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
    "fit": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/><rect x="8" y="8" width="8" height="8" rx="1"/>',
    "spin": '<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/>',
    "shot": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    "full": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    "cafe": '<ellipse cx="12" cy="12" rx="6" ry="9" transform="rotate(35 12 12)"/><path d="M8 17.5c3.5-2 3.2-7.5 8-11"/>',
}


def _ic(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{_IC[k]}</svg>'


def _nut(a, nhan, goi_y, bat=None):
    pr = f' aria-pressed="{bat}"' if bat is not None else ""
    return f'<button type="button" class="x3d-b" data-a="{a}"{pr} title="{goi_y}" aria-label="{nhan}">{_ic(a)}<span class="t">{nhan}</span></button>'


def _muc_3d(cfg, kich_thuoc):
    E_ = _html.escape
    ds = [dict(f=f, n=n, bytes=kich_thuoc[f]) for f, n, _ in cfg["cum"]]
    tong = sum(kich_thuoc.values()) / 1e6
    # 06/12 Thành: "chỉ đơn giản là render xem màu máy" → bỏ cây mô hình, mở tủ, đo, tách rời, kiểu hiển thị
    p = cfg["thu_muc"]
    s0 = MAU["son"][0]

    def o_son(s, i):
        tit = s.get("ten") or f'{s["ma"]} · sơn {"sần" if s["ht"] == "san" else "trơn"}'
        lop = ' class="san"' if s["ht"] == "san" else ""
        return (f'<button type="button"{lop} data-k="{E_(s["k"])}" aria-pressed="{str(i == 0).lower()}" title="{E_(tit)}" '
                f'aria-label="Màu sơn {E_(tit)}"><i style="background:{s["hex"]}"></i><span>{E_(s["ma"])}</span></button>')

    tabs = "".join(f'<button type="button" role="tab" data-loc="{k}" aria-selected="{str(k == "den").lower()}">{E_(t)}</button>'
                   for k, t in MAU["nhom"])
    son = "".join(o_son(s, i) for i, s in enumerate(MAU["son"]))
    xi = "".join(f'<button type="button" data-k="{x["k"]}" aria-pressed="{str(i == 0).lower()}" title="{E_(x["ten"])}" '
                 f'aria-label="Màu xi {E_(x["ten"])}"><i style="background:{x["hex"]}"></i></button>' for i, x in enumerate(MAU["xi"]))
    mau = f'''<div class="x3d-mau">
<div class="x3d-khoi"><div class="x3d-hang"><b>Màu sơn</b><span class="x3d-ten" data-ten="son" aria-live="polite">{E_(s0["ten"])}</span></div>
<div class="x3d-loc"><div class="x3d-tabs" role="tablist" aria-label="Nhóm màu sơn">{tabs}</div>
<label class="x3d-tim"><span class="sr">Tìm mã màu</span><input type="search" inputmode="search" autocomplete="off" placeholder="Tìm mã, vd M9668A"></label></div>
<div class="x3d-sw x3d-sw-son" role="group" aria-label="Bảng màu sơn tĩnh điện">{son}
<label class="x3d-tuy" title="Tự chọn màu sơn bất kỳ"><input type="color" value="#1d1e20" aria-label="Tự chọn màu sơn"><span>Tự chọn</span></label></div>
<p class="x3d-rong" hidden>Không có mã màu này trong bảng.</p></div>
<div class="x3d-khoi"><div class="x3d-hang"><b>Màu xi</b><span class="x3d-ten" data-ten="xi" aria-live="polite">{E_(MAU["xi"][0]["ten"])}</span></div>
<div class="x3d-sw x3d-sw-xi" role="group" aria-label="Màu xi các chi tiết inox">{xi}</div></div>
</div>'''
    shots = "".join(
        f'<figure data-goc="{k}"><button type="button" aria-label="Xem lớn: {E_(c)}">'
        f'<img src="{p}lop/{k}__mac-dinh_800.webp" alt="{E_(cfg["ten"])}, {E_(c).lower()} — ảnh render Blender" width="800" height="450" loading="lazy" decoding="async">'
        f'<canvas width="800" height="450" hidden></canvas></button><figcaption>{E_(c)}</figcaption></figure>' for k, c in MAU["goc_anh"])
    mau_js = {"son": MAU["son"], "xi": [{k: x[k] for k in ("k", "ten", "c", "r", "lop")} for x in MAU["xi"]]}
    bar = "".join([
        _nut("home", "Trang chủ", "Về góc nhìn ban đầu (H)"),
        _nut("fit", "Vừa khung", "Thu phóng vừa khung (F)"),
        _nut("spin", "Tự xoay", "Xoay tròn tự động", "false"),
        # 06/12 Thành: "không cho tải 3D, không chụp / copy" -> bỏ nút Chụp ảnh (và Tải ảnh ở ảnh lớn)
        _nut("cafe", "Cà phê", "Bật / tắt 15 kg cà phê rang trên khay làm nguội", "true"),
        _nut("full", "Toàn màn hình", "Xem toàn màn hình", "false"),
    ])
    return f'''<section class="sec dk bg-c x3d-sec" id="xem-3d"><div class="wrap">
<div class="x3d-head"><div><p class="eyebrow">Mô hình 3D · phối màu</p><h2 class="h-l">Chọn màu cho {E_(cfg["ten"])} của bạn.</h2></div>
<p class="lead">Xoay mô hình 3D, chọn màu sơn tĩnh điện theo mã và màu xi cho các chi tiết inox — ba ảnh render Blender bên dưới đổi theo ngay.</p></div>
<div class="x3d" tabindex="0" aria-label="Trình xem 3D {E_(cfg["ten"])}" data-name="{E_(cfg["ten"])}" data-base="{p}" data-files='{E_(_json.dumps(ds, ensure_ascii=False))}' data-mau='{E_(_json.dumps(mau_js, ensure_ascii=False, separators=(",", ":")))}'>
<div class="x3d-bar" role="toolbar" aria-label="Công cụ xem 3D">{bar}</div>
{mau}
<div class="x3d-vp"><img class="x3d-poster" src="{p}home_1920.webp" alt="{E_(cfg["ten"])} — ảnh dựng 3D" width="1920" height="1080" decoding="async" loading="lazy">
<div class="x3d-cv"></div>
<div class="x3d-loadbox"><p class="x3d-msg">Mô hình 3D · {tong:.1f} MB</p><div class="x3d-prog"><i></i></div><button type="button" class="x3d-go">Tải mô hình 3D</button></div>
<button type="button" class="x3d-cham" aria-pressed="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 11V5a1.5 1.5 0 0 1 3 0v5l4.2.8a2 2 0 0 1 1.6 2.3L17 18a3 3 0 0 1-3 2.5h-2.6a3 3 0 0 1-2.4-1.2L5.5 14.6a1.5 1.5 0 0 1 2.3-1.9L9 14"/></svg><span>Chạm để xoay 3D</span></button>
</div>
<div class="x3d-foot"><span class="x3d-status" aria-live="polite"></span><span class="x3d-help">Kéo trái: xoay · giữ chuột giữa / kéo phải: dời · <kbd>Shift</kbd> + chuột giữa: xoay · cuộn: phóng to · nhấp đúp: lấy tâm xoay · nhấp đúp chuột giữa / <kbd>F</kbd> vừa khung · <kbd>H</kbd> trang chủ</span><span class="x3d-help-cu">1 ngón: xoay · 2 ngón: dời, phóng to</span></div>
</div>
<div class="x3d-shots">{shots}</div>
<p class="x3d-shots-ten" aria-live="polite">Ảnh render Blender Cycles · sơn đen nhám OTL (màu máy thật) · inox xước HL (như máy thật)</p>
<p class="x3d-note">Màu sơn lấy theo bảng màu sơn tĩnh điện TNP &amp; HD, đo từ ảnh chụp tấm mẫu nên chỉ gần đúng — đối chiếu tấm mẫu thật trước khi chốt. Mô hình và ảnh minh hoạ {E_(cfg["ten"])} bản một tủ điện; cấu hình, màu sơn và kích thước thực tế theo hợp đồng.</p>
<dialog class="x3d-lb" aria-label="Ảnh render cỡ lớn"><div class="x3d-lb-khung"><canvas width="1920" height="1080"></canvas><p class="x3d-lb-cho">Đang dựng ảnh…</p></div>
<div class="x3d-lb-dk"><button type="button" data-lb="truoc" aria-label="Ảnh trước">‹</button><p class="x3d-lb-ten"></p><button type="button" data-lb="sau" aria-label="Ảnh sau">›</button>
<button type="button" data-lb="dong" aria-label="Đóng">✕</button></div></dialog>
</div></section>'''

_IMPORTMAP = ('<script type="importmap">{"imports":{'
              '"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",'
              '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/",'
              '"three-mesh-bvh":"https://cdn.jsdelivr.net/npm/three-mesh-bvh@0.8.3/build/index.module.js"}}</script>')

_main_may3d = main


def main():
    import hashlib
    _main_may3d()
    src = HERE / "may3d"
    v = {}
    for f in ("mau3d.js", "xem3d.js", "xem3d.css"):
        shutil.copy(src / f, OUT / f)
        v[f] = hashlib.md5((src / f).read_bytes()).hexdigest()[:8]
    for slug, cfg in MAY3D.items():
        trang = OUT / f"{slug}.html"
        thu = OUT / cfg["thu_muc"]
        kt = {f: (thu / f"{f}.bin").stat().st_size for f, _, _ in cfg["cum"]}
        h = trang.read_text(encoding="utf-8")
        if 'id="xem-3d"' in h:
            continue
        muc = _muc_3d(cfg, kt)
        i = h.find('id="gallery"')
        i = h.rfind("<section", 0, i) if i > 0 else h.find('<section class="sec bg-c cta-band')
        h = h[:i] + muc + "\n" + h[i:]
        h = h.replace("</head>", f'<link rel="stylesheet" href="xem3d.css?v={v["xem3d.css"]}">{_IMPORTMAP}</head>', 1)
        h = h.replace("</body>", f'<script defer src="mau3d.js?v={v["mau3d.js"]}"></script><script defer src="xem3d.js?v={v["xem3d.js"]}"></script></body>', 1)
        trang.write_text(h, encoding="utf-8")
        print(f"[may3d] {slug}: {len(kt)} cum, {sum(kt.values()) / 1e6:.2f} MB")

# Chuẩn hoá cuối (Claude 06/12/2026): bảo vệ nội dung + SEO + WebP + truy cập — xem chuan.py
exec(compile((HERE / "chuan.py").read_text(encoding="utf-8"), str(HERE / "chuan.py"), "exec"))
