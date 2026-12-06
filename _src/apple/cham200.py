"""Chấm bản demo apple/ theo ≥ 200 tiêu chí (Claude 06/12/2026, Thành: "chấm toàn bộ trang web trên 200 tiêu chí,
sửa sao cho toàn bộ lên 10/10 điểm"). Gồm 56 tiêu chí của cham50.py + 8 nhóm mới:
  F bảo mật & chống chép / chống bot AI · G nhiều cỡ màn hình · H HTML & ARIA chuẩn · I SEO sâu · J hiệu năng sâu
  K nội dung & thiết kế · L trải nghiệm · M toàn website.
Điểm trang = 10 × đạt / áp dụng; điểm web = trung bình mọi trang. 10/10 = mọi tiêu chí đạt trên mọi trang.
Chạy:  python cham200.py   |   python cham200.py index otl-30
Kết quả: cham200_ket_qua.json + bảng tóm tắt."""
import json, re, sys, functools, threading, http.server, socketserver
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright
import cham50 as C50
import kiem as K

sys.stdout.reconfigure(encoding="utf-8")
SITE = K.SITE
GOC = SITE.parent
WEB = "https://tcl-da.github.io/otl-web-demo/apple/"
NAM = "2026"

TC = list(C50.TC) + [
    # F — bảo mật, chống chép, chống bot AI (Thành 06/12: "ko tải 3d, ko copy, ko chụp… kể cả AI khác")
    ("F01", "F", "Chữ trên trang không bôi đen chọn được (user-select)"),
    ("F02", "F", "Chặn chuột phải"),
    ("F03", "F", "Chặn sao chép (copy) ngoài ô nhập"),
    ("F04", "F", "Chặn cắt (cut) ngoài ô nhập"),
    ("F05", "F", "Chặn kéo ảnh ra ngoài"),
    ("F06", "F", "Chặn Ctrl+S (lưu trang)"),
    ("F07", "F", "Chặn Ctrl+P (in)"),
    ("F08", "F", "Chặn Ctrl+U (xem nguồn)"),
    ("F09", "F", "Chặn F12"),
    ("F10", "F", "Chặn Ctrl+Shift+I / J / C"),
    ("F11", "F", "Chặn Ctrl+A / Ctrl+C ngoài ô nhập"),
    ("F12", "F", "In ra trang trắng (@media print)"),
    ("F13", "F", "Che màn khi bấm PrintScreen"),
    ("F14", "F", "Che màn khi chuẩn bị in (beforeprint)"),
    ("F15", "F", "Làm mờ trang khi chuyển sang ứng dụng / tab khác (chống công cụ chụp)"),
    ("F16", "F", "Ô nhập vẫn gõ, chọn, sao chép bình thường"),
    ("F17", "F", "meta robots có noai"),
    ("F18", "F", "meta robots có noimageai"),
    ("F19", "F", "Trang không trỏ tới file 3D tải được (.glb/.gltf/.stp/.obj/.ipt…)"),
    ("F20", "F", "Không có href javascript:"),
    ("F21", "F", "Không lộ khoá / token (AWS, Google, OpenAI, GitHub, Slack)"),
    ("F22", "F", "Không trình xử lý sự kiện viết thẳng trong thẻ (onclick=…)"),
    ("F23", "F", "Script ngoài chỉ qua https"),
    ("F24", "F", "iframe có title và chỉ nguồn https"),
    ("F25", "F", "Có meta referrer an toàn"),
    ("F26", "F", "Không document.write"),
    # G — nhiều cỡ màn hình
    ("G01", "G", "Không tràn ngang ở 320 px"),
    ("G02", "G", "Không tràn ngang ở 360 px"),
    ("G03", "G", "Không tràn ngang ở 375 px"),
    ("G04", "G", "Không tràn ngang ở 414 px"),
    ("G05", "G", "Không tràn ngang ở 768 px"),
    ("G06", "G", "Không tràn ngang ở 834 px"),
    ("G07", "G", "Không tràn ngang ở 1024 px"),
    ("G08", "G", "Không tràn ngang ở 1280 px"),
    ("G09", "G", "Không tràn ngang ở 1920 px"),
    ("G10", "G", "Không tràn ngang ở 2560 px"),
    ("G11", "G", "Vùng chạm ≥ 24 px ở 360 px"),
    ("G12", "G", "Vùng chạm ≥ 24 px ở 768 px (máy tính bảng)"),
    ("G13", "G", "Chữ ≥ 12 px ở 320 px"),
    ("G14", "G", "Ô nhập ≥ 16 px ở 360 px"),
    ("G15", "G", "Ảnh không bị méo tỉ lệ ở 390 px"),
    ("G16", "G", "Ảnh không bị méo tỉ lệ ở 1440 px"),
    ("G17", "G", "Thanh cố định không chiếm quá 25 % màn điện thoại"),
    ("G18", "G", "Màn 1440: nội dung không dãn quá 1600 px chiều ngang chữ"),
    # H — HTML & ARIA chuẩn
    ("H01", "H", "Có <!doctype html>"),
    ("H02", "H", "Không thẻ lỗi thời (center, font, marquee…)"),
    ("H03", "H", "Nút <button> có type"),
    ("H04", "H", "Không lồng phần tử bấm trong nhau (a trong a / button)"),
    ("H05", "H", "Không tiêu đề rỗng"),
    ("H06", "H", "Không liên kết chết href=\"#\" hoặc rỗng"),
    ("H07", "H", "Liên kết neo #id trỏ tới phần tử có thật"),
    ("H08", "H", "Không tabindex dương"),
    ("H09", "H", "Phần tử aria-hidden không chứa thứ bấm được"),
    ("H10", "H", "role ARIA hợp lệ"),
    ("H11", "H", "Thuộc tính aria-* hợp lệ"),
    ("H12", "H", "label for trỏ đúng ô nhập"),
    ("H13", "H", "aria-labelledby / describedby / controls trỏ đúng id"),
    ("H14", "H", "Hộp thoại có tên đọc được"),
    ("H15", "H", "Không accesskey"),
    ("H16", "H", "Video tự chạy đều tắt tiếng + playsinline"),
    ("H17", "H", "Bảng dữ liệu có ô tiêu đề th"),
    ("H18", "H", "ul/ol chỉ chứa li"),
    ("H19", "H", "alt ảnh không phải tên file"),
    ("H20", "H", "alt ảnh ≤ 150 ký tự"),
    ("H21", "H", "Đúng một <title>, một mô tả, một canonical"),
    ("H22", "H", "Ô email / điện thoại đúng type"),
    ("H23", "H", "Ô tên / email / điện thoại có autocomplete"),
    ("H24", "H", "dl chỉ chứa dt/dd (hoặc div bọc)"),
    ("H25", "H", "Không id rỗng hoặc có dấu cách"),
    ("H26", "H", "Nút bật/tắt có aria-pressed hoặc aria-expanded"),
    # I — SEO sâu
    ("I01", "I", "og:url trùng canonical"),
    ("I02", "I", "Có og:type"),
    ("I03", "I", "Có og:site_name"),
    ("I04", "I", "Có og:locale vi_VN"),
    ("I05", "I", "og:image là URL https tuyệt đối"),
    ("I06", "I", "File og:image có thật"),
    ("I07", "I", "twitter:card = summary_large_image"),
    ("I08", "I", "canonical https tuyệt đối, đúng trang"),
    ("I09", "I", "Tiêu đề có thương hiệu OTL"),
    ("I10", "I", "h1 có nội dung ≥ 4 ký tự"),
    ("I11", "I", "Mô tả khác tiêu đề"),
    ("I12", "I", "JSON-LD có Organization"),
    ("I13", "I", "JSON-LD có WebPage"),
    ("I14", "I", "Trang sản phẩm có JSON-LD Product (tên, ảnh, hãng)"),
    ("I15", "I", "≥ 5 liên kết nội bộ"),
    ("I16", "I", "Không nofollow liên kết nội bộ"),
    ("I17", "I", "Trang có trong sitemap.xml"),
    ("I18", "I", "Không noindex"),
    ("I19", "I", "Tên file trang chữ thường, không dấu cách"),
    ("I20", "I", "h1 không trùng trang khác"),
    ("I21", "I", "Ảnh nội dung có alt có chữ ≥ 95 %"),
    ("I22", "I", "Mô tả không cắt cụt giữa từ"),
    # J — hiệu năng sâu
    ("J01", "J", "Số phần tử DOM ≤ 3000"),
    ("J02", "J", "Độ sâu DOM ≤ 32"),
    ("J03", "J", "JS tải lần đầu ≤ 600 KB"),
    ("J04", "J", "CSS ≤ 150 KB"),
    ("J05", "J", "Ảnh lớn nhất tải lần đầu ≤ 500 KB"),
    ("J06", "J", "FCP < 1,8 s"),
    ("J07", "J", "TTFB < 600 ms"),
    ("J08", "J", "Tổng thời gian chặn (TBT) < 200 ms"),
    ("J09", "J", "Không tác vụ dài > 250 ms khi tải"),
    ("J10", "J", "Phông chữ ≤ 4 file"),
    ("J11", "J", "Request bên thứ ba ≤ 6"),
    ("J12", "J", "CSS/JS nội bộ có mã phiên bản ?v= (chống cache cũ)"),
    ("J13", "J", "Ảnh LCP không tải lười"),
    ("J14", "J", "Ảnh có decoding=async ≥ 90 %"),
    ("J15", "J", "Điện thoại: tải lần đầu ≤ 3 MB"),
    ("J16", "J", "Điện thoại: LCP < 2,5 s"),
    ("J17", "J", "Điện thoại: CLS < 0,1"),
    ("J18", "J", "Điện thoại: ≤ 60 request"),
    ("J19", "J", "Không ảnh quá khổ (> 3× chỗ hiển thị, điện thoại)"),
    ("J20", "J", "Không request trùng URL"),
    # K — nội dung & thiết kế
    ("K01", "K", "Chân trang ghi năm " + NAM),
    ("K02", "K", "Có tên công ty ở chân trang"),
    ("K03", "K", "Không dấu cách trước dấu câu"),
    ("K04", "K", "Không chữ Việt mất dấu (may rang, ca phe…)"),
    ("K05", "K", "Dòng chữ đoạn văn ≤ 95 ký tự ở 1440"),
    ("K06", "K", "Không căn đều hai bên (justify)"),
    ("K07", "K", "Không đoạn văn dài viết HOA toàn bộ"),
    ("K08", "K", "Giãn dòng đoạn văn ≥ 1,4"),
    ("K09", "K", "≤ 3 họ phông chữ"),
    ("K10", "K", "Nút không đổ bóng (luật OTL)"),
    ("K11", "K", "Nút không hiệu ứng kính mờ (luật OTL)"),
    ("K12", "K", "Không chữ trắng trên nền trắng / đen trên đen (tối)"),
    ("K13", "K", "Không lặp từ liền nhau (\"của của\")"),
    ("K14", "K", "Không chuỗi giữ chỗ (xxx, ???, …@example)"),
    ("K15", "K", "Có lời kêu gọi Nhận báo giá"),
    ("K16", "K", "Ảnh nội dung ≥ 1 trên trang"),
    # L — trải nghiệm
    ("L01", "L", "Logo dẫn về trang chủ"),
    ("L02", "L", "Liên kết bỏ qua là phần tử focus đầu tiên"),
    ("L03", "L", "Menu điện thoại mở bằng nút, đóng bằng Esc"),
    ("L04", "L", "Đóng menu xong focus quay lại nút mở"),
    ("L05", "L", "Chọn giao diện tối được nhớ sau khi tải lại"),
    ("L06", "L", "Nút Nhận báo giá thấy ngay ở thanh trên (máy tính)"),
    ("L07", "L", "Có đường liên hệ (support / quote) ở chân trang"),
    ("L08", "L", "Đánh dấu trang hiện tại trong menu (aria-current)"),
    ("L09", "L", "Cuộn mượt tắt khi người dùng giảm chuyển động"),
    ("L10", "L", "Liên kết ngoài mở tab mới"),
    # M — toàn website (chấm một lần, áp cho mọi trang)
    ("M01", "M", "robots.txt chặn GPTBot"),
    ("M02", "M", "robots.txt chặn ClaudeBot / anthropic-ai"),
    ("M03", "M", "robots.txt chặn CCBot"),
    ("M04", "M", "robots.txt chặn Google-Extended"),
    ("M05", "M", "robots.txt chặn PerplexityBot"),
    ("M06", "M", "robots.txt chặn Bytespider"),
    ("M07", "M", "robots.txt chặn Applebot-Extended / meta-externalagent"),
    ("M08", "M", "robots.txt vẫn cho máy tìm kiếm thường"),
    ("M09", "M", "robots.txt khai báo Sitemap"),
    ("M10", "M", "sitemap.xml đúng chuẩn, URL https"),
    ("M11", "M", "Thư mục web không còn file 3D .glb/.gltf công khai"),
    ("M12", "M", "Có trang 404 riêng"),
    ("M13", "M", "Có apple-touch-icon 180 px"),
    ("M14", "M", "Mọi trang trong sitemap đều tồn tại"),
]
assert len(TC) >= 200, len(TC)

