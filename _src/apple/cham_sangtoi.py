"""Chấm GIAO DIỆN SÁNG + TỐI của bản demo apple/ theo ≥ 200 tiêu chí (Claude 06/12/2026, Thành: "chế độ sáng và tối của
page, đánh giá bằng ít nhất 200 tiêu chí, chấm điểm đi và sửa lên 10/10").
Mỗi giao diện (S = sáng, T = tối) 102 tiêu chí + 15 tiêu chí nút chuyển / đồng bộ (X) = 219.
  S/T-Cxx  tương phản chữ WCAG AA theo 13 nhóm × 4 cỡ màn (1440, 1024, 768, 390) + menu điện thoại + menu bay
  S/T-Nxx  phần tử không phải chữ ≥ 3:1 (ô nhập, nút viền, vòng focus, biểu tượng, nút đổi giao diện, ô chọn, link
           trong đoạn, chữ gợi ý ≥ 4,5:1) — máy tính và điện thoại
  S/T-Dxx  đồng bộ giao diện (nền, thanh trên, chân trang, menu, ô nhập, color-scheme, theme-color, logo, ảnh khung trắng/đen,
           lỗi JS, tràn, kẹt ẩn, ảnh hỏng, CLS)
  S/T-Rxx  không chữ "tàng hình" (< 1,5:1) theo vùng · S/T-Pk tương phản trong từng khối phong cách P1–P8
Điểm trang = 10 × đạt / áp dụng; điểm web = trung bình. Chạy: python cham_sangtoi.py [trang ...]"""
import functools, http.server, json, re, socketserver, sys, threading
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright
import kiem as K

sys.stdout.reconfigure(encoding="utf-8")
SITE = K.SITE
NHOM = [  # (mã, tên, bộ chọn)
    ("01", "h1", "h1"), ("02", "h2", "h2"), ("03", "h3–h6", "h3,h4,h5,h6"), ("04", "đoạn văn", "main p"),
    ("05", "danh sách", "main li"), ("06", "liên kết trong bài", "main p a,main li a,main td a"),
    ("07", "thanh menu trên", "header a,header button,header span"), ("08", "chữ chân trang", "footer p,footer span,footer li,footer h2"),
    ("09", "liên kết chân trang", "footer a"), ("10", "nút", ".btn,button,[role=button],a[class*=btn]"),
    ("11", "biểu mẫu", "label,legend,input,select,textarea,option"), ("12", "chú thích / chữ nhỏ", "figcaption,small,caption,[class*=note],[class*=cap],dt,dd,td,th"),
    ("13", "nhãn nhấn / huy hiệu", ".eyebrow,.tag,em,strong,b,[class*=badge],[class*=kicker]"),
]
CO = [("a", 1440), ("b", 1024), ("c", 768), ("d", 390)]
TC = []
for th, ten_th in (("S", "sáng"), ("T", "tối")):
    for ma, ten, _ in NHOM:
        for k, w in CO:
            TC.append((f"{th}-C{ma}{k}", th, f"[{ten_th}] Tương phản AA — {ten} — màn {w} px"))
    TC += [(f"{th}-C14", th, f"[{ten_th}] Tương phản AA — menu điện thoại (mở)"),
           (f"{th}-C15", th, f"[{ten_th}] Tương phản AA — menu bay (rê chuột)")]
    for k, w in (("a", 1440), ("d", 390)):
        TC += [(f"{th}-N1{k}", th, f"[{ten_th}] Ô nhập phân biệt được với nền ≥ 3:1 ({w} px)"),
               (f"{th}-N2{k}", th, f"[{ten_th}] Nút viền: viền ≥ 3:1 ({w} px)"),
               (f"{th}-N3{k}", th, f"[{ten_th}] Vòng focus bàn phím ≥ 3:1 ({w} px)"),
               (f"{th}-N4{k}", th, f"[{ten_th}] Biểu tượng trong nút/liên kết ≥ 3:1 ({w} px)"),
               (f"{th}-N5{k}", th, f"[{ten_th}] Biểu tượng nút đổi giao diện ≥ 3:1 ({w} px)"),
               (f"{th}-N6{k}", th, f"[{ten_th}] Ô tick / chọn ≥ 3:1 ({w} px)"),
               (f"{th}-N7{k}", th, f"[{ten_th}] Liên kết trong đoạn phân biệt được (gạch chân hoặc ≥ 3:1 với chữ) ({w} px)"),
               (f"{th}-N8{k}", th, f"[{ten_th}] Chữ gợi ý trong ô nhập ≥ 4,5:1 ({w} px)")]
    TC += [(f"{th}-D01", th, f"[{ten_th}] Trang nhận đúng giao diện {ten_th}"),
           (f"{th}-D02", th, f"[{ten_th}] Nền trang đúng tông {ten_th}"),
           (f"{th}-D03", th, f"[{ten_th}] Thanh menu trên đúng tông"),
           (f"{th}-D04", th, f"[{ten_th}] Chân trang đúng tông"),
           (f"{th}-D05", th, f"[{ten_th}] Menu điện thoại đúng tông"),
           (f"{th}-D06", th, f"[{ten_th}] Menu bay đúng tông"),
           (f"{th}-D07", th, f"[{ten_th}] Ô nhập đúng tông"),
           (f"{th}-D08", th, f"[{ten_th}] CSS color-scheme khớp (thanh cuộn, ô chọn hệ thống)"),
           (f"{th}-D09", th, f"[{ten_th}] meta theme-color khớp (thanh trình duyệt điện thoại)"),
           (f"{th}-D10", th, f"[{ten_th}] Đúng một logo hiện, đúng bản cho nền"),
           (f"{th}-D11", th, f"[{ten_th}] Không ảnh khung trắng/đen lạc tông trên nền"),
           (f"{th}-D12", th, f"[{ten_th}] Không lỗi JS"),
           (f"{th}-D13", th, f"[{ten_th}] Không tràn ngang 390 px"),
           (f"{th}-D14", th, f"[{ten_th}] Không phần tử kẹt ẩn sau khi lướt"),
           (f"{th}-D15", th, f"[{ten_th}] Không ảnh hỏng"),
           (f"{th}-D16", th, f"[{ten_th}] CLS < 0,1"),
           (f"{th}-D17", th, f"[{ten_th}] Không chữ trùng màu nền (< 1,2:1)"),
           # 07/12 Thành chấm 2/10: "sáng với tối chả khác nhau mấy" — bản sáng vẫn đen nửa trang (dải .dk) mà bộ chấm không bắt
           (f"{th}-D18", th, f"[{ten_th}] Mọi dải nội dung đúng tông {ten_th}: nền lạc tông ≤ 1 % diện tích trang (không kể ảnh)")]
    for i, vung in enumerate(("thanh trên", "nội dung", "chân trang", "menu điện thoại", "menu bay", "hộp thoại"), 1):
        TC.append((f"{th}-R{i}", th, f"[{ten_th}] Không chữ tàng hình (< 1,5:1) — {vung}"))
    for k in range(1, 9):
        TC.append((f"{th}-P{k}", th, f"[{ten_th}] Tương phản AA trong khối phong cách P{k}"))
