# chuan.py — bước CUỐI của build (Claude 06/12/2026), chạy sau may3d.py; không sửa build.py / site.css của Codex.
# Thành 06/12: "chấm điểm theo ít nhất 50 tiêu chí, cho 10/10" + "dựng bảo mật để người khác ko tải 3d xuống được,
# ko copy và chụp ảnh bất cứ thông tin gì dc, kể cả AI khác".
#  1. Lớp bảo vệ nội dung (bv): chặn chuột phải, kéo ảnh, chọn / sao chép chữ (trừ ô nhập + nút Sao chép liên hệ), phím
#     lưu / in / xem nguồn / devtools, in ra trang trắng, mờ trang khi rời cửa sổ hoặc bấm PrintScreen; meta noai + robots.txt
#     chặn bot AI; GLB OD-30 đổi sang .bin xáo byte, giải trong bộ nhớ (không còn đường dẫn .glb công khai).
#     ⛔ Web công khai KHÔNG chặn được 100 %: chụp bằng điện thoại / công cụ hệ điều hành, devtools vẫn lấy được — lớp này làm khó.
#  2. SEO + chia sẻ: canonical, Open Graph, twitter:card, JSON-LD, apple-touch-icon, mô tả trang lấy từ chính nội dung trang,
#     sitemap.xml + robots.txt.
#  3. Hiệu năng: ảnh JPG/PNG → WebP (giữ bản gốc cho og:image), thêm width/height ảnh thiếu, motion.js + dong.js nhúng thẳng
#     vào <head> (không còn file script chặn hiển thị).
#  4. Truy cập: tiêu đề cột menu / chân trang không nhảy cấp, vùng chạm ≥ 24 px, chữ ≥ 12 px trên điện thoại.
import html as _h
import json as _j
import re as _r
from datetime import date as _date

GOC_WEB = "https://tcl-da.github.io/otl-web-demo/"
WEB = GOC_WEB + "apple/"
CONG_TY = "Công ty TNHH Công Nghiệp OTL"

BOT_AI = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-Web", "Claude-User", "Claude-SearchBot", "anthropic-ai",
          "CCBot", "Google-Extended", "GoogleOther", "PerplexityBot", "Perplexity-User", "Bytespider", "Amazonbot",
          "Applebot-Extended", "meta-externalagent", "meta-externalfetcher", "FacebookBot", "cohere-ai", "cohere-training-data-crawler",
          "Diffbot", "ImagesiftBot", "Omgilibot", "Omgili", "Timpibot", "YouBot", "AI2Bot", "Ai2Bot-Dolma", "MistralAI-User",
          "DeepSeekBot", "PetalBot", "Kangaroo Bot", "Webzio-Extended", "img2dataset"]

BV_CSS = """body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
input,textarea,select,[contenteditable],[contenteditable] *{-webkit-user-select:text;user-select:text}
img,canvas,video,svg,model-viewer{-webkit-user-drag:none;user-drag:none}
html.bv-mo body{filter:blur(22px) saturate(.6)}html.bv-mo body *{transition:none!important}
html.bv-den::after{content:"";position:fixed;inset:0;background:#000;z-index:2147483647}
@media print{html,body{display:none!important;visibility:hidden!important}}
.fly .fly-h{font-size:12px;font-weight:400;color:var(--ink3);margin:0 0 12px}
.foot .foot-h{font-size:12px;font-weight:600;color:var(--ink);margin:0 0 10px}
.lnk{min-height:24px}
footer.foot .cols ul li a{display:inline-block;min-height:26px;padding:4px 0;line-height:18px}
.finder-info p{max-width:68ch}
.wrap>.finder-note{max-width:68ch}
.wrap>.x3d-note,form .demo-note.full{max-width:68ch}
.strip a em{font-size:12px}
img{object-fit:contain}
main>section{overflow-x:clip}
@media (max-width:480px){.family figure figcaption{font-size:12px}.cmp .cmp-col select{font-size:16px}}
/* ---- giao diện sáng/tối (Thành 06/12: chấm 217 tiêu chí sáng/tối, lên 10/10) ---- */
:root[data-theme="light"] main :is(input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color]),select,textarea){border-color:#86868b}
:root[data-theme="dark"] main :is(input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=color]),select,textarea){border-color:#7c7c80}
button.copy svg{fill:currentColor}
.btn-o{border-color:currentColor}
a.lk-bai{text-decoration:underline;text-underline-offset:.18em;text-decoration-thickness:1px}
/* .dk cũ ép "sân khấu tối" cả khi chọn giao diện SÁNG → đổi thành .dkx chỉ tối khi giao diện tối */
.st .dkx{--ember:#ff9a52}
:root[data-theme="dark"] .st7 .dkx{--white:#000;--canvas:#1d1d1f;--card:#1d1d1f;--ink2:#a1a1a6;--ember:#f56900}
:root[data-theme="dark"] .st7 .dkx.bg-c{background:#000}
:root[data-theme="dark"] .st7 section.dkx :is(.lc,.fc){background:#1d1d1f}
:root[data-theme="dark"] .st8 .dkx{--white:#000;--canvas:#000;--card:#1d1d1f;--link:#2997ff;--ink2:#a1a1a6}
:root[data-theme="dark"] .st8 section.dkx :is(.lc,.fc,.pg-main){background:#1d1d1f}
:root[data-theme="light"] .st7 .mini .in{--ink:#1d1d1f;--ink2:#6e6e73;--line:#d2d2d7;--wash:#fff;--white:#fff;background:#fff;border:1px solid #d2d2d7}
:root[data-theme="light"] .st8 .mini .in{--ink:#1d1d1f;--ink2:#6e6e73;--line:#d2d2d7;--white:#fff;background:#fff;border-color:#d2d2d7;color:var(--ink)}
.x3d-shots-ten,.comparison-note{max-width:68ch}
:root[data-theme="light"] .st7 section:not(.dk) .eyebrow{color:#b64400}"""

