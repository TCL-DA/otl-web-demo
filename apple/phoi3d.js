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
const tenVung = () => [
  root.querySelector('.x3d-vung [data-v="0"] .v3'), root.querySelector('.x3d-vung [data-v="1"] span'),
  root.querySelector('.x3d-vung [data-v="2"] span')].map(e => (e ? e.textContent.trim() : ''));
const ngan = m => (m.tuy ? `${TU.tuy} ${m.tuy.toUpperCase()}` : m.son.k === 'otl' ? TU.otlTen : `${m.son.ma} · ${ST.tenMau(m.son.hex, m.son.nhom)}`);
function baoTin(s) { tb.hidden = !s; tb.textContent = s || ''; }

// ---------------------------------------------------------------- kịch bản: phối 2 màu (6 cách) hoặc 3 màu (6 hoán vị)
const GAN2 = [[0, 1, 0], [0, 0, 1], [0, 1, 1], [1, 0, 1], [1, 0, 0], [1, 1, 0]];
const GAN3 = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]];
function mauDaChon() {
  const ds = [], co = new Set();
  for (const m of ST.mau.slice(0, ST.so)) if (!co.has(khoa(m))) { co.add(khoa(m)); ds.push(m); }
  return ds;
}
let KB = [];
const cauHinh = () => [0, 1, 2].map(z => ST.mau[[0, ST.so === 1 ? 0 : 1, ST.so === 3 ? 2 : 0][z]]);
const giong = sc => { const c = cauHinh(); return sc.every((m, i) => khoa(m) === khoa(c[i])); };
function danhDau() {
  luoi.querySelectorAll('.x3d-kb-the').forEach((b, i) => {
    const on = !!KB[i] && giong(KB[i]);
    b.setAttribute('aria-pressed', String(on));
    b.querySelector('em').textContent = on ? TU.dung : '';
  });
}
ST.sauDoi = danhDau;