TC += [("X01", "X", "Nút đổi giao diện có ở thanh trên"), ("X02", "X", "Nút có nhãn đọc được (tiếng Việt)"),
       ("X03", "X", "Nhãn nút đổi theo trạng thái"), ("X04", "X", "Đổi được bằng bàn phím (Enter)"),
       ("X05", "X", "Đổi không tải lại trang"), ("X06", "X", "Nhớ lựa chọn sau khi tải lại"),
       ("X07", "X", "Nhớ lựa chọn khi sang trang khác"), ("X08", "X", "Đổi không xô bố cục"),
       ("X09", "X", "Chiều cao trang như nhau ở 2 giao diện (± 1 %)"), ("X10", "X", "Theo máy: hệ điều hành tối → tối"),
       ("X11", "X", "Theo máy: hệ điều hành sáng → sáng"), ("X12", "X", "Nút đổi giao diện trong menu điện thoại chạy"),
       ("X13", "X", "Chuyển màu ≤ 0,4 s (không nháy, không chậm)"), ("X14", "X", "theme-color đổi theo khi bấm nút"),
       ("X15", "X", "Giao diện đặt trước khi vẽ trang (không nháy trắng)")]
assert len(TC) >= 200, len(TC)

JS_LIB = r"""window.__TP=(()=>{const rgb=s=>{const m=(s||'').match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
 const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const K=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const bg=el=>{for(let a=el;a;a=a.parentElement){const c=rgb(getComputedStyle(a).backgroundColor);if(c[3]===undefined||c[3]>.5)return c}return [255,255,255]};
 const vis=el=>{if(el.closest('[hidden]'))return false;const r=el.getBoundingClientRect();if(r.width<=1||r.height<=1)return false;const c=getComputedStyle(el);return c.visibility!=='hidden'&&c.display!=='none'&&parseFloat(c.opacity)>=.99};
 const txt=el=>[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>1);
 const lon=c=>parseFloat(c.fontSize)>=24||(parseFloat(c.fontSize)>=18.66&&parseInt(c.fontWeight,10)>=700);
 const ten=el=>el.tagName+'.'+(typeof el.className==='string'?el.className.split(' ')[0]:'')+' «'+(el.textContent||'').trim().slice(0,20)+'»';
 function chu(sel,nguong,goc){const out=[];(goc||document).querySelectorAll(sel).forEach(el=>{if(!vis(el)||!txt(el))return;const c=getComputedStyle(el);
   const k=K(rgb(c.color),bg(el));const n=nguong||(lon(c)?3:4.5);if(k<n)out.push(ten(el)+' '+k.toFixed(2))});return out.slice(0,4)}
 return {rgb,L,K,bg,vis,txt,ten,chu}})();"""