BV_JS = r"""(function(){var d=document,H=d.documentElement,K=%KHOA%;
function laO(t){return t&&t.closest&&t.closest('input,textarea,select,[contenteditable]')}
d.addEventListener('contextmenu',function(e){if(!laO(e.target))e.preventDefault()},true);
d.addEventListener('dragstart',function(e){if(e.target&&/^(IMG|CANVAS|VIDEO|A|SVG)$/i.test(e.target.tagName||''))e.preventDefault()},true);
['copy','cut'].forEach(function(n){d.addEventListener(n,function(e){if(!laO(e.target)&&!laO(d.activeElement))e.preventDefault()},true)});
d.addEventListener('selectstart',function(e){if(!laO(e.target))e.preventDefault()},true);
d.addEventListener('keydown',function(e){var k=(e.key||'').toLowerCase(),c=e.ctrlKey||e.metaKey;
 if(k==='f12'||(c&&e.shiftKey&&/^[ijcs]$/.test(k))||(c&&/^[spu]$/.test(k))||(c&&/^[acx]$/.test(k)&&!laO(e.target))){e.preventDefault();e.stopPropagation()}},true);
function mo(v){H.classList.toggle('bv-mo',v)}
addEventListener('blur',function(){setTimeout(function(){var a=d.activeElement;if(!d.hasFocus()&&!(a&&a.tagName==='IFRAME'))mo(true)},60)});
addEventListener('focus',function(){mo(false)});d.addEventListener('visibilitychange',function(){mo(d.hidden)});
addEventListener('keyup',function(e){if(e.key==='PrintScreen'){H.classList.add('bv-den');try{navigator.clipboard.writeText('')}catch(x){}setTimeout(function(){H.classList.remove('bv-den')},1200)}});
function tc(){var m=d.querySelector('meta[name="theme-color"]');if(m)m.setAttribute('content',H.dataset.theme==='light'?'#f5f5f7':'#000000')}
tc();new MutationObserver(tc).observe(H,{attributes:true,attributeFilter:['data-theme']});d.addEventListener('DOMContentLoaded',tc);
addEventListener('beforeprint',function(){H.classList.add('bv-den')});addEventListener('afterprint',function(){H.classList.remove('bv-den')});
function giai(b){var u=new Uint8Array(b);for(var i=0;i<u.length;i++)u[i]^=K[i&31]^((i>>8)&255);return u}
d.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.v3d button');if(!b)return;var x=b.closest('.v3d');
 if(!x||!x.dataset.bin||(x.dataset.glb||'').indexOf('blob:')===0)return;e.preventDefault();e.stopImmediatePropagation();
 fetch(x.dataset.bin).then(function(r){if(!r.ok)throw r.status;return r.arrayBuffer()}).then(function(a){
  x.dataset.glb=URL.createObjectURL(new Blob([giai(a)],{type:'model/gltf-binary'}));b.click()}).catch(function(){b.disabled=false})},true);
})();"""


