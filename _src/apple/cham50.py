"""Chấm điểm bản demo apple/ theo 56 tiêu chí (Claude 06/12/2026, Thành: "chấm điểm theo ít nhất 50 tiêu chí").
Mỗi trang: điểm = 10 × số tiêu chí đạt / số tiêu chí áp dụng. Điểm web = trung bình 38 trang; 10/10 = mọi tiêu chí đạt.
Gồm toàn bộ phép kiểm của kiem.py (tương tác, tràn, tương phản, kẹt ẩn...) + truy cập, SEO, hiệu năng, nội dung.
Chạy:  python cham50.py            (mọi trang)   |   python cham50.py index otl-30   (vài trang)
Kết quả: cham50_ket_qua.json + bảng tóm tắt in ra màn hình."""
import json, re, sys
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright
import kiem as K

sys.stdout.reconfigure(encoding="utf-8")
SITE = K.SITE
NHOM = {"A": "Ổn định & tương tác", "B": "Truy cập (WCAG 2.2 AA)", "C": "SEO & chia sẻ", "D": "Hiệu năng", "E": "Nội dung & thiết kế"}
TC = [  # (mã, nhóm, mô tả)
    ("A01", "A", "Không lỗi JS / console / request hỏng (sáng, tối, điện thoại)"),
    ("A02", "A", "Không ảnh hỏng"),
    ("A03", "A", "Không liên kết nội bộ hỏng"),
    ("A04", "A", "Không tràn ngang ở 1440 px"),
    ("A05", "A", "Không tràn ngang ở 390 px"),
    ("A06", "A", "Không phần tử kẹt ẩn sau khi lướt (sáng, tối, 390)"),
    ("A07", "A", "Tương tác trên trang chạy đúng (thư viện ảnh, băng chuyền, so sánh, biểu mẫu, chat, sao chép, video, menu)"),
    ("A08", "A", "Tự theo giao diện tối của hệ điều hành"),
    ("A09", "A", "Cuộn mượt: không tác vụ > 50 ms (trang chủ, dòng máy)"),
    ("A10", "A", "Không trùng id"),
    ("A11", "A", "Không tài nguyên http:// (mixed content)"),
    ("B01", "B", "html lang=\"vi\""),
    ("B02", "B", "Tương phản chữ đạt AA — giao diện sáng"),
    ("B03", "B", "Tương phản chữ đạt AA — giao diện tối"),
    ("B04", "B", "Chữ không sát mép màn 390 px"),
    ("B05", "B", "Thanh dính không che tiêu đề khi nhảy neo"),
    ("B06", "B", "Mọi ảnh có thuộc tính alt"),
    ("B07", "B", "Đúng một thẻ h1"),
    ("B08", "B", "Cấp tiêu đề không nhảy cóc (h2 → h4)"),
    ("B09", "B", "Nút / liên kết đều có tên đọc được"),
    ("B10", "B", "Ô nhập liệu có nhãn"),
    ("B11", "B", "Vùng chạm ≥ 24 × 24 px trên điện thoại (WCAG 2.5.8)"),
    ("B12", "B", "Viền focus bàn phím nhìn thấy được"),
    ("B13", "B", "Có liên kết \"bỏ qua tới nội dung\""),
    ("B14", "B", "Có vùng mốc header/nav, main, footer"),
    ("B15", "B", "Tôn trọng prefers-reduced-motion"),
    ("B16", "B", "Không tự phát âm thanh"),
    ("B17", "B", "Biểu tượng SVG trang trí ẩn khỏi trình đọc màn hình hoặc có nhãn"),
    ("C01", "C", "Tiêu đề trang 15–70 ký tự"),
    ("C02", "C", "Mô tả meta 70–170 ký tự"),
    ("C03", "C", "Tiêu đề không trùng trang khác"),
    ("C04", "C", "Mô tả không trùng trang khác"),
    ("C05", "C", "Có link canonical"),
    ("C06", "C", "Open Graph đủ og:title, og:description, og:image"),
    ("C07", "C", "Có twitter:card"),
    ("C08", "C", "Có dữ liệu cấu trúc JSON-LD hợp lệ"),
    ("C09", "C", "viewport chuẩn, không chặn phóng to"),
    ("C10", "C", "Khai báo charset utf-8"),
    ("C11", "C", "Có favicon + apple-touch-icon"),
    ("C12", "C", "Có theme-color"),
    ("C13", "C", "Website có sitemap.xml + robots.txt"),
    ("D01", "D", "HTML ≤ 200 KB"),
    ("D02", "D", "Tải lần đầu (màn đầu, máy tính) ≤ 3 MB"),
    ("D03", "D", "Lần đầu ≤ 60 request"),
    ("D04", "D", "Ảnh định dạng hiện đại (webp/avif/svg) ≥ 90 %"),
    ("D05", "D", "Ảnh có width/height (chống xô lệch)"),
    ("D06", "D", "Ảnh dưới màn đầu tải lười (loading=lazy)"),
    ("D07", "D", "CLS < 0,1"),
    ("D08", "D", "LCP < 2,5 s"),
    ("D09", "D", "Script trong head không chặn hiển thị"),
    ("D10", "D", "Không phông ngoài chặn hiển thị"),
    ("E01", "E", "Không chữ rác (undefined, NaN, lorem, TODO, [object)"),
    ("E02", "E", "Nút không dùng gradient (luật OTL)"),
    ("E03", "E", "Chữ ≥ 12 px trên điện thoại"),
    ("E04", "E", "Ô nhập ≥ 16 px trên điện thoại (iPhone không tự phóng)"),
    ("E05", "E", "Liên kết mở tab mới có rel=noopener"),
]
assert len(TC) >= 50