NHOM_JS = r"""(nhom)=>{const T=window.__TP;const R={};for(const [ma,sel] of nhom){R[ma]=T.chu(sel.split(',').map(s=>s.trim()).filter(s=>!/^(header|footer)/.test(s)?true:true).join(','))}
 // loại menu ẩn / menu bay khỏi nhóm thường
 return R}"""

KHONG_CHU = r"""()=>{const T=window.__TP,o={},q=s=>[...document.querySelectorAll(s)];
 const vis=e=>T.vis(e)&&!e.closest('.mnav,.fly');
 const ok=(a,b,n)=>T.K(a,b)>=n;
 // N1 ô nhập
 o.N1=q('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]),select,textarea').filter(vis).filter(e=>{const c=getComputedStyle(e);
   const nen=T.bg(e.parentElement);const vien=parseFloat(c.borderBottomWidth)>0?T.rgb(c.borderBottomColor):null;const nenO=T.rgb(c.backgroundColor);
   return !((vien&&ok(vien,nen,3))||(nenO[3]!==0&&ok(nenO,nen,3)))}).map(T.ten).slice(0,3);
 // N2 nút viền (nền trong suốt + có viền)
 o.N2=q('.btn,button,a[class*=btn]').filter(vis).filter(e=>{const c=getComputedStyle(e);const nb=T.rgb(c.backgroundColor);
   const vb=T.rgb(c.borderTopColor);if(!(nb[3]===0)||!(parseFloat(c.borderTopWidth)>0)||vb[3]===0)return false;return !ok(T.rgb(c.borderTopColor),T.bg(e.parentElement),3)}).map(T.ten).slice(0,3);
 // N4 biểu tượng svg trong nút / liên kết
 o.N4=q('a svg,button svg').filter(s=>{const r=s.getBoundingClientRect();return r.width>6&&vis(s.closest('a,button'))&&getComputedStyle(s).visibility!=='hidden'&&getComputedStyle(s).display!=='none'}).filter(s=>{
   const sh=s.querySelector('path,circle,rect,polygon,line,polyline,ellipse')||s;const c=getComputedStyle(sh);const f=c.fill!=='none'&&!/url/.test(c.fill)?T.rgb(c.fill):T.rgb(c.stroke!=='none'?c.stroke:c.color);if(f[3]===0)return false;
   return !ok(f,T.bg(s.closest('a,button')),3)}).map(s=>T.ten(s.closest('a,button'))).slice(0,3);
 // N5 nút đổi giao diện
 const tg=q('[data-theme-toggle]').filter(vis)[0];o.N5=null;if(tg){const s=[...tg.querySelectorAll('svg')].find(x=>getComputedStyle(x).display!=='none'&&x.getBoundingClientRect().width>4);
   if(s){const c=getComputedStyle(s.querySelector('path,circle,rect,polygon,line,polyline,ellipse')||s);const f=c.fill!=='none'?T.rgb(c.fill):T.rgb(c.stroke!=='none'?c.stroke:c.color);o.N5=ok(f,T.bg(tg),3)?[]:['toggle '+T.K(f,T.bg(tg)).toFixed(2)]}}
 // N6 ô tick / radio
 const tk=q('input[type=checkbox],input[type=radio]').filter(vis);o.N6=tk.length?tk.filter(e=>{const c=getComputedStyle(e);const a=c.accentColor==='auto'?null:T.rgb(c.accentColor);
   const v=parseFloat(c.borderTopWidth)>0?T.rgb(c.borderTopColor):a;return v?!ok(v,T.bg(e.parentElement),3):false}).map(T.ten).slice(0,3):null;
 // N7 liên kết trong đoạn
 o.N7=q('main p a,main li a').filter(vis).filter(a=>{const p=a.parentElement;if(![...p.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>2))return false;
   const c=getComputedStyle(a);if(/underline/.test(c.textDecorationLine)||parseFloat(c.borderBottomWidth)>0)return false;return !ok(T.rgb(c.color),T.rgb(getComputedStyle(p).color),3)}).map(T.ten).slice(0,3);
 // N8 chữ gợi ý
 const ph=q('input[placeholder],textarea[placeholder]').filter(vis);o.N8=ph.length?ph.filter(e=>{const c=getComputedStyle(e,'::placeholder');const n=T.rgb(getComputedStyle(e).backgroundColor);
   const nen=n[3]===0?T.bg(e.parentElement):n;return !ok(T.rgb(c.color),nen,4.5)}).map(e=>(e.name||e.id)+' '+T.K(T.rgb(getComputedStyle(e,'::placeholder').color),T.bg(e)).toFixed(2)).slice(0,3):null;
 return o}"""

