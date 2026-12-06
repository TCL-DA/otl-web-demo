# dich.py — web 6 THỨ TIẾNG (Claude 06/12/2026, Thành: "web phải có đủ 6 thứ tiếng" → chốt vi, en, fr, pt như otlpro.com
# + es, ar). Chạy CUỐI build (exec cuối chuan.py), sau khi 38 trang tiếng Việt đã chuẩn hoá xong.
#  - Gom mọi chuỗi tiếng Việt (chữ hiển thị, alt/title/aria-label/placeholder/data-alt, mô tả SEO, dữ liệu so sánh trong
#    <script>, chuỗi trong JS) → i18n/chuoi_vi.json. Bản dịch lấy từ bộ nhớ i18n/<lang>.json (dịch máy NLLB-200 3.3B chạy
#    TRÊN MÁY bằng dich_may.py — nội dung không gửi ra ngoài) + i18n/sua_tay.json (thuật ngữ / menu dịch tay, thắng dịch máy).
#  - Dựng apple/<lang>/<trang>.html: đường dẫn tài nguyên thêm "../", lang + dir (ar = rtl), canonical / og / hreflang theo
#    tiếng, nút chọn ngôn ngữ ở thanh trên + menu điện thoại, từ điển cho chữ JS sinh ra lúc chạy (MutationObserver).
import html as _hh
import json as _jj
import re as _rr

NGU = [("vi", "Tiếng Việt", "vi_VN"), ("en", "English", "en_US"), ("fr", "Français", "fr_FR"),
       ("pt", "Português", "pt_PT"), ("es", "Español", "es_ES"), ("ar", "العربية", "ar_AE")]
I18N = HERE / "i18n"
VN = _rr.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", _rr.I)
THUOC_TINH = ("alt", "title", "aria-label", "placeholder", "data-alt", "data-label", "label")
META_DICH = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
TACH = _rr.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)", _rr.S | _rr.I)


def _can_dich(s):
    return bool(s and VN.search(s))


def _gom_the(tag, ra):
    for a in THUOC_TINH:
        for m in _rr.finditer(r'\s' + _rr.escape(a) + r'="([^"]*)"', tag):
            v = _hh.unescape(m.group(1))
            if _can_dich(v):
                ra.add(v.strip())
    if tag.lower().startswith("<meta"):
        n = _rr.search(r'(?:name|property)="([^"]+)"', tag)
        c = _rr.search(r'content="([^"]*)"', tag)
        if n and c and n.group(1) in META_DICH and _can_dich(_hh.unescape(c.group(1))):
            ra.add(_hh.unescape(c.group(1)).strip())


def _gom_json(o, ra):
    if isinstance(o, str):
        if "<" in o:                 # mảnh HTML trong dữ liệu (vd ảnh) → gom thuộc tính
            for t in _rr.findall(r"<[^>]+>", o):
                _gom_the(t, ra)
            for t in _rr.split(r"<[^>]+>", o):
                if _can_dich(t.strip()):
                    ra.add(_hh.unescape(t.strip()))
        elif _can_dich(o):
            ra.add(o.strip())
    elif isinstance(o, dict):
        for v in o.values():
            _gom_json(v, ra)
    elif isinstance(o, list):
        for v in o:
            _gom_json(v, ra)


DU_LIEU_JS = _rr.compile(r"(window\.(?:CMP|FINDER|DATA|SPECS)\s*=\s*)(\{.*?\}|\[.*?\])(;?\s*</script>)", _rr.S)
CHUOI_JS = _rr.compile(r"""(['"`])((?:(?!\1)[^\\\n]|\\.){2,200}?)\1""")


CHUOI_JS_SET = set()


def gom_chuoi(trang, tep_js):
    ra = set()
    for f in trang:
        h = f.read_text(encoding="utf-8")
        for m in DU_LIEU_JS.finditer(h):
            try:
                _gom_json(_jj.loads(m.group(2)), ra)
            except Exception:
                pass
        for p in TACH.split(h):
            if not p:
                continue
            if p.startswith("<"):
                if p[:7].lower() not in ("<script", "<style ", "<style>") and not p.startswith("<!--"):
                    _gom_the(p, ra)
                continue
            t = _hh.unescape(p).strip()
            if _can_dich(t):
                ra.add(t)
    for f in tep_js:
        for m in CHUOI_JS.finditer(f.read_text(encoding="utf-8")):
            s = m.group(2)
            if _can_dich(s) and "${" not in s and "<" not in s:
                ra.add(s.strip()); CHUOI_JS_SET.add(s.strip())
    return sorted(ra)