TINH = r"""()=>{const R={};const q=s=>[...document.querySelectorAll(s)];const vis=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';
 const ids=q('[id]').map(e=>e.id);R.id_trung=[...new Set(ids.filter((x,i)=>ids.indexOf(x)!==i))].slice(0,8);
 R.http=q('img[src],script[src],link[href],iframe[src],source[src]').map(e=>e.getAttribute('src')||e.getAttribute('href')).filter(u=>/^http:\/\//.test(u)).slice(0,5);
 R.img_alt=q('img').filter(i=>!i.hasAttribute('alt')).map(i=>i.getAttribute('src')).slice(0,5);
 R.h1=q('h1').length;
 let prev=0;R.nhay=[];q('h1,h2,h3,h4,h5,h6').forEach(h=>{if(!vis(h)&&!h.closest('.sr,.visually-hidden'))return;const l=+h.tagName[1];if(prev&&l>prev+1)R.nhay.push(h.tagName+' «'+h.textContent.trim().slice(0,30)+'» sau h'+prev);prev=l});R.nhay=R.nhay.slice(0,5);
 const ten=e=>(e.getAttribute('aria-label')||e.getAttribute('title')||(e.getAttribute('aria-labelledby')&&document.getElementById(e.getAttribute('aria-labelledby'))?.textContent)||e.textContent||(e.querySelector('img[alt]')?.alt)||'').trim();
 R.khong_ten=q('a[href],button,[role=button]').filter(e=>!e.closest('[hidden]')&&!ten(e)).map(e=>e.outerHTML.slice(0,80)).slice(0,5);
 R.o_khong_nhan=q('input:not([type=hidden]):not([type=submit]):not([type=button]),select,textarea').filter(e=>{if(e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.closest('label'))return false;return !(e.id&&document.querySelector('label[for="'+e.id+'"]'))}).map(e=>e.outerHTML.slice(0,80)).slice(0,5);
 R.skip=!!q('a[href^="#"]').find(a=>a.classList.contains('skip')||/^#main/.test(a.getAttribute('href'))||/bỏ qua|nội dung chính|skip/i.test(a.textContent+(a.getAttribute('aria-label')||'')));
 R.mon=!!document.querySelector('main')&&!!document.querySelector('header,nav,[role=navigation]')&&!!document.querySelector('footer,[role=contentinfo]');
 R.am=q('video[autoplay],audio[autoplay]').filter(v=>!v.muted&&!v.hasAttribute('muted')).length;
 R.svg=q('a svg,button svg').filter(s=>{const p=s.closest('a,button');return s.getAttribute('aria-hidden')!=='true'&&!s.querySelector('title')&&!ten(p)}).length;
 const m=n=>document.querySelector('meta[name="'+n+'"],meta[property="'+n+'"]')?.getAttribute('content')||'';
 R.title=document.title;R.desc=m('description');R.canon=!!document.querySelector('link[rel=canonical]');
 R.og=!!(m('og:title')&&m('og:description')&&m('og:image'));R.tw=!!m('twitter:card');
 R.ld=q('script[type="application/ld+json"]').map(s=>{try{JSON.parse(s.textContent);return 1}catch(e){return 0}});
 const vp=m('viewport');R.vp=/width=device-width/.test(vp)&&!/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b/.test(vp);
 R.cs=(document.characterSet||'').toLowerCase()==='utf-8';
 R.icon=!!document.querySelector('link[rel~=icon]')&&!!document.querySelector('link[rel=apple-touch-icon]');R.theme=!!m('theme-color');
 R.chan=q('head script[src]').filter(s=>!s.defer&&!s.async&&s.type!=='module').map(s=>s.getAttribute('src'));
 R.font=q('link[rel=stylesheet]').map(l=>l.href).filter(h=>/fonts\.googleapis|typekit|fonts\.com/.test(h)&&!/display=swap/.test(h));
 R.wh=q('img').filter(i=>!(i.getAttribute('width')&&i.getAttribute('height'))&&!(getComputedStyle(i).aspectRatio!=='auto')).map(i=>i.getAttribute('src')).slice(0,5);
 const H=innerHeight;R.lazy=q('img').filter(i=>{const r=i.getBoundingClientRect();return r.top+scrollY>H*1.6&&i.loading!=='lazy'&&!i.closest('[hidden]')}).map(i=>i.getAttribute('src')).slice(0,5);
 const txt=document.body.innerText;R.rac=(txt.match(/\bundefined\b|\bNaN\b|lorem ipsum|\bTODO\b|\[object /gi)||[]).slice(0,5);
 R.grad=q('button,.btn,a[class*=btn],a[class*=cta],[role=button]').filter(e=>vis(e)&&/gradient/.test(getComputedStyle(e).backgroundImage)).map(e=>e.className).slice(0,5);
 R.noop=q('a[target=_blank]').filter(a=>!/noopener|noreferrer/.test(a.rel)).map(a=>a.href).slice(0,5);
 return R}"""