FOCUS = r"""async()=>{const T=window.__TP;const els=[...document.querySelectorAll('a[href],button,input,select,textarea')].filter(e=>T.vis(e)&&!e.closest('.mnav,.fly')).slice(0,14);const bad=[];
 for(const e of els){e.focus({focusVisible:true});await new Promise(r=>setTimeout(r,25));if(document.activeElement!==e)continue;const c=getComputedStyle(e);
  let col=null;if(c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>0)col=T.rgb(c.outlineColor);else if(c.boxShadow&&c.boxShadow!=='none')col=T.rgb(c.boxShadow);
  if(!col){bad.push(T.ten(e)+' khong vong');continue}if(T.K(col,T.bg(e.parentElement))<3&&T.K(col,T.bg(e))<3)bad.push(T.ten(e)+' '+T.K(col,T.bg(e.parentElement)).toFixed(2))}
 document.activeElement&&document.activeElement.blur();return bad.slice(0,3)}"""

DONG_BO = r"""(th)=>{const T=window.__TP,q=s=>[...document.querySelectorAll(s)],d=document.documentElement,o={};
 const dung=c=>{const l=T.L(c);return th==='dark'?l<.2:l>.45};
 o.D01=(d.dataset.theme||'dark')===th;
 o.D02=dung(T.bg(document.body));
 const hd=document.querySelector('header.gnav,header');o.D03=hd?dung(T.bg(hd)):null;
 const ft=document.querySelector('footer');o.D04=ft?dung(T.bg(ft)):null;
 const ip=q('input:not([type=hidden]):not([type=checkbox]):not([type=radio]),select,textarea').filter(T.vis);
 o.D07=ip.length?ip.every(e=>{const n=T.rgb(getComputedStyle(e).backgroundColor);return n[3]===0?dung(T.bg(e.parentElement)):dung(n)}):null;
 o.D08=(getComputedStyle(d).colorScheme||'').includes(th);
 const ms=q('meta[name=theme-color]').filter(m=>!m.media||matchMedia(m.media).matches);let tcol=null;
 if(ms.length){const v=ms[ms.length-1].content.trim();const h=v.replace('#','');tcol=/^[0-9a-f]{6}$/i.test(h)?[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]:T.rgb(v)}
 o.D09=tcol?dung(tcol):false;
 const lg=q('header .logo img').filter(i=>getComputedStyle(i).display!=='none'&&i.getBoundingClientRect().width>0);
 o.D10=lg.length===1?(th==='dark'?/lg-d/.test(lg[0].className):/lg-l/.test(lg[0].className)):false;o.D10_chi=lg.map(i=>i.className);
 // D11 ảnh có 4 góc cùng màu cực trắng/cực đen, nằm trên nền ngược tông
 const cv=document.createElement('canvas');cv.width=cv.height=8;const g=cv.getContext('2d',{willReadFrequently:true});const lac=[];
 q('main img').filter(i=>T.vis(i)&&i.complete&&i.naturalWidth>60&&!i.closest('[data-k],.photo,.g-cover,figure.ph,.g-art-cover,.g-art-im')).forEach(i=>{try{g.clearRect(0,0,8,8);g.drawImage(i,0,0,8,8);const p=[[0,0],[7,0],[0,7],[7,7]].map(([x,y])=>g.getImageData(x,y,1,1).data);
   if(p.some(c=>c[3]<250))return;const l=p.map(c=>T.L([c[0],c[1],c[2]]));const nen=T.L(T.bg(i.parentElement));
   if(l.every(v=>v>.85)&&nen<.2)lac.push('trang '+i.getAttribute('src'));if(l.every(v=>v<.02)&&nen>.6)lac.push('den '+i.getAttribute('src'))}catch(e){}});
 o.D11=lac.slice(0,3);
 o.D17=[];q('body *').forEach(el=>{if(!T.vis(el)||!T.txt(el))return;const k=T.K(T.rgb(getComputedStyle(el).color),T.bg(el));if(k<1.2)o.D17.push(T.ten(el)+' '+k.toFixed(2))});o.D17=o.D17.slice(0,3);
 const vung={R1:'header',R2:'main',R3:'footer'};for(const [m,s] of Object.entries(vung)){const g=document.querySelector(s);o[m]=g?T.chu('*',1.5,g):null}
 const dl=q('dialog[open],[role=dialog]').filter(T.vis);o.R6=dl.length?dl.flatMap(x=>T.chu('*',1.5,x)).slice(0,3):null;
 // P1–P8: khối phong cách (lớp ssN trên section, hoặc stN trên body cho khối không có ssN)
 const st=(document.body.className.match(/\bst(\d)\b/)||[])[1];const P={};
 q('main *').forEach(el=>{if(!T.vis(el)||!T.txt(el))return;const s=el.closest('[class*="ss"]');const m=s&&(s.className.match(/\bss(\d)\b/)||[])[1]||st;if(!m)return;
   P[m]=P[m]||[];const c=getComputedStyle(el);const k=T.K(T.rgb(c.color),T.bg(el));const lon=parseFloat(c.fontSize)>=24||(parseFloat(c.fontSize)>=18.66&&parseInt(c.fontWeight,10)>=700);
   if(k<(lon?3:4.5))P[m].push(T.ten(el)+' '+k.toFixed(2))});
 for(let k=1;k<=8;k++)o['P'+k]=P[k]===undefined?null:P[k].slice(0,3);
 return o}"""

