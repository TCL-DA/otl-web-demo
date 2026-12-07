// phoi3d.js — kịch bản phối màu + phiếu yêu cầu sơn PDF (Claude 07/12/2026).
// Thành 07/12: khách chọn sẵn các màu (vd inox xước + sơn xanh đen + sơn đen nhám) → hệ thống tự phối các màu đó
// lên 3 vùng sơn thành ít nhất 5 kịch bản, xem được từng kịch bản bằng ảnh render; khách chốt → xuất PDF cho đội kỹ thuật:
// chi tiết nào sơn màu gì, có ảnh render. Ảnh = ghép lớp Cycles (mau3d.js), không phải ảnh chụp WebGL.
// Phiếu PDF luôn tiếng Việt (người đọc là đội kỹ thuật OTL), thể thức văn bản VN, chữ và nét đen (chỉ ảnh có màu).
(() => {
const BASE = new URL('.', document.currentScript.src).href;
const root = document.querySelector('.x3d');
const ST = window.OTL3D || {};
if (!root || !ST.boLop) return;
const sec = root.closest('section') || document;
const kb = sec.querySelector('.x3d-kb');
if (!kb) return;
const luoi = kb.querySelector('.x3d-kb-luoi'), tb = kb.querySelector('.x3d-kb-tb');
const nutTao = kb.querySelector('.x3d-kb-tao'), nutPdf = kb.querySelector('.x3d-kb-pdf');
const TU = ST.TU;

const hexM = m => m.tuy || m.son.hex, htM = m => (m.tuy ? 'tron' : m.son.ht || 'tron');
const khoa = m => (m.tuy ? 't' + m.tuy.slice(1).toLowerCase() : m.son.k);
const ngan = m => (m.tuy ? `${TU.tuy} ${m.tuy.toUpperCase()}` : m.son.k === 'otl' ? TU.otlTen : `${m.son.ma} · ${ST.tenMau(m.son.hex, m.son.nhom)}`);
function baoTin(s) { tb.hidden = !s; tb.textContent = s || ''; }

// ---------------------------------------------------------------- bảng phối 1–4 màu → 10 kịch bản trên 12 chi tiết ngoại quan
// Thành 07/12: khách chọn ra 1–4 màu, hệ thống tự phối lên máy sao cho đẹp nhất, 10 kịch bản.
// Cách chấm: mẫu bố cục (vai trò từng chi tiết: H màu chủ đạo, S màu khung / kết cấu, A màu nhấn, D màu nhấn thứ hai)
// × mọi cách gán màu vào vai trò; điểm = tỉ lệ diện tích gần 60-30-10 + màu hợp vai trò (S trầm, H nhiều sắc,
// A tương phản độ sáng với H) + màu đầu tiên khách chọn chiếm diện tích lớn nhất + mẫu ưu tiên. Lấy 10 cách khác nhau tốt nhất.
// Chi tiết: 0 thân + trống, 1 mặt gang, 2 phễu, 3 khay nguội, 4 xi-lanh, 5 khung đế, 6 quạt nguội, 7 cyclone,
// 8 hộp điều khiển, 9 vỏ tủ điện, 10 cửa tủ điện, 11 ống thoát khói (tách khỏi thân máy 07/12 —
// ống nối thân với cyclone nên mang cùng vai trò với cyclone).
const MAU_BO = [
  [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1], [0, 2, 2, 0, 2, 1, 1, 1, 2, 1, 2], [0, 2, 0, 1, 2, 1, 1, 0, 1, 1, 0],
  [0, 0, 0, 2, 2, 1, 1, 0, 2, 1, 1], [0, 2, 0, 0, 2, 0, 0, 0, 2, 0, 2], [0, 0, 0, 1, 2, 1, 1, 0, 2, 1, 1],
  [0, 1, 2, 2, 1, 1, 1, 0, 1, 1, 2], [0, 2, 0, 0, 2, 1, 1, 1, 3, 3, 3], [1, 2, 1, 1, 2, 0, 0, 0, 2, 0, 0],
  [0, 3, 3, 0, 2, 1, 1, 1, 2, 1, 2], [0, 2, 3, 0, 2, 1, 1, 3, 2, 1, 3], [1, 2, 1, 1, 2, 1, 1, 0, 2, 1, 1],
].map(b => [...b, b[7]]);
const TI_LE = { 2: [0.65, 0.35], 3: [0.6, 0.3, 0.1], 4: [0.5, 0.25, 0.15, 0.1] };
function oklab(hex) {
  const [r, g, b] = ST.lin(hex);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  const A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
  return { L: 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, C: Math.hypot(A, B) };
}
function hoanVi(a) { return a.length <= 1 ? [a] : a.flatMap((x, i) => hoanVi([...a.slice(0, i), ...a.slice(i + 1)]).map(p => [x, ...p])); }
// vai trò → ô màu khi bảng phối ít màu hơn số vai trò: A về S, D về A (hoặc S)
const oVaiTro = (r, k) => (r < k ? r : r === 3 ? (k >= 3 ? 2 : 1) : 1);
function phoiMau(bang) {
  const k = bang.length, DT = ST.CT.map(c => c.a || 1), tong = DT.reduce((a, b) => a + b, 0);
  const tc = bang.map(m => oklab(hexM(m)));
  const Cmax = Math.max(...tc.map(t => t.C), 0.02), dL = Math.max(...tc.map(t => t.L)) - Math.min(...tc.map(t => t.L)) || 1;
  const ra = [];
  MAU_BO.forEach((bo, t) => hoanVi([...Array(k).keys()]).forEach(p => {
    // p[o] = màu (chỉ số bảng phối) đặt vào ô vai trò o
    const gan = bo.map(r => p[oVaiTro(r, k)]);
    if (new Set(gan).size < k) return;                                   // màu nào khách chọn cũng phải có mặt
    const dt = bang.map((_, i) => gan.reduce((a, g, j) => a + (g === i ? DT[j] : 0), 0) / tong);
    const xep = [...dt].sort((a, b) => b - a);
    let diem = xep.reduce((a, x, i) => a + Math.abs(x - TI_LE[k][i]), 0) * 2;
    const H = tc[p[0]], S = tc[p[1]];
    diem += (1 - H.C / Cmax) * 0.6 + (S.C / Cmax) * 0.5 + S.L * 0.3;
    if (k >= 3) diem += (1 - Math.abs(tc[p[2]].L - H.L) / dL) * 0.4;
    if (dt[0] < Math.max(...dt) - 1e-9) diem += 0.25;
    diem += t * 0.02;
    ra.push({ gan, t, diem });
  }));
  ra.sort((a, b) => a.diem - b.diem);
  const chon = [], da = new Set(), moiMau = new Map();
  for (const lan of [2, 99]) for (const x of ra) {
    const ma = x.gan.join('');
    if (chon.length >= 10 || da.has(ma) || (moiMau.get(x.t) || 0) >= lan) continue;
    da.add(ma); moiMau.set(x.t, (moiMau.get(x.t) || 0) + 1); chon.push(x);
  }
  return chon.map(x => ({ mau: x.gan.map(i => bang[i]), xi: ST.xi.k, t: x.t }));
}
// 1 màu: chỉ một cách sơn → các kịch bản khác nhau ở màu xi chi tiết inox
const motMau = m => ST.MAU.xi.map(x => ({ mau: ST.CT.map(() => m), xi: x.k, t: -1 }));

let KB = [], BANG = [];
const giong = sc => ST.so === 4 && sc.xi === ST.xi.k && sc.mau.every((m, i) => khoa(m) === khoa(ST.mauCT[i]));
function danhDau() {
  luoi.querySelectorAll('.x3d-kb-the').forEach((b, i) => {
    const on = !!KB[i] && giong(KB[i]);
    b.setAttribute('aria-pressed', String(on));
    b.querySelector('em').textContent = on ? TU.dung : '';
  });
}
ST.sauDoi = danhDau;

// bảng phối: chip màu (bấm để bỏ), nút thêm màu đang chọn ở bảng Màu sơn
const hopChip = kb.querySelector('.x3d-kb-chip'), nutThem = kb.querySelector('.x3d-kb-them');
const mauDangChon = () => (ST.tuy ? { son: { ...ST.SON.get('otl'), k: 'tuy', ht: 'tron' }, tuy: ST.tuy } : { son: ST.son });
function veBang() {
  if (!hopChip) return;
  hopChip.replaceChildren(...BANG.map((m, i) => {
    const b = document.createElement('button'), dot = document.createElement('i'), x = document.createElement('span');
    b.type = 'button'; dot.style.background = hexM(m); x.textContent = '×'; x.setAttribute('aria-hidden', 'true');
    b.append(dot, ngan(m), x);
    b.title = `${TU.bo} ${ngan(m)}`; b.setAttribute('aria-label', b.title);
    b.addEventListener('click', () => { BANG.splice(i, 1); veBang(); });
    return b;
  }));
  if (!BANG.length) { const p = document.createElement('span'); p.className = 'x3d-kb-rong'; p.textContent = TU.trong; hopChip.append(p); }
  if (nutThem) nutThem.disabled = BANG.length >= 4;
}
nutThem?.addEventListener('click', () => {
  const m = mauDangChon();
  if (BANG.some(x => khoa(x) === khoa(m))) { baoTin(TU.co); return; }
  if (BANG.length >= 4) { baoTin(TU.du4); return; }
  BANG.push(m); baoTin(''); veBang();
});
veBang();

async function veThe(cv, sc) {
  const B = await ST.boLop('truoc', 800, undefined, 4, ST.XI.get(sc.xi), sc.mau);
  const g = cv.getContext('2d'), out = g.createImageData(cv.width, cv.height);
  ST.ghepN(B[0], B[1], out);
  g.putImageData(out, 0, 0);
}
const tenCT = () => [...root.querySelectorAll('.x3d-ctiet button[data-c] span')].map(e => e.textContent.trim());
function taoKB() {
  if (!BANG.length) {                     // chưa thêm màu nào → lấy các màu đang phối trên máy (tối đa 4)
    const co = new Set();
    for (const m of ST.so === 4 ? ST.mauCT : ST.mau.slice(0, ST.so)) if (!co.has(khoa(m)) && co.size < 4) { co.add(khoa(m)); BANG.push(m); }
    veBang();
  }
  baoTin(BANG.length === 1 ? TU.mot : '');
  KB = BANG.length === 1 ? motMau(BANG[0]) : phoiMau(BANG);
  const ten = tenCT();
  luoi.replaceChildren(...KB.map((sc, i) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'x3d-kb-the';
    const cv = document.createElement('canvas'); cv.width = 800; cv.height = 450;
    const tde = document.createElement('b');
    tde.append(`${TU.kb} ${i + 1} · ${sc.t < 0 ? TU.xi[sc.xi] : TU.mb[sc.t]}`, document.createElement('em'));
    const ul = document.createElement('ul');
    const nhom = new Map();
    sc.mau.forEach((m, c) => { const k = khoa(m); if (!nhom.has(k)) nhom.set(k, [m, []]); nhom.get(k)[1].push(ten[c]); });
    for (const [m, ds] of nhom.values()) {
      const li = document.createElement('li'), dot = document.createElement('i');
      dot.style.background = hexM(m);
      li.append(dot, `${ngan(m)}: ${ds.join(', ')}`);
      ul.append(li);
    }
    const goi = document.createElement('small'); goi.textContent = TU.ap;
    b.append(cv, tde, ul, goi);
    b.addEventListener('click', () => {
      ST.apPhoi(4, sc.mau, sc.xi);
      root.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    veThe(cv, sc).catch(() => {});
    return b;
  }));
  luoi.hidden = false;
  danhDau();
}
nutTao?.addEventListener('click', taoKB);

// ---------------------------------------------------------------- mã cấu hình trong link: #phoi=3~M2089A~M7050W~M6090WS~xuoc
// từng chi tiết: #phoi=4~<màu chi tiết 1>~…~<màu chi tiết 12>~xi
const soMau = so => (so === 4 ? ST.CT.length : so);
function maCauHinh() { return ['phoi=' + ST.so, ...(ST.so === 4 ? ST.mauCT : ST.mau.slice(0, ST.so)).map(khoa), ST.xi.k].join('~'); }
function docMa(s) {
  const p = decodeURIComponent(s).replace(/^#?phoi=/, '').split('~');
  const so = +p[0];
  if (![1, 2, 3, 4].includes(so) || (so === 4 && !ST.CT.length)) return false;
  const n = soMau(so);
  // link cũ trước 07/12 chỉ có 11 chi tiết (ống thoát khói nằm trong thân máy) → ống lấy màu thân
  if (so === 4 && p.length === n + 1) { p.splice(n, 0, p[1]); }
  if (p.length !== n + 2) return false;
  const mau = p.slice(1, n + 1).map(k => (/^t[0-9a-f]{6}$/.test(k)
    ? { son: { ...ST.SON.get('otl'), k: 'tuy', ht: 'tron' }, tuy: '#' + k.slice(1) } : ST.SON.has(k) ? { son: ST.SON.get(k) } : null));
  if (mau.some(m => !m)) return false;
  while (mau.length < 3) mau.push(mau[0]);
  ST.apPhoi(so, mau, p[n + 1]);
  return true;
}
if (/^#phoi=/.test(location.hash) && docMa(location.hash)) root.scrollIntoView({ block: 'start' });

// ---------------------------------------------------------------- phiếu PDF
const VUNG_VI = ['Thân máy', 'Mặt trước và phễu', 'Khung, cyclone, tủ điện'];
const GOC_VI = { truoc: 'Mặt trước', 'sau-trai': 'Phía sau, bên trái', 'chi-tiet': 'Mặt gang và cửa xả' };
const CTY = {
  ten: 'CÔNG TY TNHH CÔNG NGHIỆP OTL',
  dong: ['Văn phòng: Số 44, Đường N5, KP Tân Phước, P. Tân Bình, TP Dĩ An, Bình Dương',
    'Nhà máy: 398/33 ĐT743B, Ấp Đông Thành, P. Tân Đông Hiệp, TP Dĩ An, Bình Dương',
    'Điện thoại / Zalo / WhatsApp: +84 936 198 938 · Email: otlpro.com@gmail.com · Web: www.otlpro.com'],
};
const NB = ' ';
const napJs = src => new Promise((ok, loi) => {
  const s = document.createElement('script');
  s.src = src; s.onload = ok; s.onerror = () => loi(new Error(src));
  document.head.append(s);
});
const b64 = buf => {
  const u = new Uint8Array(buf); let s = '';
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
};
const layTep = (f, kieu) => fetch(BASE + f).then(r => { if (!r.ok) throw new Error(f); return kieu === 'json' ? r.json() : r.arrayBuffer(); });
const tenXiVi = k => (ST.MAU.xi.find(x => x.k === k) || {}).ten || k;
function tenMauVi(m) {
  if (m.tuy) return { ma: 'Tự chọn ' + m.tuy.toUpperCase(), ten: 'màu tự chọn (không có mã hãng)', ht: 'sơn trơn' };
  if (m.son.k === 'otl') return { ma: 'OTL', ten: 'đen nhám OTL (màu máy thật)', ht: 'sơn trơn' };
  // tên mô tả tiếng Việt (bảng chữ vi), không phụ thuộc thứ tiếng của trang
  return { ma: m.son.ma, ten: tenViet(m.son.hex, m.son.nhom), ht: m.son.ht === 'san' ? 'sơn sần' : 'sơn trơn' };
}
function tenViet(hex, nhom) {
  const tv = ST.MAU.tu.vi, [t, b] = ST.loaiMau(hex);
  let s = tv.w[t] + (b ? ' ' + tv[b] : '');
  if (nhom === 'kim') s += ' ' + tv.kim;
  return s;
}

async function xuatPdf() {
  nutPdf.disabled = true;
  baoTin(TU.dangpdf);
  try {
    if (!window.jspdf) await napJs('https://cdn.jsdelivr.net/npm/jspdf@2.5.2/dist/jspdf.umd.min.js');
    const [ct, ...font] = await Promise.all([layTep('chi_tiet_otl30.json', 'json'),
      ...['Regular', 'Bold', 'Italic', 'BoldItalic'].map(f => layTep(`font/Tinos-${f}.ttf`))]);
    const anh = [];
    for (const f of ST.figs) {
      const B = await ST.boLop(f.dataset.goc, 1920);
      const cv = document.createElement('canvas'); cv.width = 1920; cv.height = 1080;
      const g = cv.getContext('2d'), out = g.createImageData(1920, 1080);
      ST.ghepN(B[0], B[1], out); g.putImageData(out, 0, 0);
      anh.push([f.dataset.goc, cv.toDataURL('image/jpeg', 0.88)]);
    }
    const doc = new window.jspdf.jsPDF({ unit: 'mm', format: 'a4', compress: true });
    ['normal', 'bold', 'italic', 'bolditalic'].forEach((k, i) => {
      const n = `Tinos-${k}.ttf`;
      doc.addFileToVFS(n, b64(font[i])); doc.addFont(n, 'Tinos', k);
    });
    vePhieu(doc, ct, anh);
    const d = new Date(), p2 = n => String(n).padStart(2, '0');
    doc.save(`OTL-30_phieu-yeu-cau-son_${String(d.getFullYear()).slice(2)}${p2(d.getMonth() + 1)}${p2(d.getDate())}-${p2(d.getHours())}${p2(d.getMinutes())}.pdf`);
    baoTin(TU.xongpdf);
  } catch (e) {
    baoTin(TU.loipdf);
  } finally {
    nutPdf.disabled = false;
  }
}
nutPdf?.addEventListener('click', xuatPdf);

// dàn trang: A4, lề NĐ 30 (trên 20, dưới 20, trái 30, phải 15 mm), Tinos (tương đương Times New Roman), chữ đen
function vePhieu(doc, ct, anh) {
  const ML = 30, MR = 15, W = 210 - ML - MR, DAY = 297 - 20 - 9, PT = 0.3528;
  let y = 20;
  const muc = [];
  const font = (st, sz) => { doc.setFont('Tinos', st); doc.setFontSize(sz); };
  const rong = s => doc.getTextWidth(s);
  // giữ cụm: số + đơn vị, Màu/Hình + số, cụm ngắn trong ngoặc
  const giu = s => s.normalize('NFC')
    .replace(/\(([^()]{1,60})\)/g, (m, t) => (t.split(' ').length <= 5 ? '(' + t.replace(/ /g, NB) + ')' : m))
    .replace(/(\d[\d.,]*) (kg|mm|cm|%|màu|chi tiết|ảnh|trang|vùng)(?=[\s.,;:)]|$)/g, (m, n, u) => n + NB + u.replace(/ /g, NB))
    .replace(/(Màu|Hình|Kịch bản|Vùng|Trang|Mục) (\d+)/g, '$1' + NB + '$2');
  function tach(s, w) {                       // từ dài hơn ô → ngắt sau dấu / hoặc -
    if (rong(s) <= w) return [s];
    const p = s.split(s.includes('~') ? /(?<=~)/ : /(?<=[/-])/), ra = [''];
    for (const x of p) { if (ra[ra.length - 1] && rong(ra[ra.length - 1] + x) > w) ra.push(''); ra[ra.length - 1] += x; }
    return ra;
  }
  // đoạn = chuỗi, hoặc mảng [chữ, kiểu] (vd tên cụm đậm + danh sách thường trong cùng một đoạn); '\n' = xuống dòng cứng
  // trả về các dòng, mỗi dòng là mảng từ {t, st}
  function boc(s, w, st0, sz) {
    const doan2 = typeof s === 'string' ? [[s, st0]] : s;
    const hang = [[]];
    for (const [t, st] of doan2) {
      giu(t).split('\n').forEach((p, i) => {
        if (i) hang.push([]);
        p.split(' ').filter(Boolean).forEach(x => { font(st, sz); tach(x, w).forEach(t2 => hang[hang.length - 1].push({ t: t2, st, w: rong(t2) })); });
      });
    }
    font('normal', sz);
    const sp = rong(' ');
    const dai = d => d.reduce((a, x, i) => a + x.w + (i ? sp : 0), 0);
    const ra = [];
    for (const tu of hang) {
      const dong = [];
      for (const x of tu) {
        const l = dong[dong.length - 1];
        if (l && dai([...l, x]) <= w) l.push(x); else dong.push([x]);
      }
      // chống mồ côi: dòng cuối chỉ 1 từ hoặc ≤ 12 ký tự → kéo từ cuối dòng trên xuống
      for (let k = 0; k < 3 && dong.length >= 2; k++) {
        const cuoi = dong[dong.length - 1], tren = dong[dong.length - 2];
        if (cuoi.length >= 2 && cuoi.map(x => x.t).join(' ').length > 12) break;
        if (tren.length <= 2 || dai([tren[tren.length - 1], ...cuoi]) > w) break;
        cuoi.unshift(tren.pop());
      }
      ra.push(...(dong.length ? dong : [[]]));
    }
    ra.dai = dai; ra.sp = sp;
    return ra;
  }
  function veDong(l, x, yy, sz, sp) {
    l.forEach((t, i) => { font(t.st, sz); doc.text(t.t, x, yy); x += t.w + (i < l.length - 1 ? sp : 0); });
  }
  const trangMoi = () => { doc.addPage(); y = 20; };
  const can = h => { if (y + h > DAY) trangMoi(); };
  function doan(s, o = {}) {
    const sz = o.sz || 13, st = o.st || 'normal', lt = o.lt || 0, w = W - lt, lh = sz * PT * 1.32;
    const d = boc(s, w, st, sz);
    if (d.length <= 3) can(d.length * lh);
    d.forEach((l, i) => {
      if (i && d.length - i === 2) can(2 * lh); else can(lh);   // không để 1 dòng cuối đoạn sang trang mới
      y += lh * 0.78;
      const x = o.can === 'giua' ? ML + (W - d.dai(l)) / 2 : ML + lt;
      veDong(l, x, y, sz, d.sp);
      y += lh * 0.22;
    });
    y += o.sau ?? 1.6;
  }
  function tieuDe(s) {                          // mục La Mã: in hoa đậm, không đứng một mình cuối trang
    can(30); y += 2.5;
    muc.push([s, doc.getNumberOfPages()]);
    doan(s, { st: 'bold', sz: 13, sau: 1.2 });
  }
  function bang(cot, dau, hang, sz = 11) {
    const lh = sz * PT * 1.28, pad = 1.6;
    const veHang = (o, st) => {
      const d = o.map((s, i) => boc(typeof s === 'string' ? s : s, cot[i] - 2 * pad, st, sz));
      const h = Math.max(...d.map(x => x.length)) * lh + 2 * pad;
      return [d, h];
    };
    const ve = (o, st) => {
      const [d, h] = veHang(o, st);
      let x = ML;
      doc.setDrawColor(0); doc.setLineWidth(0.2);
      d.forEach((dl, i) => {
        doc.rect(x, y, cot[i], h);
        dl.forEach((l, j) => veDong(l, x + pad, y + pad + lh * (j + 0.78), sz, dl.sp));
        x += cot[i];
      });
      y += h;
    };
    can(veHang(dau, 'bold')[1] + veHang(hang[0], 'normal')[1]);
    ve(dau, 'bold');
    for (const o of hang) {
      if (y + veHang(o, 'normal')[1] > DAY) { trangMoi(); ve(dau, 'bold'); }
      ve(o, 'normal');
    }
    y += 3;
  }

  const bay = new Date(), p2 = n => String(n).padStart(2, '0');
  const ngay = `ngày ${p2(bay.getDate())} tháng ${p2(bay.getMonth() + 1)} năm ${bay.getFullYear()}`;
  const so = `${String(bay.getFullYear()).slice(2)}${p2(bay.getMonth() + 1)}${p2(bay.getDate())}-${p2(bay.getHours())}${p2(bay.getMinutes())}`;
  // cụm ngoại quan (t = cụm bên trong: buồng đốt, tấm lắp tủ điện — không theo phiếu); VUNG = các dòng màu của phiếu
  const tatCa = JSON.parse(root.dataset.files || '[]').filter(d => d.f !== '15-ca-phe');
  const maCum = f => (/^\d\do$/.test(f) ? f : f.slice(0, 2));
  // phần tách theo vật liệu (ống thoát khói trong cụm 02) → dòng riêng; danh sách chi tiết ở khoá <mã cụm>o
  tatCa.slice().forEach(d => Object.values(d.m || {}).forEach(i =>
    tatCa.push({ f: d.f.slice(0, 2) + 'o', n: ST.CT[i].ten, v: d.v, c: i })));
  const cum = tatCa.filter(d => !d.t), TRONG = tatCa.filter(d => d.t);
  const mauV = [0, 1, 2].map(z => ST.mau[[0, ST.so === 1 ? 0 : 1, ST.so === 3 ? 2 : 0][z]]);
  const VUNG = ST.so === 1 ? [{ ten: 'Toàn máy', cum, m: ST.mau[0] }]
    : ST.so === 4 ? ST.CT.map((c, i) => ({ ten: `Chi tiết ${i + 1} – ${c.ten}`, cum: cum.filter(d => (d.c || 0) === i), m: ST.mauCT[i] }))
      : [1, 2, 3].map(z => ({ ten: `Vùng ${z} – ${VUNG_VI[z - 1]}`, cum: cum.filter(d => (d.v || 1) === z), m: mauV[z - 1] }));
  const kbSo = KB.findIndex(giong);
  doc.setProperties({ title: 'Phiếu yêu cầu sơn màu máy rang OTL-30', author: 'Công ty TNHH Công Nghiệp OTL', subject: 'Phối màu sơn và hoàn thiện inox', creator: 'otlpro web 3D' });
  doc.setTextColor(0);

  // đầu trang: tên công ty + địa chỉ, kẻ ngang
  doan(CTY.ten, { st: 'bold', sz: 13, sau: 0.4 });
  CTY.dong.forEach(s => doan(s, { sz: 10.5, sau: 0.2 }));
  y += 1.5; doc.setLineWidth(0.4); doc.line(ML, y, ML + W, y); y += 6;
  font('normal', 13); doc.text(`Số: ${so}/YCS-OTL`, ML, y);
  font('italic', 13); doc.text(`TP. Hồ Chí Minh, ${ngay}`, ML + W, y, { align: 'right' });
  y += 11;
  doan('PHIẾU YÊU CẦU SƠN MÀU MÁY RANG OTL-30', { st: 'bold', sz: 15, can: 'giua', sau: 0.6 });
  doan('V/v: phối màu sơn và hoàn thiện chi tiết inox theo cấu hình khách hàng đã chốt', { st: 'bolditalic', sz: 13, can: 'giua', sau: 5 });
  doan('Kính gửi: ĐỘI KỸ THUẬT – XƯỞNG SẢN XUẤT, CÔNG TY TNHH CÔNG NGHIỆP OTL', { st: 'bold', sz: 13, sau: 3 });

  tieuDe('I. THÔNG TIN CHUNG');
  doan('1. Máy: OTL-30, máy rang cà phê 30 kg, bản một tủ điện.');
  doan('2. Khách hàng: ' + '.'.repeat(92));
  doan('3. Số đơn hàng / hợp đồng: ' + '.'.repeat(72));
  const nMau = new Set(VUNG.map(x => khoa(x.m))).size;
  const kieu = ST.so === 1 ? '1 màu sơn cho toàn máy'
    : ST.so === 4 ? `sơn riêng từng chi tiết ngoại quan (${VUNG.length} chi tiết, ${nMau} màu)` : `${ST.so} màu sơn theo vùng`;
  const kbTen = kbSo < 0 ? '' : KB[kbSo].t < 0 ? '' : ` – ${(ST.MAU.tu.vi.mb || [])[KB[kbSo].t] || ''}`;
  doan(`4. Kiểu phối: ${kieu}${kbSo >= 0 ? ` (theo kịch bản ${kbSo + 1}${kbTen} trên web)` : ''}; màu xi chi tiết inox: ${tenXiVi(ST.xi.k)}.`);
  doan(`5. Mã cấu hình: #${maCauHinh()} — thêm vào cuối địa chỉ trang OTL-30 trên web để mở lại đúng cấu hình này.`);

  tieuDe(ST.so === 4 ? 'II. MÀU SƠN THEO CHI TIẾT NGOẠI QUAN' : 'II. MÀU SƠN THEO VÙNG');
  // cụm trùng tên chi tiết (vd Mặt gang) thì không ghi lặp dưới tên
  const oVung = (ten, ds2) => (ds2 ? [[ten + ':', 'bold'], ['\n' + ds2, 'normal']] : [[ten, 'bold']]);
  const hang = VUNG.map((x, i) => {
    const t = tenMauVi(x.m), goc = x.ten.replace(/^.*? – /, '');
    // hai từ cuối mỗi tên cụm dính nhau (không để rớt 1 từ như trống ⏎ rang)
    const ds2 = x.cum.map(d => d.n).filter(n => n !== goc).map(n => n.replace(/ (\S+)$/, NB + '$1')).join('; ');
    return [String(i + 1), oVung(x.ten, ds2), t.ma, t.ten, t.ht];
  });
  bang([10, 59, 31, 35, 30], ['STT', ST.so === 4 ? 'CHI TIẾT VÀ CÁC CỤM MÁY' : 'VÙNG VÀ CÁC CỤM MÁY', 'MÃ SƠN', 'TÊN MÀU', 'HOÀN' + NB + 'THIỆN'], hang);
  doan('Tên màu là tên mô tả theo màu đo được, không phải tên chính thức của hãng sơn.', { sz: 11.5, st: 'italic' });
  if (ST.so === 2) doan('Phối 2 màu: vùng 3 (khung, cyclone, tủ điện) sơn cùng màu vùng 1 (thân máy).', { sz: 12 });

  tieuDe('III. HOÀN THIỆN CHI TIẾT INOX VÀ CHI TIẾT GIỮ NGUYÊN');
  let st3 = 1;
  if (ST.xi.k === 'son') {
    const t = tenMauVi(VUNG[0].m);
    doan(`${st3++}. Toàn bộ chi tiết inox (vỏ trống, phễu, mặt trước, khay, tay đảo, lưới đáy khay) sơn cùng màu ${VUNG[0].ten.toLowerCase()}: ${t.ma}, ${t.ten}, ${t.ht}.`);
    doan(`${st3++}. Có chi tiết sơn tiếp xúc cà phê (khay làm nguội, tay đảo, lưới đáy khay): đội kỹ thuật xác nhận loại sơn đạt an toàn thực phẩm và chịu nhiệt trước khi làm.`);
  } else {
    doan(`${st3++}. Chi tiết inox hoàn thiện theo màu xi: ${tenXiVi(ST.xi.k)}. Inox xước: vỏ trống, phễu, mặt trước; inox bóng: tay đảo, thành khay; lưới đục lỗ: đáy khay.`);
  }
  doan(`${st3++}. Ốc, bu lông, đai ốc inox: giữ nguyên inox, không sơn.`);
  doan(`${st3++}. Mô-tơ, đầu đốt (thép chịu nhiệt), chi tiết nhôm, kính, nhựa, đồng thau, thiết bị điện: giữ nguyên màu vật liệu / màu hãng.`);
  doan(`${st3++}. Phiếu này chỉ áp cho chi tiết NGOẠI QUAN. Chi tiết bên trong (${TRONG.map(d => d.n.toLowerCase()).join('; ')}): sơn màu tiêu chuẩn của xưởng, không theo phiếu.`);

  can(W * 9 / 16 + 34);                         // tiêu đề + lời dẫn đi cùng ảnh đầu, không đứng một mình cuối trang
  tieuDe('IV. ẢNH RENDER CẤU HÌNH ĐÃ CHỐT');
  doan('Ảnh ghép từ các lớp ảnh render Blender Cycles của mô hình 3D OTL-30 theo đúng mã màu đã chọn.', { sz: 12 });
  anh.forEach(([g, url], i) => {
    const h = W * 9 / 16;
    can(h + 9);
    doc.addImage(url, 'JPEG', ML, y, W, h, undefined, 'FAST');
    doc.setLineWidth(0.2); doc.rect(ML, y, W, h);
    y += h + 1;
    doan(`Hình ${i + 1}. ${GOC_VI[g] || g}`, { st: 'italic', sz: 12, can: 'giua', sau: 4 });
  });

  tieuDe('V. DANH SÁCH CHI TIẾT THEO MÀU');
  doan('Tên chi tiết lấy từ mô hình 3D (theo mã chi tiết trên bản vẽ), nhóm theo cụm máy. Đội kỹ thuật đối chiếu bản vẽ sản xuất trước khi sơn.', { sz: 12 });
  const nhom = [];
  VUNG.forEach(x => {
    const k = khoa(x.m);
    let n = nhom.find(y => y.k === k);
    if (!n) { n = { k, m: x.m, z: [] }; nhom.push(n); }
    n.z.push(x);
  });
  const CHU = 'ABCDEFG';
  const ds = (ten, ds2) => {
    if (!ds2.length) return;
    can(10);
    doan([[`${ten} (${ds2.length} chi tiết):`, 'bold'], [' ' + ds2.join(', ') + '.', 'normal']], { sz: 11, lt: 4, sau: 1.8 });
  };
  nhom.forEach((n, i) => {
    const t = tenMauVi(n.m);
    can(24);
    doan(`${CHU[i]}. Màu sơn ${t.ma}: ${t.ten}, ${t.ht} (${n.z.map(x => x.ten.toLowerCase()).join('; ')})`, { st: 'bolditalic', sz: 12.5, sau: 1 });
    n.z.flatMap(x => x.cum).forEach(d => ds(d.n, (ct[maCum(d.f)] || {}).son || []));
  });
  const inox = cum.map(d => {
    const c = ct[maCum(d.f)] || {};
    return [d.n, [...(c.xuoc || []), ...(c.bong || []).map(x => x + ' (bóng)'), ...(c.luoi || []).map(x => x + ' (lưới đục lỗ)')]];
  }).filter(x => x[1].length);
  can(24);
  doan(`${CHU[nhom.length]}. Chi tiết inox: ${ST.xi.k === 'son' ? 'sơn theo màu ' + VUNG[0].ten.toLowerCase() : tenXiVi(ST.xi.k)}`, { st: 'bolditalic', sz: 12.5, sau: 1 });
  inox.forEach(([ten, d]) => ds(ten, d));

  tieuDe('VI. LƯU Ý');
  doan('1. Màu trên web đo từ ảnh chụp tấm mẫu sơn nên chỉ gần đúng; tên màu là tên mô tả, không phải tên chính thức của hãng sơn. Pha và sơn theo MÃ SƠN, đối chiếu tấm mẫu thật trước khi làm.');
  doan('2. Khi phối nhiều màu, ảnh render là ảnh ghép gần đúng (ánh màu hắt giữa các vùng tính chưa đủ). Ranh giới giữa các vùng theo cụm chi tiết ở mục II và V.');
  doan('3. Mô hình là OTL-30 bản một tủ điện; cấu hình, màu sơn và kích thước thực tế theo hợp đồng.');
  y += 2;
  can(52);
  doan('Đề nghị Đội kỹ thuật kiểm tra và thực hiện theo phiếu này.', { st: 'italic', sau: 6 });
  const k3 = W / 3;
  [['KHÁCH HÀNG XÁC NHẬN', 0], ['NGƯỜI LẬP', 1], ['PHÊ DUYỆT', 2]].forEach(([s, i]) => {
    font('bold', 12.5); doc.text(s, ML + k3 * i + k3 / 2, y, { align: 'center' });
    font('italic', 11.5); doc.text('(Ký, ghi rõ họ tên)', ML + k3 * i + k3 / 2, y + 5.5, { align: 'center' });
  });
  y += 32;

  // chân trang + mục lục (bookmark) theo mục La Mã
  const n = doc.getNumberOfPages();
  for (let i = 1; i <= n; i++) {
    doc.setPage(i);
    font('normal', 10);
    doc.text(`Phiếu yêu cầu sơn OTL-30 · Số ${so}/YCS-OTL`, ML, 297 - 11);
    doc.text(`Trang ${i}/${n}`, ML + W, 297 - 11, { align: 'right' });
  }
  if (doc.outline) muc.forEach(([s, p]) => doc.outline.add(null, s, { pageNumber: p }));
}
})();