FOCUS = r"""async()=>{const els=[...document.querySelectorAll('a[href],button')].filter(e=>e.getClientRects().length&&!e.closest('[hidden]')).slice(0,12);const bad=[];
 for(const e of els){e.focus({focusVisible:true});await new Promise(r=>setTimeout(r,30));if(document.activeElement!==e)continue;const c=getComputedStyle(e);
  const ok=(c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>0)||(c.boxShadow&&c.boxShadow!=='none');if(!ok)bad.push(e.tagName+'.'+e.className+' «'+e.textContent.trim().slice(0,20)+'»')}
 document.activeElement.blur();return bad.slice(0,5)}"""

DT = r"""()=>{const q=s=>[...document.querySelectorAll(s)];const vis=e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('[hidden],.mnav')};
 const R={};
 R.cham=q('a[href],button,input,select,textarea,[role=button]').filter(vis).filter(e=>{
   if(e.tagName==='A'){const p=e.parentElement;const inl=getComputedStyle(e).display==='inline'&&p&&[...p.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>2);if(inl)return false}
   const r=e.getBoundingClientRect();if(r.width>=24&&r.height>=24)return false;
   const c={x:r.left+r.width/2,y:r.top+r.height/2};
   return !q('a[href],button,input,select,textarea,[role=button]').some(o=>{if(o===e||!vis(o)||o.contains(e)||e.contains(o))return false;const b=o.getBoundingClientRect();
     const dx=Math.max(b.left-c.x,0,c.x-b.right),dy=Math.max(b.top-c.y,0,c.y-b.bottom);return Math.hypot(dx,dy)<12})?false:true
 }).map(e=>{const r=e.getBoundingClientRect();return e.tagName+'.'+(e.className||'')+' «'+(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,18)+'» '+Math.round(r.width)+'x'+Math.round(r.height)}).slice(0,6);
 R.chu_nho=[];document.querySelectorAll('body *').forEach(el=>{if(el.closest('[hidden],.mnav,svg,.sr'))return;if(![...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>1))return;
   const r=el.getBoundingClientRect();if(!r.width||!r.height)return;const f=parseFloat(getComputedStyle(el).fontSize);if(f<12)R.chu_nho.push(el.tagName+'.'+(typeof el.className==='string'?el.className:'')+' '+f+'px «'+el.textContent.trim().slice(0,18)+'»')});
 R.chu_nho=R.chu_nho.slice(0,6);
 R.o16=q('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=color]),select,textarea').filter(e=>parseFloat(getComputedStyle(e).fontSize)<16).map(e=>(e.name||e.id||e.type)+' '+getComputedStyle(e).fontSize).slice(0,5);
 return R}"""