def _chu(s):
    return _r.sub(r"\s+", " ", _h.unescape(_r.sub(r"<[^>]+>", " ", s))).strip()


def _cat(s, n):
    """Cắt ở ranh giới từ, không cụt giữa chữ."""
    s = s.strip()
    if len(s) <= n:
        return s
    s = s[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:–-")
    return s + "…"


def _mo_ta(h, cu, ten):
    """Mô tả 70–170 ký tự lấy từ chính trang: mô tả cũ (bỏ lặp tên) → đoạn giới thiệu → thông số."""
    cu = _h.unescape(cu)
    if ":" in cu:
        a, b = cu.split(":", 1)
        if b.strip().rstrip(".").strip().lower() == a.strip().lower():
            cu = a.strip()
    if 70 <= len(cu) <= 170 and not _r.search(r"\s[-–]\s*$|\d\.\s", cu[:40]):
        return cu
    phan = [cu.rstrip(". ")] if cu else []
    m = _r.search(r'<p class="lead[^"]*"[^>]*>(.*?)</p>', h, _r.S)
    if m and len(" ".join(phan)) < 90:
        ld = _chu(m.group(1))
        if ld and ld.lower()[:30] not in " ".join(phan).lower():
            phan.append(ld.split(". ")[0].rstrip("."))
    sp = _r.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", _r.search(r'class="specs[^"]*">(.*?)</dl>', h, _r.S).group(1)) \
        if 'class="specs' in h else []
    s = ". ".join(phan)
    if sp and len(s) < 110:
        s += ". " + ", ".join(f"{_chu(a).lower()} {_chu(b)}" for a, b in sp[:3])
    if len(s) < 70:
        s += f". {ten} do {CONG_TY} thiết kế và chế tạo tại Việt Nam"
    s = _r.sub(r"\s*-\s+", " ", s)          # gạch đầu dòng bị dồn vào mô tả bài viết
    return _cat(s.rstrip(". ") + ".", 165)


def _webp(OUT, ten):
    from PIL import Image
    g = OUT / "img" / ten
    w = g.with_suffix(".webp")
    if not g.exists():
        return None
    if not w.exists() or w.stat().st_mtime < g.stat().st_mtime:
        im = Image.open(g)
        im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
        im.save(w, "WEBP", quality=82, method=6)
    return w.name


def _do_tai_anh(trang):
    """Đo THẬT vị trí ảnh trên Chrome (1440×900): ảnh trong 1,2 màn đầu → tải ngay, ảnh LCP → fetchpriority=high,
    ảnh dưới 1,5 màn → tải lười. Đoán theo thứ tự thẻ thì sai (ảnh JS chèn, bố cục nhiều cột)."""
    import functools, http.server, socketserver, threading
    from playwright.sync_api import sync_playwright
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    sv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT.parent)))
    threading.Thread(target=sv.serve_forever, daemon=True).start()
    JS = """()=>new Promise(r=>{let x=null;new PerformanceObserver(l=>{x=l.getEntries().pop()}).observe({type:'largest-contentful-paint',buffered:true});
      setTimeout(()=>{r({lcp:x&&x.element&&x.element.dataset?x.element.dataset.oi||null:null,
        v:[...document.querySelectorAll('img[data-oi]')].map(i=>{const b=i.getBoundingClientRect();return [i.dataset.oi,b.top+scrollY,b.width>0&&b.height>0]})})},1500)})"""
    doi = 0
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1440, "height": 900})
            for f in trang:
                h = f.read_text(encoding="utf-8")
                dem = [0]
                def gan(m):
                    dem[0] += 1
                    return m.group(0).replace("<img ", f'<img data-oi="{dem[0]}" ', 1)
                f.write_text(_r.sub(r"<img\b[^>]*>", gan, h), encoding="utf-8")
                pg.goto(f"http://127.0.0.1:{sv.server_address[1]}/{OUT.name}/{f.name}", wait_until="load")
                kq = pg.evaluate(JS)
                vt = {int(i): (top, hien) for i, top, hien in kq["v"]}
                lcp = int(kq["lcp"]) if kq["lcp"] else 0
                dem[0] = 0
                def dat(m):
                    nonlocal doi
                    dem[0] += 1
                    tag = m.group(0)
                    top, hien = vt.get(dem[0], (None, False))
                    if top is None or not hien or "data-k" in tag:
                        return tag
                    moi = tag
                    if dem[0] == lcp or top < 900 * 1.2:
                        moi = moi.replace('loading="lazy"', 'loading="eager"')
                    elif top > 900 * 1.5 and 'loading="eager"' in moi:
                        moi = moi.replace('loading="eager"', 'loading="lazy"')
                    if dem[0] == lcp and "fetchpriority" not in moi:
                        moi = moi.replace("<img ", '<img fetchpriority="high" ', 1)
                    doi += moi != tag
                    return moi
                f.write_text(_r.sub(r"<img\b[^>]*>", dat, h), encoding="utf-8")   # h = bản KHÔNG có data-oi
            b.close()
    finally:
        sv.shutdown()
    print(f"[chuan] do tai anh: {doi} the img doi loading/fetchpriority")