# nền lạc tông: lấy mẫu lưới 80 × 60 px cả trang, màu nền tính được (đi ngược lên cha khi trong suốt), bỏ ảnh / canvas
LAC_TONG = r"""(th)=>{const W=innerWidth,Hh=document.documentElement.scrollHeight;let n=0,sai=0;const y0=[];
 const nen=el=>{for(;el&&el!==document.documentElement;el=el.parentElement){const m=getComputedStyle(el).backgroundColor.match(/[\d.]+/g);
  if(m&&(m.length<4||+m[3]>.5))return m.map(Number)}return getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g).map(Number)};
 for(let y=40;y<Hh;y+=60){scrollTo(0,Math.max(0,y-innerHeight/2));const yy=y-scrollY;
  for(let x=20;x<W;x+=80){const el=document.elementFromPoint(x,yy);if(!el||el.closest('img,picture,canvas,video,svg,iframe,.x3d-vp,dialog'))continue;
   const c=nen(el),L=.2126*c[0]+.7152*c[1]+.0722*c[2];n++;if(th==='light'?L<70:L>200){sai++;if(y0.length<5)y0.push(Math.round(y))}}}
 scrollTo(0,0);return {ti:n?sai/n:0,y:y0}}"""

CLS = r"""()=>new Promise(r=>{let s=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)s+=e.value})).observe({type:'layout-shift',buffered:true});setTimeout(()=>r(s),1200)})"""


def mo_trang(b, url, th, w, h=900, mobile=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, color_scheme=th, is_mobile=mobile, has_touch=mobile,
                        device_scale_factor=2 if mobile else 1)
    ctx.add_init_script(f"try{{localStorage.setItem('otl-theme','{th}')}}catch(e){{}}")
    ctx.add_init_script(JS_LIB)
    pg = ctx.new_page()
    loi = []
    pg.on("pageerror", lambda e: loi.append(str(e)[:120]))
    pg.on("console", lambda m: m.type == "error" and loi.append(m.text[:120]))
    pg.goto(url, wait_until="load")
    return ctx, pg, loi


