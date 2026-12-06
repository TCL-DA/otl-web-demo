# may3d.py — mục "Xem 3D" kiểu Inventor trên trang máy (Claude 06/12/2026). Chạy SAU phong.py, chỉ chèn thêm, không sửa build.py.
# Mô hình: 14 cụm GLB (Blender nguồn màu → meshopt) đã xáo byte ở 3d/otl30/*.bin; ảnh render Cycles ở 3d/otl30/*.webp.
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
    "proj": '<path d="M3 7l9-4 9 4-9 4z"/><path d="M3 7v10l9 4 9-4V7"/><path d="M12 11v10"/>',
    "cut": '<path d="M4 20L20 4"/><path d="M6 8l2-2M16 18l2-2"/><rect x="3" y="3" width="18" height="18" rx="2"/>',
    "exp": '<rect x="9" y="9" width="6" height="6" rx="1"/><path d="M4 4l3 3M20 4l-3 3M4 20l3-3M20 20l-3-3"/>',
    "meas": '<path d="M3 17L17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/>',
    "door": '<path d="M5 3h10v18H5z"/><path d="M15 5l5 2v12l-5 2"/><circle cx="12" cy="12" r=".8"/>',
    "spin": '<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/>',
    "shot": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    "full": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    "tree": '<path d="M4 6h16M4 12h10M4 18h13"/>',
}