def _dich_chuoi(s, tu):
    if not _can_dich(s):
        return s
    k = s.strip()
    v = tu.get(k)
    if v is None:
        return s
    i = s.find(k)
    return s[:i] + v + s[i + len(k):]


def _dich_the(tag, tu):
    def tt(m):
        v = _hh.unescape(m.group(2))
        return f' {m.group(1)}="{_hh.escape(_dich_chuoi(v, tu), quote=True)}"'
    tag = _rr.sub(r'\s(' + "|".join(_rr.escape(a) for a in THUOC_TINH) + r')="([^"]*)"', tt, tag)
    if tag.lower().startswith("<meta"):
        n = _rr.search(r'(?:name|property)="([^"]+)"', tag)
        if n and n.group(1) in META_DICH:
            tag = _rr.sub(r'content="([^"]*)"', lambda m: f'content="{_hh.escape(_dich_chuoi(_hh.unescape(m.group(1)), tu), quote=True)}"', tag)
    return tag


def _dich_json(o, tu):
    if isinstance(o, str):
        if "<" in o:
            return "".join(_dich_the(p, tu) if p.startswith("<") else _hh.escape(_dich_chuoi(_hh.unescape(p), tu), quote=False)
                           for p in _rr.split(r"(<[^>]+>)", o) if p)
        return _dich_chuoi(o, tu)
    if isinstance(o, dict):
        return {k: _dich_json(v, tu) for k, v in o.items()}
    if isinstance(o, list):
        return [_dich_json(v, tu) for v in o]
    return o


TAI_NGUYEN = _rr.compile(r'(\s(?:src|href|data-base|data-bin|data-glb|poster|data-src|srcset)=")(?!https?:|//|#|mailto:|tel:|data:|javascript:|\.\./)([^"]+)"')


def _duong_dan(h):
    """Trang nằm trong apple/<lang>/: tài nguyên + trang ngoài apple/ thêm ../; liên kết .html cùng tiếng giữ nguyên."""
    def sua(m):
        v = m.group(2)
        if m.group(1).strip().startswith("srcset"):
            return m.group(1) + ", ".join(("../" + x.strip() if not x.strip().startswith(("http", "/", "../")) else x.strip())
                                          for x in v.split(",")) + '"'
        dau = v.split("?")[0].split("#")[0]
        if dau.endswith(".html") and "/" not in dau:
            return m.group(0)                                  # trang cùng tiếng
        return m.group(1) + "../" + v + '"'
    h = TAI_NGUYEN.sub(sua, h)
    h = h.replace('href="../index.html"', 'href="../../index.html"').replace('href="../../../index.html"', 'href="../../index.html"')
    h = _rr.sub(r'url\((["\']?)(?!https?:|data:|\.\./|/)(img/|3d/)', r'url(\1../\2', h)
    h = _rr.sub(r'(["\'])(img|3d)/', r'\1../\2/', h)                     # đường dẫn trong dữ liệu JSON / IMGS
    h = h.replace('\\"img/', '\\"../img/').replace('\\"3d/', '\\"../3d/')
    h = h.replace('"../../img/', '"../img/').replace('"../../3d/', '"../3d/')
    return h