BV = r"""()=>{const R={},d=document,H=d.documentElement;const p=d.querySelector('main p')||d.body;
 const fire=(el,e)=>{el.dispatchEvent(e);return e.defaultPrevented};
 R.sel=['userSelect','webkitUserSelect'].some(k=>getComputedStyle(p)[k]==='none');
 R.ctx=fire(p,new MouseEvent('contextmenu',{bubbles:true,cancelable:true}));
 R.copy=fire(p,new Event('copy',{bubbles:true,cancelable:true}));R.cut=fire(p,new Event('cut',{bubbles:true,cancelable:true}));
 const im=d.querySelector('main img')||d.querySelector('img');R.drag=im?fire(im,new Event('dragstart',{bubbles:true,cancelable:true})):true;
 const k=(key,o)=>fire(p,new KeyboardEvent('keydown',Object.assign({key,bubbles:true,cancelable:true},o||{})));
 R.ks=k('s',{ctrlKey:true});R.kp=k('p',{ctrlKey:true});R.ku=k('u',{ctrlKey:true});R.f12=k('F12');
 R.dev=k('I',{ctrlKey:true,shiftKey:true})&&k('J',{ctrlKey:true,shiftKey:true})&&k('C',{ctrlKey:true,shiftKey:true});
 R.ka=k('a',{ctrlKey:true})&&k('c',{ctrlKey:true});
 R.print=[...d.styleSheets].some(s=>{try{return [...s.cssRules].some(r=>r.media&&/print/.test(r.media.mediaText)&&/display:\s*none/.test(r.cssText))}catch(e){return false}});
 dispatchEvent(new KeyboardEvent('keyup',{key:'PrintScreen',bubbles:true}));R.prtsc=H.classList.contains('bv-den');H.classList.remove('bv-den');
 dispatchEvent(new Event('beforeprint'));R.bprint=H.classList.contains('bv-den');dispatchEvent(new Event('afterprint'));H.classList.remove('bv-den');
 Object.defineProperty(d,'hidden',{configurable:true,get:()=>true});d.dispatchEvent(new Event('visibilitychange'));R.mo=H.classList.contains('bv-mo');
 Object.defineProperty(d,'hidden',{configurable:true,get:()=>false});d.dispatchEvent(new Event('visibilitychange'));R.mo=R.mo&&!H.classList.contains('bv-mo');
 const inp=d.querySelector('input:not([type=hidden]):not([type=checkbox]):not([type=radio]),textarea');
 R.inp=!inp||(getComputedStyle(inp).userSelect!=='none'&&!fire(inp,new KeyboardEvent('keydown',{key:'c',ctrlKey:true,bubbles:true,cancelable:true}))&&!fire(inp,new Event('copy',{bubbles:true,cancelable:true})));
 const mt=n=>d.querySelector('meta[name="'+n+'"]')?.content||'';R.noai=/\bnoai\b/.test(mt('robots'));R.noimg=/noimageai/.test(mt('robots'));R.noindex=/noindex/.test(mt('robots'));
 R.ref=/^(no-referrer|strict-origin|strict-origin-when-cross-origin|same-origin|origin)$/.test(mt('referrer'));
 R.f3d=[...d.querySelectorAll('[src],[href],[data-glb],[data-src]')].map(e=>e.getAttribute('src')||e.getAttribute('href')||e.getAttribute('data-glb')||e.getAttribute('data-src')||'').filter(u=>/\.(glb|gltf|stl|stp|step|obj|fbx|ipt|iam|3mf)(\?|#|$)/i.test(u)).slice(0,4);
 R.jsh=[...d.querySelectorAll('a[href^="javascript:" i]')].length;
 R.ext_js=[...d.querySelectorAll('script[src]')].map(s=>s.getAttribute('src')).filter(u=>/^\/\/|^http:/.test(u));
 R.ifr=[...d.querySelectorAll('iframe')].filter(f=>!f.title||(f.src&&!/^https:|^about:/.test(f.src))).length;
 return R}"""