async function veThe(cv, sc) {
  const mv = z => ({ hex: hexM(sc[z - 1]), ht: htM(sc[z - 1]) });
  const B = await ST.boLop('truoc', 800, mv, 3);
  const g = cv.getContext('2d'), out = g.createImageData(cv.width, cv.height);
  ST.ghepN(B[0], B[1], out);
  g.putImageData(out, 0, 0);
}
function taoKB() {
  const ds = mauDaChon();
  if (ds.length < 2) { KB = []; luoi.hidden = true; baoTin(TU.can2); return; }
  baoTin('');
  KB = (ds.length === 2 ? GAN2 : GAN3).map(g => g.map(i => ds[i]));
  const ten = tenVung();
  luoi.replaceChildren(...KB.map((sc, i) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'x3d-kb-the';
    const cv = document.createElement('canvas'); cv.width = 800; cv.height = 450;
    const tde = document.createElement('b'); tde.append(`${TU.kb} ${i + 1}`, document.createElement('em'));
    const ul = document.createElement('ul');
    sc.forEach((m, z) => {
      const li = document.createElement('li'), dot = document.createElement('i');
      dot.style.background = hexM(m);
      li.append(dot, `${ten[z]}: ${ngan(m)}`);
      ul.append(li);
    });
    const goi = document.createElement('small'); goi.textContent = TU.ap;
    b.append(cv, tde, ul, goi);
    b.addEventListener('click', () => {
      ST.apPhoi(khoa(sc[2]) === khoa(sc[0]) ? 2 : 3, sc);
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
function maCauHinh() { return ['phoi=' + ST.so, ...ST.mau.slice(0, ST.so).map(khoa), ST.xi.k].join('~'); }
function docMa(s) {
  const p = decodeURIComponent(s).replace(/^#?phoi=/, '').split('~');
  const so = +p[0];
  if (![1, 2, 3].includes(so) || p.length !== so + 2) return false;
  const mau = p.slice(1, so + 1).map(k => (/^t[0-9a-f]{6}$/.test(k)
    ? { son: { ...ST.SON.get('otl'), k: 'tuy', ht: 'tron' }, tuy: '#' + k.slice(1) } : ST.SON.has(k) ? { son: ST.SON.get(k) } : null));
  if (mau.some(m => !m)) return false;
  while (mau.length < 3) mau.push(mau[0]);
  ST.apPhoi(so, mau, p[so + 1]);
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
    const p = s.split(/(?<=[/-])/), ra = [''];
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
  const mauV = [0, 1, 2].map(z => ST.mau[[0, ST.so === 1 ? 0 : 1, ST.so === 3 ? 2 : 0][z]]);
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
  const kieu = ST.so === 1 ? '1 màu sơn cho toàn máy' : `${ST.so} màu sơn` + (kbSo >= 0 ? ` (theo kịch bản ${kbSo + 1} trên web)` : '');
  doan(`4. Kiểu phối: ${kieu}; màu xi chi tiết inox: ${tenXiVi(ST.xi.k)}.`);
  doan(`5. Mã cấu hình: #${maCauHinh()} — thêm vào cuối địa chỉ trang OTL-30 trên web để mở lại đúng cấu hình này.`);

  tieuDe('II. MÀU SƠN THEO VÙNG');
  const cum = JSON.parse(root.dataset.files || '[]').filter(d => d.f !== '15-ca-phe');
  const cumVung = z => cum.filter(d => (d.v || 1) === z).map(d => d.n).join('; ');
  const oVung = (ten, ds2) => [[ten + ':', 'bold'], ['\n' + ds2, 'normal']];
  const hang = ST.so === 1
    ? [['1', oVung('Toàn máy', cum.map(d => d.n).join('; ')), ...Object.values(tenMauVi(mauV[0]))]]
    : [1, 2, 3].map(z => { const t = tenMauVi(mauV[z - 1]); return [String(z), oVung(`Vùng ${z} – ${VUNG_VI[z - 1]}`, cumVung(z)), t.ma, t.ten, t.ht]; });
  bang([10, 59, 31, 35, 30], ['STT', 'VÙNG VÀ CÁC CỤM MÁY', 'MÃ SƠN', 'TÊN MÀU', 'HOÀN' + NB + 'THIỆN'], hang);
  doan('Tên màu là tên mô tả theo màu đo được, không phải tên chính thức của hãng sơn.', { sz: 11.5, st: 'italic' });
  if (ST.so === 2) doan('Phối 2 màu: vùng 3 (khung, cyclone, tủ điện) sơn cùng màu vùng 1 (thân máy).', { sz: 12 });

  tieuDe('III. HOÀN THIỆN CHI TIẾT INOX VÀ CHI TIẾT GIỮ NGUYÊN');
  if (ST.xi.k === 'son') {
    const t = tenMauVi(mauV[0]);
    doan(`1. Toàn bộ chi tiết inox (vỏ trống, phễu, mặt trước, khay, tay đảo, lưới đáy khay) sơn cùng màu vùng 1: ${t.ma}, ${t.ten}, ${t.ht}.`);
    doan('2. Có chi tiết sơn tiếp xúc cà phê (khay làm nguội, tay đảo, lưới đáy khay): đội kỹ thuật xác nhận loại sơn đạt an toàn thực phẩm và chịu nhiệt trước khi làm.');
  } else {
    doan(`1. Chi tiết inox hoàn thiện theo màu xi: ${tenXiVi(ST.xi.k)}. Inox xước: vỏ trống, phễu, mặt trước; inox bóng: tay đảo, thành khay; lưới đục lỗ: đáy khay.`);
  }
  doan(`${ST.xi.k === 'son' ? 3 : 2}. Ốc, bu lông, đai ốc inox: giữ nguyên inox, không sơn.`);
  doan(`${ST.xi.k === 'son' ? 4 : 3}. Mô-tơ, đầu đốt (thép chịu nhiệt), chi tiết nhôm, kính, nhựa, đồng thau, thiết bị điện: giữ nguyên màu vật liệu / màu hãng.`);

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
  [1, 2, 3].forEach(z => {
    const m = mauV[z - 1], k = khoa(m);
    let n = nhom.find(x => x.k === k);
    if (!n) { n = { k, m, z: [] }; nhom.push(n); }
    n.z.push(z);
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
    doan(`${CHU[i]}. Màu sơn ${t.ma}: ${t.ten}, ${t.ht} (${n.z.map(z => VUNG_VI[z - 1].toLowerCase()).join('; ')})`, { st: 'bolditalic', sz: 12.5, sau: 1 });
    cum.filter(d => n.z.includes(d.v || 1)).forEach(d => ds(d.n, (ct[d.f.slice(0, 2)] || {}).son || []));
  });
  const inox = cum.map(d => {
    const c = ct[d.f.slice(0, 2)] || {};
    return [d.n, [...(c.xuoc || []), ...(c.bong || []).map(x => x + ' (bóng)'), ...(c.luoi || []).map(x => x + ' (lưới đục lỗ)')]];
  }).filter(x => x[1].length);
  can(24);
  doan(`${CHU[nhom.length]}. Chi tiết inox: ${ST.xi.k === 'son' ? 'sơn theo màu vùng 1' : tenXiVi(ST.xi.k)}`, { st: 'bolditalic', sz: 12.5, sau: 1 });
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