def _ic(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{_IC[k]}</svg>'


def _nut(a, nhan, goi_y, bat=None):
    pr = f' aria-pressed="{bat}"' if bat is not None else ""
    return f'<button type="button" class="x3d-b" data-a="{a}"{pr} title="{goi_y}" aria-label="{nhan}">{_ic(a)}<span class="t">{nhan}</span></button>'


def _muc_3d(cfg, kich_thuoc):
    E_ = _html.escape
    ds = [dict(f=f, n=n, bytes=kich_thuoc[f], **({"door": 1} if f.startswith("13") else {})) for f, n, _ in cfg["cum"]]
    tong = sum(kich_thuoc.values()) / 1e6
    # 06/12 Thành: "chỉ đơn giản là render xem màu máy" → bỏ cây mô hình, nút mở tủ
    p = cfg["thu_muc"]

    def o_mau(nhom, ds_mau, tieu_de, tuy=""):
        nut = "".join(f'<button type="button" data-nhom="{nhom}" data-k="{m["k"]}" aria-pressed="{str(i == 0).lower()}" '
                      f'title="{E_(m["ten"])}" aria-label="{tieu_de}: {E_(m["ten"])}"><i style="background:{m.get("hex") or m["mau"]}"></i></button>'
                      for i, m in enumerate(ds_mau))
        return (f'<div class="x3d-nhom"><b>{tieu_de}</b><span class="x3d-sw" role="group" aria-label="{tieu_de}">{nut}{tuy}</span>'
                f'<span class="x3d-ten" data-ten-nhom="{nhom}" aria-live="polite">{E_(ds_mau[0]["ten"])}</span></div>')

    tuy = ('<label class="x3d-tuy" title="Tự chọn màu sơn bất kỳ"><input type="color" value="#1d1e20" '
           'aria-label="Tự chọn màu sơn"><span>Tự chọn</span></label>')
    mau = o_mau("son", MAU["son"], "Màu sơn", tuy) + o_mau("xi", MAU["xi"], "Màu xi inox")
    s0, x0 = MAU["son"][0]["k"], MAU["xi"][0]["k"]
    shots = "".join(
        f'<a href="{p}bt/{k}__{s0}__{x0}_1920.webp" target="_blank" rel="noopener" data-goc="{k}"><img src="{p}bt/{k}__{s0}__{x0}_800.webp" '
        f'alt="{E_(cfg["ten"])}, {E_(c).lower()} — ảnh render Blender" width="800" height="450" loading="lazy" decoding="async">'
        f'<span>{E_(c)}</span></a>' for k, c in MAU["goc_anh"])
    mau_js = {"son": [{k: m[k] for k in ("k", "hex", "ten", "goc") if k in m} for m in MAU["son"]],
              "xi": [{k: m[k] for k in ("k", "ten", "c", "r")} for m in MAU["xi"]], "goc_anh": [g for g, _ in MAU["goc_anh"]]}
    bar = "".join([
        _nut("home", "Trang chủ", "Về góc nhìn ban đầu (H)"),
        _nut("fit", "Vừa khung", "Thu phóng vừa khung (F)"),
        _nut("proj", "Trực giao", "Chuyển phối cảnh / trực giao", "false"),
        '<span class="sep"></span>',
        '<label class="x3d-lbl" for="x3d-kieu">Hiển thị</label><select id="x3d-kieu" class="x3d-sel x3d-style">'
        '<option value="real">Thực tế</option><option value="edges">Tô bóng + cạnh</option><option value="hidden">Nét khuất</option>'
        '<option value="wire">Khung dây</option><option value="xray">X-quang</option></select>',
        '<span class="sep"></span>',
        _nut("cut", "Mặt cắt", "Cắt mô hình theo trục X, Y, Z", "false"),
        _nut("exp", "Tách rời", "Tách các cụm ra xa nhau", "false"),
        _nut("meas", "Đo", "Đo khoảng cách giữa hai điểm (M)", "false"),
        '<span class="sep"></span>',
        _nut("spin", "Tự xoay", "Xoay tròn tự động", "false"),
        _nut("shot", "Chụp ảnh", "Lưu ảnh khung nhìn hiện tại (PNG)"),
        _nut("full", "Toàn màn hình", "Xem toàn màn hình", "false"),
    ])
    return f'''<section class="sec dk bg-c x3d-sec" id="xem-3d"><div class="wrap">
<div class="x3d-head"><div><p class="eyebrow">Mô hình 3D tương tác</p><h2 class="h-l">Xem {E_(cfg["ten"])} như trên bàn kỹ sư.</h2></div>
<p class="lead">Xoay, phóng to để xem máy từ mọi phía — thân sơn đen nhám, trống và khay làm nguội inox. Mô hình dựng từ bản thiết kế cơ khí, vật liệu và ánh sáng dựng trong Blender.</p></div>
<div class="x3d" tabindex="0" aria-label="Trình xem 3D {E_(cfg["ten"])}" data-name="{E_(cfg["ten"])}" data-base="{p}" data-files='{E_(_json.dumps(ds, ensure_ascii=False))}' data-mau='{E_(_json.dumps(mau_js, ensure_ascii=False))}'>
<div class="x3d-bar" role="toolbar" aria-label="Công cụ xem 3D">{bar}</div>
<div class="x3d-sub x3d-mau">{mau}</div>
<div class="x3d-sub x3d-cut" hidden><b>Mặt cắt</b><span class="x3d-seg" role="group" aria-label="Trục cắt">
<button type="button" data-ax="x" aria-pressed="true">X</button><button type="button" data-ax="y" aria-pressed="false">Y</button><button type="button" data-ax="z" aria-pressed="false">Z</button></span>
<input type="range" min="0" max="1000" value="500" aria-label="Vị trí mặt cắt"><button type="button" class="x3d-b" data-a="flip">Đảo phía</button></div>
<div class="x3d-sub x3d-exp" hidden><b>Tách rời</b><input type="range" min="0" max="100" value="0" aria-label="Mức tách rời các cụm"></div>
<div class="x3d-body">
<div class="x3d-vp"><img class="x3d-poster" src="{p}home_1920.webp" alt="{E_(cfg["ten"])} — ảnh dựng 3D" width="1920" height="1080" decoding="async" loading="lazy">
<div class="x3d-cv"></div>
<div class="x3d-cube"><button type="button" class="home" data-a="home" aria-label="Về góc nhìn ban đầu">{_ic("home")}</button></div>
<div class="x3d-loadbox"><p class="x3d-msg">Mô hình 3D · {tong:.1f} MB</p><div class="x3d-prog"><i></i></div><button type="button" class="x3d-go">Tải mô hình 3D</button></div>
<div class="x3d-tip" hidden></div><div class="x3d-meas" hidden></div></div>
</div>
<div class="x3d-foot"><span class="x3d-status" aria-live="polite"></span><span class="x3d-help">Kéo trái / chuột giữa: xoay · <kbd>Shift</kbd> + chuột giữa / kéo phải: dời · cuộn: phóng to · nhấp đúp: lấy tâm xoay · <kbd>F</kbd> vừa khung · <kbd>H</kbd> trang chủ · <kbd>M</kbd> đo</span></div>
</div>
<div class="x3d-shots">{shots}</div>
<p class="x3d-shots-ten" aria-live="polite"></p>
<p class="x3d-note">Mô hình và ảnh dựng minh hoạ {E_(cfg["ten"])} bản một tủ điện; cấu hình, màu sơn và kích thước thực tế theo hợp đồng.</p>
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
    for f in ("xem3d.js", "xem3d.css"):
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
        h = h.replace("</body>", f'<script defer src="xem3d.js?v={v["xem3d.js"]}"></script></body>', 1)
        trang.write_text(h, encoding="utf-8")
        print(f"[may3d] {slug}: {len(kt)} cum, {sum(kt.values()) / 1e6:.2f} MB")