def cham_theme(b, url, th):
    TH = "S" if th == "light" else "T"
    G, chi = {}, {}
    nhom = [(ma, sel) for ma, _, sel in NHOM]
    # máy tính 1440: tương phản + phần tử không chữ + đồng bộ + menu bay
    ctx, pg, loi = mo_trang(b, url, th, 1440)
    cls = pg.evaluate(CLS)
    K.lot(pg)
    for k, w in CO:
        if w != 1440:
            pg.set_viewport_size({"width": w, "height": 900}); pg.wait_for_timeout(150); K.lot(pg, 600, 30)
        if w == 390:
            break
        R = pg.evaluate("(n)=>{const T=window.__TP;const o={};for(const [m,s] of n){o[m]=T.chu(s.split(',').map(x=>x.trim()+':not(.mnav *):not(.fly *)').join(','))}return o}", nhom)
        for ma, v in R.items():
            G[f"{TH}-C{ma}{k}"] = not v; v and chi.__setitem__(f"{TH}-C{ma}{k}", v)
    pg.set_viewport_size({"width": 1440, "height": 900}); pg.wait_for_timeout(150); pg.evaluate("scrollTo(0,0)")
    N = pg.evaluate(KHONG_CHU); F = pg.evaluate(FOCUS)
    D = pg.evaluate(DONG_BO, th)
    stuck = pg.evaluate(K.STUCK)
    lac = pg.evaluate(LAC_TONG, th)
    G[f"{TH}-D18"] = lac["ti"] <= 0.01
    lac["ti"] > 0.01 and chi.__setitem__(f"{TH}-D18", f"{100 * lac['ti']:.1f} % nền lạc tông, vd y = {lac['y']}")
    anh = pg.evaluate("[...document.images].filter(i=>i.complete&&!i.naturalWidth&&(i.currentSrc||i.src)).map(i=>i.getAttribute('src')).slice(0,3)")
    # menu bay
    fly = None; fly_tong = None
    top = pg.query_selector("header .top")
    if top and top.is_visible():
        pg.evaluate("scrollTo(0,0)"); top.hover(); pg.wait_for_timeout(450)
        fx = pg.query_selector(".fly")
        if fx and fx.is_visible():
            fly = pg.evaluate("()=>{const T=window.__TP;const f=[...document.querySelectorAll('.fly')].find(x=>x.getBoundingClientRect().height>20&&getComputedStyle(x).visibility!=='hidden');return f?T.chu('*',0,f):null}")
            fly_tong = pg.evaluate("(th)=>{const T=window.__TP;const f=[...document.querySelectorAll('.fly')].find(x=>x.getBoundingClientRect().height>20&&getComputedStyle(x).visibility!=='hidden');if(!f)return null;const l=T.L(T.bg(f));return th==='dark'?l<.2:l>.45}", th)
            r5 = pg.evaluate("()=>{const T=window.__TP;const f=[...document.querySelectorAll('.fly')].find(x=>x.getBoundingClientRect().height>20&&getComputedStyle(x).visibility!=='hidden');return f?T.chu('*',1.5,f):null}")
            G[f"{TH}-R5"] = r5 is not None and not r5
    G.setdefault(f"{TH}-R5", None)
    ctx.close()
    for ma in ("N1", "N2", "N4", "N5", "N6", "N7", "N8"):
        v = N[ma]
        G[f"{TH}-{ma}a"] = None if v is None else not v
        v and chi.__setitem__(f"{TH}-{ma}a", v)
    G[f"{TH}-N3a"] = not F; F and chi.__setitem__(f"{TH}-N3a", F)
    G[f"{TH}-C15"] = None if fly is None else not fly; fly and chi.__setitem__(f"{TH}-C15", fly)
    G[f"{TH}-D06"] = fly_tong
    for m in ("D01", "D02", "D03", "D04", "D07", "D08", "D09", "D10"):
        G[f"{TH}-{m}"] = D[m]
    chi[f"{TH}-D10"] = D["D10_chi"]
    G[f"{TH}-D11"] = not D["D11"]; D["D11"] and chi.__setitem__(f"{TH}-D11", D["D11"])
    G[f"{TH}-D17"] = not D["D17"]; D["D17"] and chi.__setitem__(f"{TH}-D17", D["D17"])
    for m in ("R1", "R2", "R3", "R6") + tuple(f"P{k}" for k in range(1, 9)):
        v = D[m]; G[f"{TH}-{m}"] = None if v is None else not v; v and chi.__setitem__(f"{TH}-{m}", v)
    G[f"{TH}-D12"] = not loi; loi and chi.__setitem__(f"{TH}-D12", loi[:3])
    G[f"{TH}-D14"] = not stuck; stuck and chi.__setitem__(f"{TH}-D14", stuck[:3])
    G[f"{TH}-D15"] = not anh; anh and chi.__setitem__(f"{TH}-D15", anh)
    G[f"{TH}-D16"] = cls < 0.1; chi[f"{TH}-D16"] = round(cls, 3)
    # điện thoại 390
    ctx, pg, loi2 = mo_trang(b, url, th, 390, 844, True)
    K.lot(pg, 600, 40)
    R = pg.evaluate("(n)=>{const T=window.__TP;const o={};for(const [m,s] of n){o[m]=T.chu(s.split(',').map(x=>x.trim()+':not(.mnav *):not(.fly *)').join(','))}return o}", nhom)
    for ma, v in R.items():
        G[f"{TH}-C{ma}d"] = not v; v and chi.__setitem__(f"{TH}-C{ma}d", v)
    G[f"{TH}-D13"] = not pg.evaluate("document.documentElement.scrollWidth>innerWidth+1")
    pg.evaluate("scrollTo(0,0)")
    N = pg.evaluate(KHONG_CHU); F = pg.evaluate(FOCUS)
    for ma in ("N1", "N2", "N4", "N5", "N6", "N7", "N8"):
        v = N[ma]; G[f"{TH}-{ma}d"] = None if v is None else not v; v and chi.__setitem__(f"{TH}-{ma}d", v)
    G[f"{TH}-N3d"] = not F; F and chi.__setitem__(f"{TH}-N3d", F)
    nut = pg.query_selector("[aria-controls='mobile-menu']")
    G[f"{TH}-C14"] = G[f"{TH}-D05"] = G[f"{TH}-R4"] = None
    if nut and nut.is_visible():
        nut.click(); pg.wait_for_timeout(350)
        m = pg.evaluate("(th)=>{const T=window.__TP;const m=document.getElementById('mobile-menu');if(!m||m.hidden)return null;const l=T.L(T.bg(m));return {c:T.chu('*',0,m),r:T.chu('*',1.5,m),tong:th==='dark'?l<.2:l>.45}}", th)
        if m:
            G[f"{TH}-C14"] = not m["c"]; m["c"] and chi.__setitem__(f"{TH}-C14", m["c"])
            G[f"{TH}-R4"] = not m["r"]; G[f"{TH}-D05"] = m["tong"]
    ctx.close()
    G[f"{TH}-D12"] = G[f"{TH}-D12"] and not loi2
    return G, chi