CHON_NGU_CSS = """.skip:not(:focus){pointer-events:none}[dir=rtl] .skip{left:auto;right:16px}
@media (min-width:835px) and (max-width:1180px){html:not([lang=vi]) .gnav .cta{display:none}}
.lang-c{position:relative;margin-inline-start:8px}.lang-c>button{min-height:32px;min-width:44px;padding:0 10px;border:1px solid currentColor;border-radius:999px;background:none;color:inherit;font:600 12px/1 Inter,system-ui,sans-serif;cursor:pointer}
.lang-c>button:focus-visible{outline:2px solid #0071e3;outline-offset:2px}
.lang-c ul{position:absolute;inset-inline-end:0;top:calc(100% + 8px);margin:0;padding:6px;list-style:none;background:var(--white,#fff);color:var(--ink,#1d1d1f);border:1px solid var(--line,#d2d2d7);border-radius:12px;min-width:160px;z-index:200}
.lang-c ul[hidden]{display:none}.lang-c a{display:block;padding:8px 12px;border-radius:8px;color:inherit;text-decoration:none;font-size:14px}.lang-c a:hover,.lang-c a[aria-current]{background:var(--canvas,#f5f5f7)}
.mnav .lang-m{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:14px}.mnav .lang-m a{font-size:15px;min-height:24px}
[dir=rtl] body{text-align:right}[dir=rtl] .x3d-ten{text-align:left}
html[lang=ar] body{font-family:"Segoe UI","Noto Sans Arabic",Tahoma,Inter,system-ui,sans-serif}"""

CHON_NGU_JS = """(function(){document.addEventListener('click',function(e){var b=e.target.closest('.lang-c>button');var all=document.querySelectorAll('.lang-c ul');
if(b){var u=b.nextElementSibling;var mo=u.hidden;all.forEach(function(x){x.hidden=true;x.previousElementSibling.setAttribute('aria-expanded','false')});u.hidden=!mo;b.setAttribute('aria-expanded',String(mo));return}
if(!e.target.closest('.lang-c'))all.forEach(function(x){x.hidden=true;x.previousElementSibling.setAttribute('aria-expanded','false')})});
document.addEventListener('keydown',function(e){if(e.key==='Escape')document.querySelectorAll('.lang-c ul').forEach(function(x){if(!x.hidden){x.hidden=true;x.previousElementSibling.setAttribute('aria-expanded','false');x.previousElementSibling.focus()}})})})();"""

# chữ do JS sinh lúc chạy: thay đúng chuỗi (số trong chuỗi được giữ nguyên)
TU_DIEN_RT = r"""(function(){var D=%D%;if(!D)return;var S=/\d+(?:[.,]\d+)?/g;
function t(s){if(!s||!/[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i.test(s))return null;var k=s.trim();if(D[k])return s.replace(k,D[k]);
var so=k.match(S)||[];var m=D[k.replace(S,'{n}')];if(!m)return null;var i=0;return s.replace(k,m.replace(/\{n\}/g,function(){return so[i++]||''}))}
function q(n){if(n.nodeType===3){var v=t(n.nodeValue);if(v!==null&&v!==n.nodeValue)n.nodeValue=v;return}if(n.nodeType!==1||/^(SCRIPT|STYLE)$/.test(n.tagName))return;
['aria-label','title','placeholder','alt'].forEach(function(a){var x=n.getAttribute&&n.getAttribute(a);if(x){var v=t(x);if(v!==null&&v!==x)n.setAttribute(a,v)}});for(var c=n.firstChild;c;c=c.nextSibling)q(c)}
new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='characterData')q(m.target);else if(m.type==='attributes')q(m.target);else m.addedNodes.forEach(q)})}).observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['aria-label','title','placeholder']});
document.addEventListener('DOMContentLoaded',function(){q(document.body)})})();"""


def _chon_ngu(ma, ten_tep, sau_thu_muc):
    """Nút chọn ngôn ngữ (thanh trên) + danh sách cho menu điện thoại."""
    def url(m):
        if m == ma:
            return ten_tep
        if ma == "vi":
            return f"{m}/{ten_tep}"
        return ("../" + ten_tep) if m == "vi" else f"../{m}/{ten_tep}"
    AC = ' aria-current="true"'
    li = "".join(f'<li><a href="{url(m)}" hreflang="{m}" lang="{m}"{AC if m == ma else ""}>{t}</a></li>' for m, t, _ in NGU)
    nut = (f'<div class="lang-c"><button type="button" aria-expanded="false" aria-haspopup="true" aria-label="Ngôn ngữ · Language">'
           f'{ma.upper()}</button><ul hidden>{li}</ul></div>')
    mo = '<div class="lang-m" aria-label="Ngôn ngữ · Language">' + "".join(
        f'<a href="{url(m)}" hreflang="{m}" lang="{m}"{AC if m == ma else ""}>{t}</a>' for m, t, _ in NGU) + "</div>"
    return nut, mo