HT = r"""()=>{const R={},d=document,q=s=>[...d.querySelectorAll(s)];const vis=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';
 const lim=a=>a.slice(0,4);
 R.btn=lim(q('button:not([type])').map(b=>b.className+' «'+b.textContent.trim().slice(0,16)+'»'));
 R.nest=lim(q('a a,a button,button a,button button,a input,button input').map(e=>e.outerHTML.slice(0,60)));
 R.h_rong=lim(q('h1,h2,h3,h4,h5,h6').filter(h=>!h.textContent.trim()&&!h.querySelector('img[alt]')&&!(h.hasAttribute('data-f')&&!vis(h))).map(h=>h.outerHTML.slice(0,60)));
 R.a_chet=lim(q('a').filter(a=>{const h=a.getAttribute('href');return h!==null&&(h===''||h==='#')}).map(a=>a.outerHTML.slice(0,60)));
 R.neo=lim(q('a[href^="#"]').map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!d.getElementById(decodeURIComponent(h.slice(1)))));
 R.tabpos=q('[tabindex]').filter(e=>+e.getAttribute('tabindex')>0).length;
 const FOC='a[href],button:not([disabled]),input:not([type=hidden]),select,textarea,[tabindex]:not([tabindex="-1"])';
 R.ah=lim(q('[aria-hidden="true"]').filter(e=>!e.closest('[hidden],[inert]')&&(e.matches(FOC)||[...e.querySelectorAll(FOC)].some(x=>vis(x)))).map(e=>e.outerHTML.slice(0,60)));
 const ROLES='alert alertdialog application article banner button cell checkbox columnheader combobox complementary contentinfo definition dialog directory document feed figure form grid gridcell group heading img link list listbox listitem log main marquee math menu menubar menuitem menuitemcheckbox menuitemradio meter navigation none note option presentation progressbar radio radiogroup region row rowgroup rowheader scrollbar search searchbox separator slider spinbutton status switch tab table tablist tabpanel term textbox timer toolbar tooltip tree treegrid treeitem'.split(' ');
 R.role=lim(q('[role]').map(e=>e.getAttribute('role')).filter(r=>r.split(/\s+/).some(x=>!ROLES.includes(x))));
 const ARIA='activedescendant atomic autocomplete busy checked colcount colindex colspan controls current describedby description details disabled errormessage expanded flowto haspopup hidden invalid keyshortcuts label labelledby level live modal multiline multiselectable orientation owns placeholder posinset pressed readonly relevant required roledescription rowcount rowindex rowspan selected setsize sort valuemax valuemin valuenow valuetext'.split(' ');
 const bad=new Set();q('*').forEach(e=>{for(const a of e.attributes)if(a.name.startsWith('aria-')&&!ARIA.includes(a.name.slice(5)))bad.add(a.name)});R.aria=[...bad].slice(0,4);
 R.lfor=lim(q('label[for]').map(l=>l.htmlFor).filter(i=>!d.getElementById(i)));
 R.idref=lim(q('[aria-labelledby],[aria-describedby],[aria-controls]').flatMap(e=>['aria-labelledby','aria-describedby','aria-controls'].flatMap(a=>(e.getAttribute(a)||'').split(/\s+/).filter(Boolean))).filter(i=>!d.getElementById(i)));
 R.dlg=lim(q('dialog,[role=dialog],[role=alertdialog]').filter(e=>!(e.getAttribute('aria-label')||e.getAttribute('aria-labelledby'))).map(e=>e.outerHTML.slice(0,60)));
 R.ak=q('[accesskey]').length;
 R.vid=q('video[autoplay]').filter(v=>!(v.muted||v.hasAttribute('muted'))||!v.hasAttribute('playsinline')).length;
 R.th=q('table:not([role=presentation]):not([role=none])').filter(t=>!t.querySelector('th')).length;
 R.ul=lim(q('ul,ol').filter(l=>[...l.children].some(c=>!/^(LI|SCRIPT|TEMPLATE)$/.test(c.tagName))).map(l=>l.className));
 R.altf=lim(q('img[alt]').map(i=>i.alt).filter(a=>/\.(jpe?g|png|webp|gif)\b|^(IMG|DSC|PXL)[_-]?\d/i.test(a)));
 R.altd=q('img[alt]').filter(i=>i.alt.length>150).length;
 R.mot=[d.head.querySelectorAll('title').length,d.querySelectorAll('meta[name=description]').length,d.querySelectorAll('link[rel=canonical]').length];
 R.itype=lim(q('input').filter(i=>{const n=(i.name+' '+i.id+' '+i.autocomplete).toLowerCase();return (/mail/.test(n)&&i.type!=='email')||(/(phone|tel|sdt|dien-thoai)/.test(n)&&i.type!=='tel')}).map(i=>i.name||i.id));
 R.iac=lim(q('input').filter(i=>{const n=(i.name+' '+i.id).toLowerCase();return /(^|[-_ ])(name|ten|ho-ten|email|mail|phone|tel|sdt|company|cong-ty)/.test(n)&&!i.getAttribute('autocomplete')}).map(i=>i.name||i.id));
 R.dl=q('dl').filter(l=>[...l.children].some(c=>!/^(DT|DD|DIV|SCRIPT|TEMPLATE)$/.test(c.tagName))).length;
 R.idx=q('[id]').filter(e=>!e.id.trim()||/\s/.test(e.id)).length;
 R.tog=lim(q('button').filter(b=>vis(b)&&/^(true|false)$/.test(b.dataset.on||'')&&!b.hasAttribute('aria-pressed')&&!b.hasAttribute('aria-expanded')).map(b=>b.className));
 // SEO
 const m=n=>d.querySelector('meta[name="'+n+'"],meta[property="'+n+'"]')?.getAttribute('content')||'';
 R.ogurl=m('og:url');R.ogtype=m('og:type');R.ogsite=m('og:site_name');R.oglocale=m('og:locale');R.ogimg=m('og:image');R.twc=m('twitter:card');
 R.canon=d.querySelector('link[rel=canonical]')?.href||'';R.title=d.title;R.desc=m('description');
 R.h1=(d.querySelector('h1')?.textContent||'').trim();
 R.ld=q('script[type="application/ld+json"]').flatMap(s=>{try{const j=JSON.parse(s.textContent);return Array.isArray(j)?j:[j]}catch(e){return []}});
 const here=location.origin;const ints=q('a[href]').filter(a=>a.href.startsWith(here));R.nint=ints.length;R.nof=ints.filter(a=>/nofollow/.test(a.rel)).length;
 const cimg=q('main img').filter(i=>i.getBoundingClientRect().width>80);R.altok=cimg.length?cimg.filter(i=>i.alt.trim()||i.closest('a[aria-label],button[aria-label]')).length/cimg.length:1;
 // nội dung
 const ft=d.querySelector('footer');const ftt=ft?ft.innerText:'';R.nam=ftt.includes('""" + NAM + r"""');R.cty=/Công ty|OTL/.test(ftt);
 const T=d.body.innerText;
 R.cham=lim((T.match(/[^\s\d] +[,.;:!?](?=\s|$)/g)||[]));
 R.matdau=lim((T.match(/\b(may rang|ca phe|nhiet do|san pham|thiet bi|lien he|bao gia)\b/gi)||[]));
 R.lap=lim((T.match(/(?<![\p{L}\d])([\p{L}]{2,})[ \u00a0]+\1(?![\p{L}\d])/giu)||[]).filter(x=>!/^(từng|từ|dần|ngày|rất|nhiều|lần|mỗi|đều|lâu|xa|gần|sâu|chầm|nhanh|thường)\s/i.test(x)));
 R.giu=lim((T.match(/\bxxx+\b|\?\?\?|@example\.|lorem|placeholder/gi)||[]));
 R.bg=!!q('a[href*="quote.html"]').length;
 R.nimg=q('main form').length?null:q('main img').length+q('main canvas').length;
 return R}"""