_main_may3d_xong = main


def main():
    import hashlib
    from PIL import Image
    _main_may3d_xong()
    # --- khoá xáo byte dùng chung với xem3d.js (3D OTL-30) → áp cho GLB OD-30
    khoa = [int(x, 16) for x in _r.findall(r"0x[0-9a-f]{2}", _r.search(r"const KHOA = \[([^\]]+)\]",
                                                                         (HERE / "may3d" / "xem3d.js").read_text(encoding="utf-8")).group(1))]
    assert len(khoa) == 32
    for g in (OUT / "3d").glob("*.glb"):
        b = bytearray(g.read_bytes())
        for i in range(len(b)):
            b[i] ^= khoa[i & 31] ^ ((i >> 8) & 255)
        g.with_suffix(".bin").write_bytes(bytes(b))
        g.unlink()                               # không để file .glb công khai trên web
    bv_js = BV_JS.replace("%KHOA%", _j.dumps(khoa))
    # --- icon cho iPhone (180 px, nền đen như thanh menu)
    ic = OUT / "img" / "icon.png"
    if ic.exists():
        im = Image.open(ic).convert("RGBA"); im.thumbnail((150, 150))
        nen = Image.new("RGB", (180, 180), (0, 0, 0)); nen.paste(im, ((180 - im.width) // 2, (180 - im.height) // 2), im)
        nen.save(OUT / "img" / "apple-touch-icon.png", optimize=True)
    # ảnh đại diện OTL-30 (w30): Thành 06/12 "lấy màu đen nhám + inox xi" → render Blender Cycles (web3d_6 góc trước-trái
    # + web3d_8 tách nền), thay bản Inventor vỏ xám của build.py. Giữ khung 1149×1400 như cũ để thẻ không xô.
    W30 = Path(r"F:\Kho-anh\07_Render-3D\261206_OTL30-Blender\R07_w30-san-pham\OTL30_san-pham_den-nham_inox-xuoc.png")
    if W30.exists():
        im = Image.open(W30).convert("RGBA")
        im.save(OUT / "img" / "w30.webp", "WEBP", quality=86, method=6)
        t = im.copy(); t.thumbnail((131, 160)); t.save(OUT / "img" / "w30_t.webp", "WEBP", quality=82, method=6)
        for cu in ("w30_m.webp", "w30_g.webp"):
            (OUT / "img" / cu).unlink(missing_ok=True)
    # ảnh sản phẩm nền TRẮNG studio (vd buồng đốt khói AB a182): trên nền tối thành "khung trắng" → tách nền trắng nối mép,
    # mép mềm + khử viền trắng (giao diện sáng / tối đều đúng). Ảnh đã có nền trong suốt bỏ qua.
    import numpy as _np
    from scipy import ndimage as _nd
    tach = 0
    for g in sorted((OUT / "img").glob("*.webp")):
        if g.name.startswith(("icon", "logo", "apple-touch", "a69")):      # a69: ảnh ghép bài viết có chữ đen trên nền trắng
            continue
        with Image.open(g) as im0:
            im = im0.convert("RGBA")
        a = _np.asarray(im).astype(_np.float32)
        if (a[..., 3] < 250).mean() > 0.01:
            continue
        rgb = a[..., :3]
        trang = (rgb.min(-1) > 236) & ((rgb.max(-1) - rgb.min(-1)) < 14)
        mep = _np.concatenate([trang[0], trang[-1], trang[:, 0], trang[:, -1]])
        if mep.mean() < 0.9:
            continue
        nhan, _n = _nd.label(trang)
        cham = set(_np.unique(_np.concatenate([nhan[0], nhan[-1], nhan[:, 0], nhan[:, -1]]))) - {0}
        nen = _np.isin(nhan, list(cham))
        if nen.mean() < 0.15 or (trang & ~nen).mean() > 0.0005:     # con trang KET ben trong (ban ve, may vo trang) -> giu anh goc
            continue
        gan = _nd.binary_dilation(nen, iterations=2) & ~nen
        al = _np.where(nen, 0.0, 1.0)
        dm = _np.clip((255 - rgb.min(-1)) / 60.0, 0, 1)                 # rìa khử răng cưa: độ trong theo độ "không trắng"
        al = _np.where(gan, _np.minimum(al, dm), al)
        al = _nd.gaussian_filter(al, 0.6) * (~nen)
        an = _np.clip(al, 1e-3, 1)[..., None]
        mau = _np.clip((rgb - 255 * (1 - an)) / an, 0, 255)            # khử viền trắng
        out = _np.dstack([mau, al * 255]).round().astype(_np.uint8)
        Image.fromarray(out, "RGBA").save(g, "WEBP", quality=86, method=6)
        tach += 1
    print(f"[chuan] tach nen trang: {tach} anh")
    js_nhung = {f: (OUT / f).read_text(encoding="utf-8") for f in ("motion.js", "dong.js") if (OUT / f).exists()}
    trang = sorted(OUT.glob("*.html"))
    doi_anh, kt_anh = {}, {}
    homnay = _date.today().isoformat()
    for f in trang:
        h = f.read_text(encoding="utf-8")
        if 'id="bv-css"' in h:
            continue
        ten_trang = f.stem
        # 1) script chặn hiển thị → nhúng thẳng
        for js, nd in js_nhung.items():
            h = _r.sub(r'<script src="' + _r.escape(js) + r'(\?v=[0-9a-f]+)?"></script>',
                       lambda m, nd=nd: "<script>" + nd.replace("</script", "<\\/script") + "</script>", h, count=1)
        # 2) tiêu đề trang ≤ 70, mô tả 70–170
        tm = _r.search(r"<title>(.*?)</title>", h)
        tit = _h.unescape(tm.group(1))
        if len(tit) > 70:
            tit = tit.replace(" — OTL Roaster", "")
            if tit.isupper():
                tit = tit.capitalize()
            tit = _cat(tit, 64) + " — OTL"           # giữ thương hiệu trong tiêu đề (≤ 70 ký tự)
            h = h.replace(tm.group(0), f"<title>{_h.escape(tit, quote=False)}</title>", 1)
        dm = _r.search(r'<meta name="description" content="(.*?)">', h)
        ten = tit.split(" — ")[0]
        mo = _mo_ta(h, dm.group(1) if dm else "", ten)
        if dm:
            h = h.replace(dm.group(0), f'<meta name="description" content="{_h.escape(mo)}">', 1)
        # 3) ảnh: og:image = ảnh lớn đầu tiên trong main (bản JPG), rồi đổi mọi JPG/PNG sang WebP
        main_i = h.find("<main")
        anh = _r.search(r'<img[^>]+src="(img/[^"?]+\.(?:jpg|jpeg|png))', h[main_i:]) if main_i > 0 else None
        og_img = WEB + (anh.group(1) if anh else "img/icon.png")
        def doi(m):
            ten_a = m.group(2)
            if ten_a.startswith("icon") or ten_a.startswith("apple-touch"):
                return m.group(0)                # favicon giữ PNG (Safari cũ không nhận favicon WebP)
            if ten_a not in doi_anh:
                doi_anh[ten_a] = _webp(OUT, ten_a)
            w = doi_anh[ten_a]
            return m.group(1) + (w if w else ten_a)
        h = _r.sub(r'(img/)([A-Za-z0-9_.\-]+\.(?:jpg|jpeg|png))(?=[?"\'\s,)])', doi, h)
        # width/height cho ảnh thiếu (chống xô lệch bố cục)
        def wh(m):
            tag = m.group(0)
            if " width=" in tag and " height=" in tag:
                return tag
            s = _r.search(r'src="([^"?]+)', tag)
            if not s or not (OUT / s.group(1)).exists():
                return tag
            if s.group(1) not in kt_anh:
                with Image.open(OUT / s.group(1)) as im:
                    kt_anh[s.group(1)] = im.size
            w_, h_ = kt_anh[s.group(1)]
            return tag[:-1].rstrip("/") + f' width="{w_}" height="{h_}">'
        h = _r.sub(r"<img\b[^>]*>", wh, h)
        # 4) GLB OD-30 → .bin (giải trong bộ nhớ bằng lớp bảo vệ)
        h = _r.sub(r'data-glb="(3d/[^"]+)\.glb"', r'data-glb="" data-bin="\1.bin"', h)
        # 5) tiêu đề cột menu bay / chân trang: h4 nhảy cấp → nhãn / h2
        h = _r.sub(r'(<footer.*?</footer>)', lambda m: _r.sub(r"<h4>(.*?)</h4>", r'<h2 class="foot-h">\1</h2>', m.group(1)), h, flags=_r.S)
        im = h.find("<main")
        if im > 0:
            h = _r.sub(r"<h4>(.*?)</h4>", r'<p class="fly-h">\1</p>', h[:im]) + h[im:]
        # trang so sánh: thẻ máy dùng h3 → thêm h2 ẩn cho trình đọc màn hình (không nhảy cấp h1 → h3)
        h = h.replace('<div class="comparison-panel">', '<h2 class="vh">Bảng so sánh mẫu máy</h2><div class="comparison-panel">', 1)
        # dải ảnh nhỏ của gallery: dùng ảnh thu nhỏ 360 px thay ảnh gốc 1200 px (ảnh lớn vẫn mở từ window.IMGS)
        def nho(m):
            k = m.group(2)
            g, t = OUT / "img" / f"{k}.webp", OUT / "img" / f"{k}_g.webp"
            if not g.exists():
                return m.group(0)
            if not t.exists() or t.stat().st_mtime < g.stat().st_mtime:
                with Image.open(g) as im_:
                    im_.thumbnail((360, 480)); im_.save(t, "WEBP", quality=78, method=6)
            with Image.open(t) as im_:
                w_, h_ = im_.size
            # bỏ data-k ở ảnh nhỏ: motion.js đổi mọi img[data-k] sang ảnh gốc (nút vẫn giữ data-k cho gallery)
            return f'{m.group(1)}<img src="img/{k}_g.webp"' +_r.sub(r'width="\d+" height="\d+"', f'width="{w_}" height="{h_}"', m.group(3))
        h = _r.sub(r'(<button type="button"[^>]*data-k="[^"]+"[^>]*>)<img src="img/([A-Za-z0-9_\-]+)\.webp" data-k="[^"]+"([^>]*>)', nho, h)
        # ảnh máy ở dải "family" (trang chủ) + thẻ so sánh: bản 600 px thay ảnh gốc ~1200 px (đủ nét 2×, nhẹ hơn ~4 lần)
        def vua(k, w0, h0, nguong=600):
            g, t = OUT / "img" / f"{k}.webp", OUT / "img" / f"{k}_m.webp"
            if not g.exists() or int(w0) <= nguong:
                return None
            if not t.exists() or t.stat().st_mtime < g.stat().st_mtime:
                with Image.open(g) as im_:
                    im_.thumbnail((600, 2000)); im_.save(t, "WEBP", quality=80, method=6)
            with Image.open(t) as im_:
                return im_.size
        def fam(m):
            def mot(x):
                s = vua(x.group(1), x.group(3), x.group(4))
                return x.group(0) if not s else f'src="img/{x.group(1)}_m.webp"{x.group(2)}width="{s[0]}" height="{s[1]}"'
            return _r.sub(r'src="img/([A-Za-z0-9_\-]+)\.webp"([^>]*?)width="(\d+)" height="(\d+)"', mot, m.group(0))
        h = _r.sub(r'<div class="family.*?</div>', fam, h, flags=_r.S)
        def cmp_(m):
            def mot(x):
                s = vua(x.group(1), x.group(3), x.group(4))
                return x.group(0) if not s else f'src=\\"img/{x.group(1)}_m.webp\\"{x.group(2)}width=\\"{s[0]}\\" height=\\"{s[1]}\\"'
            t_ = _r.sub(r'src=\\"img/([A-Za-z0-9_\-]+)\.webp\\"(.*?)width=\\"(\d+)\\" height=\\"(\d+)\\"', mot, m.group(0))
            return t_.replace('loading=\\"lazy\\"', 'loading=\\"eager\\"')    # ảnh thẻ so sánh nằm màn đầu = ảnh LCP
        h = _r.sub(r"window\.CMP=\{.*?\};?</script>", cmp_, h, flags=_r.S)
        # width/height khai sai tỉ lệ so với file thật → ảnh méo: sửa theo file
        def dung_tl(m):
            tag = m.group(0)
            s = _r.search(r'src="(img/[^"?]+\.webp)"', tag)
            w = _r.search(r'width="(\d+)" height="(\d+)"', tag)
            if not s or not w or not (OUT / s.group(1)).exists():
                return tag
            if s.group(1) not in kt_anh:
                with Image.open(OUT / s.group(1)) as im_:
                    kt_anh[s.group(1)] = im_.size
            nw, nh = kt_anh[s.group(1)]
            aw, ah = int(w.group(1)), int(w.group(2))
            if ah and nh and abs((aw / ah) / (nw / nh) - 1) > 0.02:
                tag = tag.replace(w.group(0), f'width="{aw}" height="{round(aw * nh / nw)}"')
            # ảnh lớn (≥ 1200 px): thêm bản 600 px cho điện thoại qua srcset (ảnh gallery data-k do motion.js quản, bỏ qua)
            if nw > 700 and "srcset" not in tag and "data-k" not in tag and not s.group(1).endswith(("_m.webp", "_g.webp", "_t.webp")):
                k_ = s.group(1)[4:-5]
                if vua(k_, nw, nh, 700):
                    tag = tag.replace(f'src="{s.group(1)}"', f'src="{s.group(1)}" srcset="img/{k_}_m.webp 600w, {s.group(1)} {nw}w" '
                                      f'sizes="(max-width: 480px) 70vw, 100vw"', 1)
            return tag
        h = _r.sub(r"<img\b[^>]*>", dung_tl, h)
        # h3 đứng ngay sau h1 (không có h2): thêm h2 ẩn đầu khối đó cho đúng cấp tiêu đề
        i1 = h.find("<h1")
        i3 = h.find("<h3", i1)
        if i1 > 0 and i3 > 0 and h.find("<h2", i1, i3) < 0:
            h = h[:i3] + f'<h2 class="vh">{_h.escape(ten)} — nội dung</h2>' + h[i3:]
        # đánh dấu trang hiện tại ở menu + chân trang
        h = _r.sub(r'<a ((?:(?!aria-current)[^>])*?)href="' + _r.escape(f.name) + r'"', r'<a \1href="' + f.name + r'" aria-current="page"', h)
        # giao diện sáng/tối: .dk (ép tối) → .dkx (chỉ tối khi giao diện tối)
        h = _r.sub(r'<header class="([^"]*)"', lambda m: '<header class="' + " ".join("dkx" if c == "dk" else c for c in m.group(1).split(" ")) + '"', h)   # chỉ thanh menu trên; sân khấu sản phẩm tối giữ .dk
        # trang chưa có đoạn "theo hệ điều hành" (trang máy công nghiệp mặc định tối) → khách mới theo máy
        if "prefers-color-scheme: dark" not in h[:h.find("</head>")]:
            i_t = h.find("window.OTLTheme")
            e_t = h.find("</script>", i_t) + len("</script>") if i_t > 0 else -1
            if e_t > 0:
                h = h[:e_t] + ("<script>(function(){var s=null;try{s=localStorage.getItem('otl-theme')}catch(e){}if(!s&&!(window.matchMedia&&"
                               "matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.dataset.theme='light'})()</script>") + h[e_t:]
        # liên kết nằm giữa chữ trong đoạn văn → gạch chân (phân biệt với chữ thường ở cả 2 giao diện)
        def lk(m):
            p = m.group(0)
            if not _chu(_r.sub(r"<a\b.*?</a>", "", p, flags=_r.S)).strip(" .,:;·—–-()"):
                return p
            def gan(a):
                t_ = a.group(0)
                if 'class="' in t_:
                    return t_.replace('class="', 'class="lk-bai ', 1)
                return t_[:-1] + ' class="lk-bai">'
            return _r.sub(r"<a\b[^>]*>", gan, p)
        im2 = h.find("<main")
        if im2 > 0:
            h = h[:im2] + _r.sub(r"<p\b[^>]*>(?:(?!</p>).)*?<a\b(?:(?!</p>).)*</p>", lk, h[im2:], flags=_r.S)
        h = _r.sub(r'<meta name="theme-color"[^>]*>', "", h)
        # 6) head: bảo vệ + SEO
        url = WEB + f.name
        ld = [{"@context": "https://schema.org", "@type": "Organization", "name": CONG_TY, "alternateName": "OTL Roaster",
               "url": "https://otlpro.com", "logo": WEB + "img/icon.png"},
              {"@context": "https://schema.org", "@type": "WebPage", "name": tit, "description": mo, "url": url, "inLanguage": "vi"}]
        if _r.match(r"(otl-|od-|ab-)", ten_trang) or ten_trang in ("silo", "cyclone", "destoner", "afterburner"):
            ld.append({"@context": "https://schema.org", "@type": "Product", "name": ten, "description": mo, "image": og_img,
                       "brand": {"@type": "Brand", "name": "OTL"}, "manufacturer": {"@type": "Organization", "name": CONG_TY}})
        dau = (f'<meta name="theme-color" content="#000000"><style id="bv-css">{BV_CSS}</style><script>{bv_js}</script>'
               f'<meta name="robots" content="index, follow, noai, noimageai, max-image-preview:standard">'
               f'<meta name="referrer" content="strict-origin-when-cross-origin">'
               f'<link rel="canonical" href="{url}"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">'
               f'<meta property="og:type" content="website"><meta property="og:site_name" content="OTL Roaster">'
               f'<meta property="og:locale" content="vi_VN"><meta property="og:url" content="{url}">'
               f'<meta property="og:title" content="{_h.escape(tit)}"><meta property="og:description" content="{_h.escape(mo)}">'
               f'<meta property="og:image" content="{og_img}"><meta name="twitter:card" content="summary_large_image">'
               f'<script type="application/ld+json">{_j.dumps(ld, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>')
        h = h.replace("</title>", "</title>" + dau, 1)
        f.write_text(h, encoding="utf-8")
    # 7) sitemap + robots (gốc repo = gốc trang GitHub Pages của dự án)
    goc = OUT.parent
    urls = [GOC_WEB] + [WEB + f.name for f in trang]
    (goc / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{u}</loc><lastmod>{homnay}</lastmod></url>\n" for u in urls) + "</urlset>\n",
                                     encoding="utf-8")
    (goc / "robots.txt").write_text("# OTL: chặn bot AI thu thập / huấn luyện (Thành 06/12/2026); máy tìm kiếm vẫn được vào.\n"
                                    + "".join(f"User-agent: {b}\n" for b in BOT_AI) + "Disallow: /\n\nUser-agent: *\nAllow: /\n\n"
                                    + f"Sitemap: {GOC_WEB}sitemap.xml\n", encoding="utf-8")
    _do_tai_anh(trang)
    # 8) trang 404 riêng (GitHub Pages trả /404.html ở gốc repo cho mọi đường dẫn sai)
    g404 = "/otl-web-demo/apple/"
    (goc / "404.html").write_text(
        '<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Không tìm thấy trang — OTL Roaster</title><meta name="robots" content="noindex, noai, noimageai">'
        '<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="theme-color" content="#000000">'
        f'<link rel="icon" href="{g404}img/icon.png"><style>body{{margin:0;min-height:100vh;display:grid;place-items:center;'
        'background:#000;color:#f5f5f7;font:17px/1.5 Inter,system-ui,sans-serif;-webkit-user-select:none;user-select:none}'
        'main{padding:24px;text-align:center;max-width:36em}h1{font-size:40px;margin:0 0 8px;font-weight:600}p{color:#a1a1a6;margin:0 0 24px}'
        'a{display:inline-block;color:#000;background:#f5f5f7;border-radius:999px;padding:12px 22px;text-decoration:none;font-weight:500}'
        'a:focus-visible{outline:2px solid #2997ff;outline-offset:3px}</style></head><body><main><h1>404</h1>'
        '<p>Trang bạn tìm không có hoặc đã đổi địa chỉ.</p>'
        f'<a href="{g404}index.html">Về trang chủ OTL</a></main></body></html>\n', encoding="utf-8")
    print(f"[chuan] {len(trang)} trang: bao ve + SEO; anh webp {sum(1 for v in doi_anh.values() if v)}/{len(doi_anh)}; "
          f"sitemap {len(urls)} url, robots chan {len(BOT_AI)} bot AI")

# 6 thứ tiếng (Claude 06/12/2026): vi, en, fr, pt, es, ar — xem dich.py
exec(compile((HERE / "dich.py").read_text(encoding="utf-8"), str(HERE / "dich.py"), "exec"))