def _gan_chon_ngu(h, ma, ten_tep):
    nut, mo = _chon_ngu(ma, ten_tep, ma != "vi")
    h = _rr.sub(r'(<button class="theme" type="button" data-theme-toggle)', nut + r"\1", h, count=1)
    h = _rr.sub(r'(<button class="theme-t" type="button" data-theme-toggle>)', mo + r"\1", h, count=1)
    return h


def _hreflang(ten_tep):
    ra = "".join(f'<link rel="alternate" hreflang="{m}" href="{WEB}{"" if m == "vi" else m + "/"}{ten_tep}">' for m, _, _ in NGU)
    return ra + f'<link rel="alternate" hreflang="x-default" href="{WEB}en/{ten_tep}">'


_main_chuan_xong = main


def main():
    _main_chuan_xong()
    I18N.mkdir(exist_ok=True)
    trang = sorted(OUT.glob("*.html"))
    tep_js = [OUT / x for x in ("site.js", "xem3d.js", "mau3d.js") if (OUT / x).exists()]
    chuoi = gom_chuoi(trang, tep_js)
    (I18N / "chuoi_vi.json").write_text(_jj.dumps(chuoi, ensure_ascii=False, indent=0), encoding="utf-8")
    sua_tay = _jj.loads((I18N / "sua_tay.json").read_text(encoding="utf-8")) if (I18N / "sua_tay.json").exists() else {}
    thong_ke = {}
    # trang tiếng Việt: nút chọn ngôn ngữ + hreflang
    for f in trang:
        h = f.read_text(encoding="utf-8")
        h = _gan_chon_ngu(h, "vi", f.name)
        h = h.replace("</title>", "</title>" + _hreflang(f.name) + f"<style>{CHON_NGU_CSS}</style><script>{CHON_NGU_JS}</script>", 1)
        f.write_text(h, encoding="utf-8")
    for ma, ten, loc in NGU[1:]:
        tu = {}
        p = I18N / f"{ma}.json"
        if p.exists():
            tu.update(_jj.loads(p.read_text(encoding="utf-8")))
        tu.update({k: v[ma] for k, v in sua_tay.items() if isinstance(v, dict) and v.get(ma)})
        for s in chuoi:                       # luật mẫu (mã màu, "Ảnh N", "kg/mẻ"...) — thắng dịch máy
            for mau, dt in sua_tay.get("__mau__", []):
                mm = _rr.fullmatch(mau, s)
                if mm and dt.get(ma):
                    tu[s] = mm.expand(dt[ma]); break
        thieu = [s for s in chuoi if s not in tu]
        thong_ke[ma] = (len(chuoi) - len(thieu), len(chuoi))
        thu = OUT / ma
        thu.mkdir(exist_ok=True)
        # từ điển chạy (chuỗi JS + mẫu có số)
        rt = {}
        for s in chuoi:
            if s in tu and s in CHUOI_JS_SET:          # chỉ chữ do JS sinh (chữ trong HTML đã dịch sẵn) -> HTML nhẹ
                rt[s] = tu[s]
                k2 = _rr.sub(r"\d+(?:[.,]\d+)?", "{n}", s)
                if k2 != s:
                    rt[k2] = _rr.sub(r"\d+(?:[.,]\d+)?", "{n}", tu[s])
        for k_, v_ in sua_tay.items():           # mẫu có số do JS ghép lúc chạy (vd "{n} cụm · {n} tam giác")
            if "{n}" in k_ and isinstance(v_, dict) and v_.get(ma):
                rt[k_] = v_[ma]
        rt_js = TU_DIEN_RT.replace("%D%", _jj.dumps(rt, ensure_ascii=False).replace("</", "<\\/"))
        for f in trang:
            h = f.read_text(encoding="utf-8")
            # dữ liệu JSON trong <script>
            def dl(m):
                try:
                    o = _dich_json(_jj.loads(m.group(2)), tu)
                    return m.group(1) + _jj.dumps(o, ensure_ascii=False).replace("</", "<\\/") + m.group(3)
                except Exception:
                    return m.group(0)
            h = DU_LIEU_JS.sub(dl, h)
            ra = []
            for part in TACH.split(h):
                if not part:
                    continue
                if part.startswith("<"):
                    ra.append(part if part[:7].lower() in ("<script", "<style ", "<style>") or part.startswith("<!--") else _dich_the(part, tu))
                else:
                    ra.append(_hh.escape(_dich_chuoi(_hh.unescape(part), tu), quote=False) if _can_dich(part) else part)
            h = "".join(ra)
            # JSON-LD: tên / mô tả theo tiêu đề / mô tả đã dịch
            tit = _rr.search(r"<title>(.*?)</title>", h)
            de = _rr.search(r'<meta name="description" content="([^"]*)"', h)
            def ld(m):
                try:
                    arr = _jj.loads(m.group(1))
                    for x in arr if isinstance(arr, list) else [arr]:
                        if x.get("@type") in ("WebPage", "Product") and tit:
                            x["name"] = _hh.unescape(tit.group(1)).split(" — ")[0] if x["@type"] == "Product" else _hh.unescape(tit.group(1))
                            if de:
                                x["description"] = _hh.unescape(de.group(1))
                        if x.get("@type") == "WebPage":
                            x["inLanguage"] = ma
                            x["url"] = f"{WEB}{ma}/{f.name}"
                    return '<script type="application/ld+json">' + _jj.dumps(arr, ensure_ascii=False).replace("</", "<\\/") + "</script>"
                except Exception:
                    return m.group(0)
            h = _rr.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, h, flags=_rr.S)
            h = _rr.sub(r'<html lang="vi"[^>]*>', f'<html lang="{ma}"' + (' dir="rtl"' if ma == "ar" else "") + ">", h, count=1)
            h = h.replace(f'href="{WEB}{f.name}"', f'href="{WEB}{ma}/{f.name}"').replace(f'content="{WEB}{f.name}"', f'content="{WEB}{ma}/{f.name}"')
            h = h.replace('content="vi_VN"', f'content="{loc}"')
            def mo_ta(m):                              # mô tả sau dịch giữ 70–170 ký tự (cắt ở ranh giới từ)
                v = _hh.unescape(m.group(2))
                if len(v) < 72:
                    v = v.rstrip(" .") + " — OTL Roaster · " + tu.get("Chế tạo tại Việt Nam", "Made in Vietnam") + "."
                if len(v) > 168:
                    v = v[:166].rsplit(" ", 1)[0].rstrip(" ,;:–-") + "…"
                return m.group(1) + _hh.escape(v, quote=True) + '"'
            h = _rr.sub(r'(<meta (?:name="description"|property="og:description") content=")([^"]*)"', mo_ta, h)
            h = _rr.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">', "", h)
            h = _rr.sub(r'<div class="lang-c">.*?</ul></div>', "", h, count=1, flags=_rr.S)
            h = _rr.sub(r'<div class="lang-m".*?</div>', "", h, count=1, flags=_rr.S)
            h = _duong_dan(h)
            h = _gan_chon_ngu(h, ma, f.name)
            h = h.replace("</title>", "</title>" + _hreflang(f.name) + f"<script>{rt_js}</script>", 1)
            (thu / f.name).write_text(h, encoding="utf-8")
    # sitemap: thêm mọi bản ngôn ngữ
    sm = goc_sm = OUT.parent / "sitemap.xml"
    if sm.exists():
        x = sm.read_text(encoding="utf-8")
        them = "".join(f"<url><loc>{WEB}{m}/{f.name}</loc></url>\n" for m, _, _ in NGU[1:] for f in trang)
        sm.write_text(x.replace("</urlset>", them + "</urlset>"), encoding="utf-8")
    print("[dich] " + " ".join(f"{m}:{a}/{b}" for m, (a, b) in thong_ke.items()) + f" | {len(chuoi)} chuoi, {len(trang)} trang x 6 tieng")