TK = r"""()=>{const R={},d=document,q=s=>[...d.querySelectorAll(s)];const vis=e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('[hidden]')};
 const P=q('main p').filter(vis);
 R.dong=P.filter(p=>{const c=getComputedStyle(p);return p.innerText.length>120&&p.getBoundingClientRect().width/(parseFloat(c.fontSize)*0.5)>95}).map(p=>Math.round(p.getBoundingClientRect().width)+'px «'+p.innerText.slice(0,20)+'»').slice(0,3);
 R.just=q('main p,main li').filter(e=>vis(e)&&getComputedStyle(e).textAlign==='justify').length;
 R.hoa=P.filter(p=>getComputedStyle(p).textTransform==='uppercase'&&p.innerText.length>60).length;
 R.gd=P.filter(p=>{const c=getComputedStyle(p);const lh=c.lineHeight==='normal'?1.2:parseFloat(c.lineHeight)/parseFloat(c.fontSize);return p.innerText.length>80&&lh<1.4}).map(p=>'«'+p.innerText.slice(0,20)+'»').slice(0,3);
 const fam=new Set();q('body *').forEach(e=>{if(!vis(e)||!e.childNodes.length)return;if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))return;fam.add(getComputedStyle(e).fontFamily.split(',')[0].replace(/["']/g,'').trim().toLowerCase())});R.fam=[...fam];
 const B=q('button,.btn,a[class*=btn],[role=button]').filter(vis);
 R.bong=B.filter(b=>{const s=getComputedStyle(b).boxShadow;return s&&s!=='none'}).map(b=>b.className).slice(0,4);
 R.kinh=B.filter(b=>{const c=getComputedStyle(b);return (c.backdropFilter&&c.backdropFilter!=='none')||(c.webkitBackdropFilter&&c.webkitBackdropFilter!=='none')}).map(b=>b.className).slice(0,4);
 const rgb=s=>(s.match(/[\d.]+/g)||[]).map(Number);
 R.trung=[];q('main *').forEach(e=>{if(!vis(e)||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>1))return;const c=getComputedStyle(e);let x=e,bg=null;while(x){const b=getComputedStyle(x);const v=rgb(b.backgroundColor);if(b.backgroundImage!=='none')return;if(v.length>=3&&(v[3]===undefined||v[3]>0.9)){bg=v;break}x=x.parentElement}if(!bg)return;const f=rgb(c.color);if(Math.abs(f[0]-bg[0])+Math.abs(f[1]-bg[1])+Math.abs(f[2]-bg[2])<24)R.trung.push(e.tagName+' «'+e.textContent.trim().slice(0,16)+'»')});R.trung=R.trung.slice(0,3);
 R.meo=q('img').filter(i=>{if(!vis(i)||!i.naturalWidth)return false;const c=getComputedStyle(i);if(/cover|contain|none|scale-down/.test(c.objectFit))return false;const r=i.getBoundingClientRect();if(r.width<40||r.height<40)return false;return Math.abs((r.width/r.height)/(i.naturalWidth/i.naturalHeight)-1)>0.03}).map(i=>i.getAttribute('src')).slice(0,3);
 R.rong=q('main p').filter(p=>vis(p)&&p.getBoundingClientRect().width>1600).length;
 // UX
 const logo=d.querySelector('header a[href$="index.html"],header a[href="./"],header a[href="/"],header .logo');R.logo=!!logo;
 const fn=location.pathname.split('/').pop();R.cur=q('header a[href],nav a[href],footer a[href]').some(a=>a.getAttribute('href')===fn)?!!q('header [aria-current],nav [aria-current],footer [aria-current]').length:null;
 R.cta=!!q('header a[href*="quote.html"]').filter(vis).length;
 const ft=d.querySelector('footer');R.lh=!!(ft&&ft.querySelector('a[href*="support.html"],a[href*="quote.html"],a[href^="mailto:"],a[href^="tel:"]'));
 R.ngoai=q('a[href^="http"]').filter(a=>!a.href.startsWith(location.origin)&&!a.closest('[hidden]')).filter(a=>a.target!=='_blank').map(a=>a.href).slice(0,3);
 return R}"""