VITALS = r"""()=>new Promise(res=>{let cls=0,lcp=0;
 new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)cls+=e.value})).observe({type:'layout-shift',buffered:true});
 new PerformanceObserver(l=>{const e=l.getEntries();lcp=e[e.length-1].startTime}).observe({type:'largest-contentful-paint',buffered:true});
 setTimeout(()=>{const rs=performance.getEntriesByType('resource');res({cls,lcp,n:rs.length+1,
   bytes:rs.reduce((a,r)=>a+(r.encodedBodySize||r.decodedBodySize||0),0)})},1500)})"""

IMG_DD = re.compile(r"\.(webp|avif|svg)(\?|$)", re.I)


def cham(n, b, srv):
    R = K.kiem(n, b)                 # 20+ phép kiểm có sẵn (file://)
    url = f"{srv}/apple/{n}.html"
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    imgs = []
    pg.on("response", lambda r: r.request.resource_type == "image" and imgs.append(r.url))
    pg.goto(url, wait_until="load")
    V = pg.evaluate(VITALS)
    S = pg.evaluate(TINH)
    F = pg.evaluate(FOCUS)
    ctx.close()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = ctx.new_page(); pg.goto(url, wait_until="networkidle"); K.lot(pg, 600, 40)
    D = pg.evaluate(DT); ctx.close()
    html = (SITE / f"{n}.html").read_bytes()
    moi = [u for u in imgs if not u.startswith("data:")]
    dd = sum(1 for u in moi if IMG_DD.search(u)) / max(len(moi), 1)
    tt = [R.get(k) for k in ("doi_anh", "bang_chuyen", "so_sanh", "bieu_mau", "chat", "copy", "video", "menu_dt", "nut_toi", "dien_san_model") if k in R]
    G = {
        "A01": not R["loi_trang"], "A02": not R["anh_hong"], "A03": not R["lien_ket_hong"],
        "A04": not R["tran_1440"], "A05": not R["tran_390"],
        "A06": not (R["ket_an"] or R["ket_an_390"] or R["ket_an_toi"]),
        "A07": all(isinstance(v, str) and (v == "ok" or v.startswith("khong co")) for v in tt),
        "A08": R["toi_tu_bat"] == "ok",
        "A09": None if "task>50ms" not in R else R["task>50ms"] == 0,
        "A10": not S["id_trung"], "A11": not S["http"],
        "B01": R["ngon_ngu"] == "ok", "B02": not R["tuong_phan_sang"], "B03": not R["tuong_phan_toi"],
        "B04": not R["sat_mep_390"], "B05": not R["menu_che"], "B06": not S["img_alt"], "B07": S["h1"] == 1,
        "B08": not S["nhay"], "B09": not S["khong_ten"], "B10": not S["o_khong_nhan"], "B11": not D["cham"],
        "B12": not F, "B13": S["skip"], "B14": S["mon"], "B15": None, "B16": S["am"] == 0, "B17": S["svg"] == 0,
        "C01": 15 <= len(S["title"]) <= 70, "C02": 70 <= len(S["desc"]) <= 170, "C03": None, "C04": None,
        "C05": S["canon"], "C06": S["og"], "C07": S["tw"], "C08": bool(S["ld"]) and all(S["ld"]),
        "C09": S["vp"], "C10": S["cs"], "C11": S["icon"], "C12": S["theme"], "C13": None,
        "D01": len(html) <= 200_000, "D02": V["bytes"] <= 3_000_000, "D03": V["n"] <= 60, "D04": dd >= 0.9,
        "D05": not S["wh"], "D06": not S["lazy"], "D07": V["cls"] < 0.1, "D08": V["lcp"] < 2500,
        "D09": not S["chan"], "D10": not S["font"],
        "E01": not S["rac"], "E02": not S["grad"], "E03": not D["chu_nho"], "E04": not D["o16"], "E05": not S["noop"],
    }
    chi = {"A01": R["loi_trang"][:3], "A02": R["anh_hong"][:3], "A03": R["lien_ket_hong"][:3], "A06": (R["ket_an"] + R["ket_an_390"] + R["ket_an_toi"])[:3],
           "A07": tt, "A09": R.get("task_max_ms"), "A10": S["id_trung"], "A11": S["http"], "B02": R["tuong_phan_sang"][:3], "B03": R["tuong_phan_toi"][:3],
           "B04": R["sat_mep_390"][:3], "B05": R["menu_che"], "B06": S["img_alt"], "B07": S["h1"], "B08": S["nhay"], "B09": S["khong_ten"],
           "B10": S["o_khong_nhan"], "B11": D["cham"], "B12": F, "C01": S["title"], "C02": f"{len(S['desc'])} «{S['desc'][:60]}»",
           "D01": len(html), "D02": V["bytes"], "D03": V["n"], "D04": round(dd, 2), "D05": S["wh"], "D06": S["lazy"], "D07": round(V["cls"], 3),
           "D08": round(V["lcp"]), "D09": S["chan"], "D10": S["font"], "E01": S["rac"], "E02": S["grad"], "E03": D["chu_nho"], "E04": D["o16"], "E05": S["noop"]}
    return G, chi, S["title"], S["desc"]