TOGGLE = r"""async()=>{await new Promise(r=>setTimeout(r,1600));const d=document.documentElement,o={};const b=document.querySelector('.gnav [data-theme-toggle],header [data-theme-toggle]');
 o.X01=!!b&&b.getBoundingClientRect().width>0;if(!o.X01)return o;
 const nh=()=>(b.getAttribute('aria-label')||b.textContent||'').trim();const n0=nh();o.X02=/giao diện|sáng|tối/i.test(n0);
 const m0=(document.querySelector('meta[name=theme-color]:not([media])')||[...document.querySelectorAll('meta[name=theme-color]')].find(m=>!m.media||matchMedia(m.media).matches)||{}).content;
 const h1=document.querySelector('h1');const r0=h1&&h1.getBoundingClientRect().top+scrollY;const t0=d.dataset.theme||'dark';window.__khongTai=1;
 b.focus();await new Promise(r=>setTimeout(r,30));
 o.k=1;
 const tr=getComputedStyle(document.body).transitionDuration.split(',').map(parseFloat);o.X13=Math.max(0,...tr)<=.4;
 return Object.assign(o,{t0,n0,m0,r0})}"""


NHAN_GD = {  # chữ phải có trong nhãn nút đổi giao diện, theo thứ tiếng
    "vi": r"giao diện|sáng|tối", "en": r"\b(mode|theme|light|dark)\b", "fr": r"mode|thème|clair|sombre",
    "pt": r"modo|tema|claro|escuro", "es": r"modo|tema|claro|oscuro", "ar": r"الوضع|المظهر|الفاتح|الداكن",
}