PERF = r"""()=>new Promise(res=>{let tbt=0,maxt=0,cls=0,lcp=0,lcpEl=null;
 try{new PerformanceObserver(l=>l.getEntries().forEach(e=>{tbt+=Math.max(0,e.duration-50);maxt=Math.max(maxt,e.duration)})).observe({type:'longtask',buffered:true})}catch(e){}
 new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)cls+=e.value})).observe({type:'layout-shift',buffered:true});
 new PerformanceObserver(l=>{const e=l.getEntries();const x=e[e.length-1];lcp=x.startTime;lcpEl=x.element}).observe({type:'largest-contentful-paint',buffered:true});
 setTimeout(()=>{const rs=performance.getEntriesByType('resource');const nav=performance.getEntriesByType('navigation')[0]||{};
  const fcp=(performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime||0;const sz=r=>r.encodedBodySize||r.decodedBodySize||0;
  const isJs=r=>r.initiatorType==='script'||/\.m?js(\?|$)/.test(r.name);const isCss=r=>/\.css(\?|$)/.test(r.name);const isImg=r=>r.initiatorType==='img'||/\.(webp|jpe?g|png|avif|gif|svg)(\?|$)/.test(r.name);
  const inl=[...document.scripts].filter(s=>!s.src).reduce((a,s)=>a+s.textContent.length,0);
  const urls=rs.map(r=>r.name.split('#')[0]);const dup=urls.filter((u,i)=>urls.indexOf(u)!==i);
  let depth=0;const walk=(e,k)=>{if(k>depth)depth=k;for(const c of e.children)walk(c,k+1)};walk(document.documentElement,1);
  const img=[...document.images].filter(i=>i.currentSrc&&i.getBoundingClientRect().width);
  res({dom:document.getElementsByTagName('*').length,depth,js:rs.filter(isJs).reduce((a,r)=>a+sz(r),0)+inl,css:rs.filter(isCss).reduce((a,r)=>a+sz(r),0)+[...document.querySelectorAll('style')].reduce((a,s)=>a+s.textContent.length,0),
   imgmax:Math.max(0,...rs.filter(isImg).map(sz)),fcp,ttfb:nav.responseStart||0,tbt,maxt,font:rs.filter(r=>/\.(woff2?|ttf|otf)(\?|$)|fonts\.gstatic/.test(r.name)).length,
   tp:rs.filter(r=>!r.name.startsWith(location.origin)).length,lcpLazy:!!(lcpEl&&lcpEl.tagName==='IMG'&&lcpEl.loading==='lazy'),
   dec:img.length?img.filter(i=>i.decoding==='async').length/img.length:1,bytes:rs.reduce((a,r)=>a+sz(r),0),n:rs.length+1,cls,lcp,dup:[...new Set(dup)].slice(0,3),
   khong:img.filter(i=>{const r=i.getBoundingClientRect();return i.naturalWidth>r.width*devicePixelRatio*3&&i.naturalWidth>800&&r.width>40}).map(i=>i.getAttribute('src')+' '+i.naturalWidth+'/'+Math.round(i.getBoundingClientRect().width)).slice(0,3)})},1800)})"""