if __name__ == "__main__":
    import threading, http.server, functools, socketserver
    names = sys.argv[1:] or sorted(p.stem for p in SITE.glob("*.html"))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    sv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE.parent)))
    threading.Thread(target=sv.serve_forever, daemon=True).start()
    srv = f"http://127.0.0.1:{sv.server_address[1]}"
    css = "".join(p.read_text(encoding="utf-8", errors="ignore") for p in (SITE / "assets").rglob("*.css")) if (SITE / "assets").exists() else ""
    css += "".join(p.read_text(encoding="utf-8", errors="ignore") for p in SITE.glob("*.css"))
    for h in list(SITE.glob("*.html"))[:1]:
        css += h.read_text(encoding="utf-8", errors="ignore")
    giam = "prefers-reduced-motion" in css
    goc = SITE.parent
    smap = (goc / "sitemap.xml").exists() and (goc / "robots.txt").exists()
    KQ, tit, des = {}, {}, {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
        for n in names:
            G, chi, t, d = cham(n, b, srv)
            G["B15"], G["C13"] = giam, smap
            KQ[n] = {"G": G, "chi": chi}; tit[n] = t; des[n] = d
            print(f"{n:14s} {sum(1 for v in G.values() if v) }/{sum(1 for v in G.values() if v is not None)}", flush=True)
        b.close()
    sv.shutdown()
    ct, cd = Counter(tit.values()), Counter(des.values())
    for n in KQ:
        KQ[n]["G"]["C03"] = ct[tit[n]] == 1
        KQ[n]["G"]["C04"] = bool(des[n]) and cd[des[n]] == 1
        g = KQ[n]["G"]; ap = [v for v in g.values() if v is not None]
        KQ[n]["diem"] = round(10 * sum(ap) / len(ap), 2)
    diem = round(sum(k["diem"] for k in KQ.values()) / len(KQ), 2)
    truot = Counter(m for k in KQ.values() for m, v in k["G"].items() if v is False)
    print(f"\nĐIỂM WEB: {diem}/10  ({len(KQ)} trang × {len(TC)} tiêu chí)")
    for m, nh, mo in TC:
        if truot[m]:
            print(f"  ✗ {m} {mo}: trượt {truot[m]} trang — vd {[n for n in KQ if KQ[n]['G'][m] is False][:4]}")
    (Path(__file__).parent / "cham50_ket_qua.json").write_text(json.dumps(
        {"diem": diem, "tieu_chi": TC, "trang": KQ}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    sys.exit(0 if diem >= 10 else 1)