def cham_x(b, url, url_khac):
    G, chi = {}, {}
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme="light")
    ctx.add_init_script("try{if(!sessionStorage.getItem('x')){localStorage.setItem('otl-theme','light');sessionStorage.setItem('x',1)}}catch(e){}")
    pg = ctx.new_page(); pg.goto(url, wait_until="load")
    o = pg.evaluate(TOGGLE)
    G["X01"] = o.get("X01", False)
    if G["X01"]:
        G["X02"] = o["X02"]; G["X13"] = o["X13"]
        pg.keyboard.press("Enter"); pg.wait_for_timeout(300)
        sau = pg.evaluate("""()=>{const d=document.documentElement,b=document.querySelector('.gnav [data-theme-toggle],header [data-theme-toggle]');const h1=document.querySelector('h1');
          const m=[...document.querySelectorAll('meta[name=theme-color]')].find(m=>!m.media||matchMedia(m.media).matches);
          return {t:d.dataset.theme||'dark',n:(b.getAttribute('aria-label')||b.textContent||'').trim(),kt:window.__khongTai===1,r:h1&&h1.getBoundingClientRect().top+scrollY,
          m:(document.querySelector('meta[name=theme-color]:not([media])')||m||{}).content}}""")
        # X02: nhãn nút theo ĐÚNG thứ tiếng của trang — trước và sau khi bấm (bản dịch không được lòi nhãn tiếng Việt)
        ngu = re.match(r".*/apple/(en|fr|pt|es|ar)/", url)
        ngu = ngu.group(1) if ngu else "vi"
        nhan = NHAN_GD[ngu]
        G["X02"] = bool(re.search(nhan, o["n0"], re.I)) and bool(re.search(nhan, sau["n"], re.I))
        chi["X02"] = [o["n0"], sau["n"]]
        G["X04"] = sau["t"] != o["t0"]; G["X03"] = sau["n"] != o["n0"]; G["X05"] = sau["kt"]
        G["X08"] = o["r0"] is None or abs((sau["r"] or 0) - o["r0"]) <= 1
        G["X14"] = sau["m"] != o["m0"]; chi["X14"] = [o["m0"], sau["m"]]
        pg.reload(wait_until="load")
        G["X06"] = pg.evaluate("document.documentElement.dataset.theme||'dark'") == sau["t"]
        pg.goto(url_khac, wait_until="load")
        G["X07"] = pg.evaluate("document.documentElement.dataset.theme||'dark'") == sau["t"]
        pg.evaluate("localStorage.removeItem('otl-theme')")
    h = (SITE / url.split("/apple/", 1)[1].split("#")[0]).read_text(encoding="utf-8")   # en/index.html đọc đúng bản dịch
    head = h[:h.find("</head>")]
    i_s = head.find("otl-theme"); i_c = head.find('rel="stylesheet"')
    G["X15"] = 0 <= i_s < (i_c if i_c >= 0 else 10 ** 9)
    ctx.close()
    for th, m in (("dark", "X10"), ("light", "X11")):
        c = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme=th); p = c.new_page(); p.goto(url, wait_until="load")
        G[m] = (p.evaluate("document.documentElement.dataset.theme||'dark'")) == th; c.close()
    hh = {}
    for th in ("light", "dark"):
        c = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme=th)
        c.add_init_script(f"try{{localStorage.setItem('otl-theme','{th}')}}catch(e){{}}")
        p = c.new_page(); p.goto(url, wait_until="load"); K.lot(p, 900, 20); hh[th] = p.evaluate("document.documentElement.scrollHeight"); c.close()
    G["X09"] = abs(hh["light"] - hh["dark"]) <= 0.01 * max(hh.values()); chi["X09"] = hh
    c = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="light", is_mobile=True, has_touch=True)
    c.add_init_script("try{if(!sessionStorage.getItem('x')){localStorage.setItem('otl-theme','light');sessionStorage.setItem('x',1)}}catch(e){}")
    p = c.new_page(); p.goto(url, wait_until="load")
    nut = p.query_selector("[aria-controls='mobile-menu']"); G["X12"] = None
    if nut and nut.is_visible():
        nut.click(); p.wait_for_timeout(300)
        t = p.query_selector("#mobile-menu [data-theme-toggle]")
        if t and t.is_visible():
            t0 = p.evaluate("document.documentElement.dataset.theme||'dark'"); t.click(); p.wait_for_timeout(250)
            G["X12"] = p.evaluate("document.documentElement.dataset.theme||'dark'") != t0
        else:
            G["X12"] = False
    c.close()
    return G, chi


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in SITE.glob("*.html"))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    sv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE.parent)))
    threading.Thread(target=sv.serve_forever, daemon=True).start()
    srv = f"http://127.0.0.1:{sv.server_address[1]}/apple/"
    KQ = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
        for n in names:
            url = srv + n + ".html"
            G, chi = {}, {}
            for th in ("light", "dark"):
                g, c = cham_theme(b, url, th); G.update(g); chi.update(c)
            g, c = cham_x(b, url, srv + ("about.html" if n != "about" else "index.html")); G.update(g); chi.update(c)
            for m, _, _ in TC:
                G.setdefault(m, None)
            ap = [v for v in G.values() if v is not None]
            KQ[n] = {"G": G, "chi": chi, "diem": round(10 * sum(map(bool, ap)) / len(ap), 2), "dat": f"{sum(map(bool, ap))}/{len(ap)}"}
            print(f"{n:14s} {KQ[n]['dat']}  ✗ {[m for m, v in G.items() if v is False]}", flush=True)
        b.close()
    sv.shutdown()
    diem = round(sum(k["diem"] for k in KQ.values()) / len(KQ), 2)
    truot = Counter(m for k in KQ.values() for m, v in k["G"].items() if v is False)
    print(f"\nĐIỂM SÁNG/TỐI: {diem}/10  ({len(KQ)} trang × {len(TC)} tiêu chí)")
    for m, nh, mo in TC:
        if truot[m]:
            vd = [n for n in KQ if KQ[n]["G"].get(m) is False]
            print(f"  ✗ {m} {mo}: trượt {truot[m]} trang — vd {vd[:3]} {str(KQ[vd[0]]['chi'].get(m, ''))[:170]}")
    (Path(__file__).parent / "cham_sangtoi_ket_qua.json").write_text(json.dumps(
        {"diem": diem, "so_tieu_chi": len(TC), "tieu_chi": TC, "trang": KQ}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    sys.exit(0 if diem >= 10 else 1)