TRAN = r"""()=>{const W=innerWidth;if(document.documentElement.scrollWidth<=W+1)return [];const o=[];document.querySelectorAll('body *').forEach(e=>{const r=e.getBoundingClientRect();if(r.right>W+1&&r.width&&getComputedStyle(e).position!=='fixed'&&!e.closest('[hidden],.mnav'))o.push(e.tagName+'.'+(typeof e.className==='string'?e.className.slice(0,24):'')+' '+Math.round(r.right))});return o.slice(0,3)}"""
CODINH = r"""()=>{let h=0;document.querySelectorAll('body *').forEach(e=>{const c=getComputedStyle(e);if((c.position==='fixed'||c.position==='sticky')&&!e.closest('[hidden]')&&e.getClientRects().length){const r=e.getBoundingClientRect();if(r.top<=1&&r.bottom>0&&r.width>innerWidth*0.6)h=Math.max(h,r.bottom)}});return h/innerHeight}"""

KHOA_RE = re.compile(r"AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z\-_]{35}|sk-[A-Za-z0-9]{32,}|ghp_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,}")
SP = ("otl-", "od-", "ab-")
SP_KHAC = {"silo", "cyclone", "destoner", "afterburner"}


def tinh(n):
    h = (SITE / f"{n}.html").read_text(encoding="utf-8")
    khong_script = re.sub(r"<script\b.*?</script>", "", h, flags=re.S | re.I)
    ss = re.findall(r'<(?:link[^>]+rel="stylesheet"[^>]+href|script[^>]+src)="([^"]+)"', h)
    return {
        "doctype": h.lstrip().lower().startswith("<!doctype html>"),
        "cu": re.findall(r"<(center|font|marquee|blink|frameset|big|strike|tt)\b", khong_script, re.I)[:3],
        "onx": re.findall(r"<[a-z][^>]*\son[a-z]+\s*=", khong_script, re.I)[:3],
        "dw": "document.write" in h,
        "khoa": KHOA_RE.findall(h)[:2],
        "ver": [u for u in ss if not re.match(r"https?:|//", u) and "?v=" not in u][:3],
    }


def toan_web():
    rb = (GOC / "robots.txt").read_text(encoding="utf-8") if (GOC / "robots.txt").exists() else ""
    khoi = {}
    for blk in re.split(r"\n\s*\n", rb):
        uas = re.findall(r"(?im)^user-agent:\s*(.+)$", blk)
        dis = re.findall(r"(?im)^disallow:\s*(\S*)", blk)
        for u in uas:
            khoi[u.strip().lower()] = "/" in dis
    chan = lambda *b: all(khoi.get(x.lower()) for x in b)
    urls, sm_ok = [], False
    try:
        t = ET.parse(GOC / "sitemap.xml").getroot()
        urls = [e.text for e in t.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        sm_ok = bool(urls) and all(u.startswith("https://") for u in urls)
    except Exception:
        pass
    ton = all((SITE / u.split("/apple/")[1]).exists() for u in urls if "/apple/" in u and u.endswith(".html"))
    ic = SITE / "img" / "apple-touch-icon.png"
    try:
        from PIL import Image
        ic_ok = ic.exists() and Image.open(ic).size == (180, 180)
    except Exception:
        ic_ok = False
    return {
        "M01": chan("GPTBot"), "M02": chan("ClaudeBot", "anthropic-ai"), "M03": chan("CCBot"), "M04": chan("Google-Extended"),
        "M05": chan("PerplexityBot"), "M06": chan("Bytespider"), "M07": chan("Applebot-Extended", "meta-externalagent"),
        "M08": khoi.get("*") is False, "M09": bool(re.search(r"(?im)^sitemap:\s*https://", rb)), "M10": sm_ok,
        "M11": not [p for p in SITE.rglob("*") if p.suffix.lower() in (".glb", ".gltf")],
        "M12": (GOC / "404.html").exists(), "M13": ic_ok, "M14": ton,
    }, urls


def cham_them(n, b, srv, sm_urls):
    url = f"{srv}/apple/{n}.html"
    G, chi = {}, {}
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page(); pg.goto(url, wait_until="load")
    P = pg.evaluate(PERF)
    Hh = pg.evaluate(HT)
    Tk = pg.evaluate(TK)
    Bv = pg.evaluate(BV)
    meo1440 = Tk["meo"]
    # L02 focus đầu tiên, L05 nhớ giao diện tối
    pg.keyboard.press("Tab")
    l02 = pg.evaluate("()=>{const a=document.activeElement;return !!a&&a.tagName==='A'&&(a.classList.contains('skip')||/^#main/.test(a.getAttribute('href')||''))}")
    l05 = None
    t = pg.query_selector("[data-theme-toggle]")
    if t and t.is_visible():
        truoc = pg.evaluate("document.documentElement.dataset.theme||''")
        t.click(); pg.wait_for_timeout(150)
        sau = pg.evaluate("document.documentElement.dataset.theme||''")
        pg.reload(wait_until="load")
        l05 = truoc != sau and pg.evaluate("document.documentElement.dataset.theme||''") == sau
    # G — tràn ngang nhiều cỡ (máy tính)
    tran = {}
    for k, w in (("G05", 768), ("G06", 834), ("G07", 1024), ("G08", 1280), ("G09", 1920), ("G10", 2560)):
        pg.set_viewport_size({"width": w, "height": 900}); pg.wait_for_timeout(120)
        tran[k] = pg.evaluate(TRAN)
    pg.set_viewport_size({"width": 768, "height": 1024}); pg.wait_for_timeout(120)
    D768 = pg.evaluate(C50.DT)
    ctx.close()
    # điện thoại
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = ctx.new_page(); pg.goto(url, wait_until="load")
    Pm = pg.evaluate(PERF)
    K.lot(pg, 600, 40)
    meo390 = pg.evaluate(TK)["meo"]
    codinh = pg.evaluate(CODINH)
    # L03/L04 menu
    l03 = l04 = None
    nut = pg.query_selector("[aria-controls='mobile-menu'],.menu-btn,[data-menu]")
    if nut and nut.is_visible():
        pg.evaluate("scrollTo(0,0)"); nut.click(); pg.wait_for_timeout(250)
        mo = pg.evaluate("()=>{const m=document.getElementById('mobile-menu');return !!m&&!m.hidden}")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(250)
        dong = pg.evaluate("()=>{const m=document.getElementById('mobile-menu');return !!m&&m.hidden}")
        l03 = mo and dong
        l04 = pg.evaluate("(s)=>document.activeElement===document.querySelector(s)", "[aria-controls='mobile-menu'],.menu-btn,[data-menu]")
    for k, w in (("G01", 320), ("G02", 360), ("G03", 375), ("G04", 414)):
        pg.set_viewport_size({"width": w, "height": 800}); pg.wait_for_timeout(120)
        tran[k] = pg.evaluate(TRAN)
    pg.set_viewport_size({"width": 360, "height": 800}); pg.wait_for_timeout(120)
    D360 = pg.evaluate(C50.DT)
    pg.set_viewport_size({"width": 320, "height": 700}); pg.wait_for_timeout(120)
    D320 = pg.evaluate(C50.DT)
    ctx.close()
    # reduced motion: cuộn mượt phải tắt
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    pg = ctx.new_page(); pg.goto(url, wait_until="load")
    l09 = pg.evaluate("getComputedStyle(document.documentElement).scrollBehavior!=='smooth'")
    ctx.close()
    S = tinh(n)
    can = WEB + f"{n}.html"
    sp = n.startswith(SP) or n in SP_KHAC
    types = {x.get("@type") for x in Hh["ld"] if isinstance(x, dict)}
    prod = [x for x in Hh["ld"] if isinstance(x, dict) and x.get("@type") == "Product"]
    og_file = Hh["ogimg"].split("/apple/", 1)[1] if "/apple/" in Hh["ogimg"] else ""
    G.update({
        "F01": Bv["sel"], "F02": Bv["ctx"], "F03": Bv["copy"], "F04": Bv["cut"], "F05": Bv["drag"], "F06": Bv["ks"], "F07": Bv["kp"],
        "F08": Bv["ku"], "F09": Bv["f12"], "F10": Bv["dev"], "F11": Bv["ka"], "F12": Bv["print"], "F13": Bv["prtsc"], "F14": Bv["bprint"],
        "F15": Bv["mo"], "F16": Bv["inp"], "F17": Bv["noai"], "F18": Bv["noimg"], "F19": not Bv["f3d"], "F20": Bv["jsh"] == 0,
        "F21": not S["khoa"], "F22": not S["onx"], "F23": not Bv["ext_js"], "F24": Bv["ifr"] == 0, "F25": Bv["ref"], "F26": not S["dw"],
        **{k: not v for k, v in tran.items()},
        "G11": not D360["cham"], "G12": not D768["cham"], "G13": not D320["chu_nho"], "G14": not D360["o16"],
        "G15": not meo390, "G16": not meo1440, "G17": codinh <= 0.25, "G18": Tk["rong"] == 0,
        "H01": S["doctype"], "H02": not S["cu"], "H03": not Hh["btn"], "H04": not Hh["nest"], "H05": not Hh["h_rong"], "H06": not Hh["a_chet"],
        "H07": not Hh["neo"], "H08": Hh["tabpos"] == 0, "H09": not Hh["ah"], "H10": not Hh["role"], "H11": not Hh["aria"], "H12": not Hh["lfor"],
        "H13": not Hh["idref"], "H14": not Hh["dlg"], "H15": Hh["ak"] == 0, "H16": Hh["vid"] == 0, "H17": Hh["th"] == 0, "H18": not Hh["ul"],
        "H19": not Hh["altf"], "H20": Hh["altd"] == 0, "H21": Hh["mot"] == [1, 1, 1], "H22": not Hh["itype"], "H23": not Hh["iac"],
        "H24": Hh["dl"] == 0, "H25": Hh["idx"] == 0, "H26": not Hh["tog"],
        "I01": bool(Hh["ogurl"]) and Hh["ogurl"] == Hh["canon"] == can, "I02": bool(Hh["ogtype"]), "I03": bool(Hh["ogsite"]),
        "I04": Hh["oglocale"] == {"en": "en_US", "fr": "fr_FR", "pt": "pt_PT", "es": "es_ES", "ar": "ar_AE"}.get(n.split("/")[0], "vi_VN"), "I05": Hh["ogimg"].startswith("https://"), "I06": bool(og_file) and (SITE / og_file).exists(),
        "I07": Hh["twc"] == "summary_large_image", "I08": Hh["canon"] == can, "I09": "OTL" in Hh["title"], "I10": len(Hh["h1"]) >= 4,
        "I11": Hh["desc"].strip() != Hh["title"].strip(), "I12": "Organization" in types, "I13": "WebPage" in types,
        "I14": None if not sp else bool(prod) and all(x.get("name") and x.get("image") and x.get("brand") for x in prod),
        "I15": Hh["nint"] >= 5, "I16": Hh["nof"] == 0, "I17": can in sm_urls, "I18": not Bv["noindex"], "I19": n == n.lower() and " " not in n,
        "I20": None, "I21": Hh["altok"] >= 0.95, "I22": not re.search(r"\w…$", Hh["desc"]) or Hh["desc"].endswith((".", "…")),
        "J01": P["dom"] <= 3000, "J02": P["depth"] <= 32, "J03": P["js"] <= 600_000, "J04": P["css"] <= 150_000, "J05": P["imgmax"] <= 500_000,
        "J06": P["fcp"] < 1800, "J07": P["ttfb"] < 600, "J08": P["tbt"] < 200, "J09": P["maxt"] <= 250, "J10": P["font"] <= 4,
        "J11": P["tp"] <= 6, "J12": not S["ver"], "J13": not P["lcpLazy"], "J14": P["dec"] >= 0.9, "J15": Pm["bytes"] <= 3_000_000,
        "J16": Pm["lcp"] < 2500, "J17": Pm["cls"] < 0.1, "J18": Pm["n"] <= 60, "J19": not Pm["khong"], "J20": not P["dup"],
        "K01": Hh["nam"], "K02": Hh["cty"], "K03": not Hh["cham"], "K04": not Hh["matdau"], "K05": not Tk["dong"], "K06": Tk["just"] == 0,
        "K07": Tk["hoa"] == 0, "K08": not Tk["gd"], "K09": len(Tk["fam"]) <= 3, "K10": not Tk["bong"], "K11": not Tk["kinh"],
        "K12": not Tk["trung"], "K13": not Hh["lap"], "K14": not Hh["giu"], "K15": Hh["bg"], "K16": None if Hh["nimg"] is None else Hh["nimg"] >= 1,
        "L01": Tk["logo"], "L02": l02, "L03": l03, "L04": l04, "L05": l05, "L06": Tk["cta"], "L07": Tk["lh"], "L08": Tk["cur"], "L09": l09,
        "L10": not Tk["ngoai"],
    })
    chi.update({"F19": Bv["f3d"], "F21": S["khoa"], "F22": S["onx"], "F23": Bv["ext_js"], **{k: v for k, v in tran.items() if v},
                "G11": D360["cham"], "G12": D768["cham"], "G13": D320["chu_nho"], "G14": D360["o16"], "G15": meo390, "G16": meo1440,
                "G17": round(codinh, 2), "H02": S["cu"], "H03": Hh["btn"], "H04": Hh["nest"], "H05": Hh["h_rong"], "H06": Hh["a_chet"], "H07": Hh["neo"],
                "H09": Hh["ah"], "H10": Hh["role"], "H11": Hh["aria"], "H12": Hh["lfor"], "H13": Hh["idref"], "H14": Hh["dlg"], "H18": Hh["ul"],
                "H19": Hh["altf"], "H21": Hh["mot"], "H22": Hh["itype"], "H23": Hh["iac"], "H26": Hh["tog"], "I01": [Hh["ogurl"], Hh["canon"]],
                "I06": Hh["ogimg"], "I10": Hh["h1"], "I21": round(Hh["altok"], 2), "I22": Hh["desc"][-30:],
                "J01": P["dom"], "J02": P["depth"], "J03": P["js"], "J04": P["css"], "J05": P["imgmax"], "J06": round(P["fcp"]), "J07": round(P["ttfb"]),
                "J08": round(P["tbt"]), "J09": round(P["maxt"]), "J10": P["font"], "J11": P["tp"], "J12": S["ver"], "J14": round(P["dec"], 2),
                "J15": Pm["bytes"], "J16": round(Pm["lcp"]), "J17": round(Pm["cls"], 3), "J18": Pm["n"], "J19": Pm["khong"], "J20": P["dup"],
                "K03": Hh["cham"], "K04": Hh["matdau"], "K05": Tk["dong"], "K08": Tk["gd"], "K09": Tk["fam"], "K10": Tk["bong"], "K11": Tk["kinh"],
                "K12": Tk["trung"], "K13": Hh["lap"], "K14": Hh["giu"], "L10": Tk["ngoai"]})
    return G, chi, Hh["h1"]


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in SITE.glob("*.html"))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    sv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(GOC)))
    threading.Thread(target=sv.serve_forever, daemon=True).start()
    srv = f"http://127.0.0.1:{sv.server_address[1]}"
    css = "".join(p.read_text(encoding="utf-8", errors="ignore") for p in SITE.glob("*.css"))
    css += (SITE / "index.html").read_text(encoding="utf-8", errors="ignore")
    giam = "prefers-reduced-motion" in css
    M, sm_urls = toan_web()
    smap = (GOC / "sitemap.xml").exists() and (GOC / "robots.txt").exists()
    KQ, tit, des, h1s = {}, {}, {}, {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-renderer-backgrounding", "--disable-background-timer-throttling"])
        for n in names:
            G, chi, t, d = C50.cham(n, b, srv)
            G["B15"], G["C13"] = giam, smap
            G2, chi2, h1 = cham_them(n, b, srv, sm_urls)
            G.update(G2); chi.update(chi2); G.update(M)
            KQ[n] = {"G": G, "chi": chi}; tit[n] = t; des[n] = d; h1s[n] = h1
            ap = [v for v in G.values() if v is not None]
            print(f"{n:14s} {sum(ap)}/{len(ap)}  ✗ {[m for m, v in G.items() if v is False]}", flush=True)
        b.close()
    sv.shutdown()
    # h1 chỉ so trong CÙNG một thứ tiếng: tên máy (OTL-30) giống nhau giữa bản vi / en / ar là đúng, không phải trùng
    ngu = lambda n: n.split("/")[0] if "/" in n else "vi"
    ct, cd, ch = Counter(tit.values()), Counter(des.values()), Counter((ngu(n), h) for n, h in h1s.items())
    for n in KQ:
        g = KQ[n]["G"]
        g["C03"] = ct[tit[n]] == 1
        g["C04"] = bool(des[n]) and cd[des[n]] == 1
        g["I20"] = ch[(ngu(n), h1s[n])] == 1
        ap = [v for v in g.values() if v is not None]
        KQ[n]["diem"] = round(10 * sum(ap) / len(ap), 2)
        KQ[n]["dat"] = f"{sum(ap)}/{len(ap)}"
    diem = round(sum(k["diem"] for k in KQ.values()) / len(KQ), 2)
    truot = Counter(m for k in KQ.values() for m, v in k["G"].items() if v is False)
    print(f"\nĐIỂM WEB: {diem}/10  ({len(KQ)} trang × {len(TC)} tiêu chí)")
    for m, nh, mo in TC:
        if truot[m]:
            vd = [n for n in KQ if KQ[n]["G"][m] is False]
            print(f"  ✗ {m} {mo}: trượt {truot[m]} trang — vd {vd[:4]} {str(KQ[vd[0]]['chi'].get(m, ''))[:160]}")
    (Path(__file__).parent / "cham200_ket_qua.json").write_text(json.dumps(
        {"diem": diem, "so_tieu_chi": len(TC), "tieu_chi": TC, "trang": KQ}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    sys.exit(0 if diem >= 10 else 1)
