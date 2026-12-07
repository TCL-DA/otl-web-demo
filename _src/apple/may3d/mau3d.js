// mau3d.js — chọn màu sơn / màu xi + dải ảnh render Blender Cycles đổi màu tức thì (Claude 06/12/2026).
// Ảnh dưới khung 3D KHÔNG phải ảnh chụp WebGL: ghép từ 3 lớp ánh sáng tuyến tính Cycles (web3d_6/7):
//   I = I0 + a/0.5·(Ip − I0) + F/0.8·(Ix − I0)  → Khronos PBR Neutral → nền #e4e5e8 (y hệt Blender)
// nên mọi mã sơn TNP & HD (và màu tự chọn) đều ra ảnh Cycles thật. Canvas 2D thuần, không cần WebGL.
(() => {
const root = document.querySelector('.x3d');
if (!root) return;
const sec = root.closest('section') || document;
const MAU = JSON.parse(root.dataset.mau || '{}');
if (!MAU.son) return;
const LOP = root.dataset.base + 'lop/';
const ST = window.OTL3D = window.OTL3D || {};
ST.son = MAU.son[0]; ST.xi = MAU.xi[0];
// 07/12 Thành: phối 2 màu, 3 màu sơn + 1 màu xi. ST.mau = màu từng vùng, ST.v = vùng đang chọn (ST.son / ST.tuy
// luôn là màu của vùng đang chọn). Vùng 1 thân máy, 2 mặt trước + phễu, 3 khung + cyclone + tủ; 2 màu: vùng 3 theo màu 1.
ST.so = 1; ST.v = 0;
ST.mau = [0, 1, 2].map(() => ({ son: MAU.son[0], tuy: null }));
// 07/12 Thành: thêm nhiều chi tiết để tự chỉnh → ST.so = 4 là chế độ từng chi tiết: ST.mauCT[i] = màu chi tiết i
// (MAU.ct: 11 chi tiết, v = vùng lớn chứa chi tiết đó); lớp ảnh riêng __c01..__c11 (bộ xi xuoc, chi tiết 01 thêm bộ son)
const CT = MAU.ct || [];
ST.mauCT = CT.map(() => ({ son: MAU.son[0], tuy: null }));
const chiSo = (z, so = ST.so) => (so === 1 ? 0 : so === 2 ? (z === 2 ? 1 : 0) : z - 1);
const hexM = m => m.tuy || m.son.hex, htM = m => (m.tuy ? 'tron' : m.son.ht || 'tron');
const dangMau = () => (ST.so === 4 ? ST.mauCT : ST.mau);
ST.mauVung = z => { const m = ST.so === 4 ? ST.mauCT[0] : ST.mau[chiSo(z)]; return { hex: hexM(m), ht: htM(m) }; };
// màu của một cụm 3D (data-files: v = vùng, c = chi tiết) — khung 3D dùng
ST.mauCum = d => { if (ST.so !== 4) return ST.mauVung(d.v || 1); const m = ST.mauCT[d.c || 0]; return { hex: hexM(m), ht: htM(m) }; };

const M = 4;
// ---------------------------------------------------------------- toán màu (khớp web3d_tonemap.py)
const GIAI = new Float32Array(256).map((_, i) => (i / 255) ** 3 * M);
const SRGB = new Uint8ClampedArray(4097);
for (let i = 0; i <= 4096; i++) {
  const v = i / 4096;
  SRGB[i] = Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055));
}
const lin = h => [1, 3, 5].map(i => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
// <ten-mau> 07/12 Thành: nên có tên màu sơn — bảng hãng chỉ in mã → tên MÔ TẢ theo màu đo được (OKLCH),
// không phải tên chính thức của hãng. Trả về [từ màu, bậc] với bậc: '' | 'dam' | 'nhat'.
function loaiMau(hex) {
  const [r, g, b] = lin(hex);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  const L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s;
  const A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s;
  const B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
  const C = Math.hypot(A, B), h = (Math.atan2(B, A) * 180 / Math.PI + 360) % 360;
  const am = h >= 20 && h <= 115;                        // tông ấm: nâu / be / kaki / kem
  if (C < 0.035) {
    if (am && C >= 0.02 && L < 0.5) return ['nau', 'dam'];                       // nâu sẫm, không phải xám than
    if (am && C >= 0.012 && L > 0.8) return [L > 0.9 ? 'kem' : 'be', ''];
    return [L < 0.25 ? 'den' : L < 0.36 ? 'xamthan' : L < 0.5 ? 'xamdam' : L < 0.68 ? 'xam' : L < 0.88 ? 'xamnhat' : 'trang', ''];
  }
  if (am && h >= 45 && C < 0.09) {                       // ấm mà nhạt màu: kem, be, kaki, nâu nhạt
    if (L > 0.9) return ['kem', ''];
    if (L > 0.8) return ['be', ''];
    if (L < 0.5) return ['nau', L < 0.4 ? 'dam' : ''];
    return h < 80 ? ['nau', 'nhat'] : ['kaki', ''];
  }
  let t;
  if (h >= 345) t = 'hong';                              // hồng cánh sen / mâm xôi
  else if (h < 15) t = L > 0.65 ? 'hong' : 'do';
  else if (h < 30) t = L > 0.78 ? 'hong' : 'do';
  else if (h < 45) t = L < 0.55 && C < 0.12 ? 'nau' : L > 0.78 ? 'hong' : 'do';
  else if (h < 75) t = L < 0.55 ? 'nau' : 'cam';
  else if (h < 115) t = L < 0.6 ? 'nau' : 'vang';
  else if (h < 175) t = 'xanhla';
  else if (h < 225) t = 'xanhngoc';
  else if (h < 290) t = 'xanhduong';
  else if (h < 330) t = 'tim';
  else t = 'hong';
  // nhạt chỉ cho màu phấn (sáng mà ít sắc) — vàng / xanh lá tươi vốn sáng, không gọi là nhạt
  return [t, L < 0.4 ? 'dam' : (L > 0.8 && C < 0.12) || L > 0.94 ? 'nhat' : ''];
}
// </ten-mau>
// chữ theo thứ tiếng của trang (bảng ở may3d.py) — không để tiếng Việt lọt sang trang en / ar…
const TU = (MAU.tu || {})[(document.documentElement.lang || 'vi').slice(0, 2)] || (MAU.tu || {}).vi;
function tenMau(hex, nhom) {
  const [t, b] = loaiMau(hex);
  const m = TU.w[t];
  let ten = !b ? m : TU.truoc ? `${TU[b]} ${m.toLowerCase()}` : `${m} ${TU[b]}`;
  if (nhom === 'kim') ten += ' ' + TU.kim;
  return ten;
}
const hoanThien = s => TU[s.ht === 'san' ? 'san' : 'tron'];
const NEN = [228, 229, 232];
const START = 0.76, D = 0.24, DESAT = 0.15;

// I = I0 + Σ k·(P − Z): mỗi số hạng là một lớp sáng (P) trừ lớp nền cùng bộ (Z), nhân hệ số màu k[3]
// 1 màu: [p, 0, son/0,5] + [x, 0, xi/0,8]. Nhiều màu: mỗi vùng [p_vùng, 0 cùng hoàn thiện, màu vùng/0,5] + số hạng xi.
function ghepN(a0, terms, out) {
  const o = out.data, n = terms.length;
  const P = terms.map(t => t[0]), Z = terms.map(t => t[1]), K = terms.map(t => t[2]);
  for (let i = 0, m = o.length; i < m; i += 4) {
    const al = a0[i + 3];
    if (al === 0) { o[i] = NEN[0]; o[i + 1] = NEN[1]; o[i + 2] = NEN[2]; o[i + 3] = 255; continue; }
    let r = GIAI[a0[i]], g = GIAI[a0[i + 1]], b = GIAI[a0[i + 2]];
    for (let t = 0; t < n; t++) {
      const p = P[t], z = Z[t], k = K[t];
      r += k[0] * (GIAI[p[i]] - GIAI[z[i]]);
      g += k[1] * (GIAI[p[i + 1]] - GIAI[z[i + 1]]);
      b += k[2] * (GIAI[p[i + 2]] - GIAI[z[i + 2]]);
    }
    const kk = 255 / al;
    r *= kk; g *= kk; b *= kk;
    if (r < 0) r = 0; if (g < 0) g = 0; if (b < 0) b = 0;
    // Khronos PBR Neutral
    const x = Math.min(r, g, b), off = x < 0.08 ? x - 6.25 * x * x : 0.04;
    r -= off; g -= off; b -= off;
    const pk = Math.max(r, g, b);
    if (pk >= START) {
      const np = 1 - D * D / (pk + D - START), s = np / pk, t = 1 - 1 / (DESAT * (pk - np) + 1);
      r = r * s * (1 - t) + np * t; g = g * s * (1 - t) + np * t; b = b * s * (1 - t) + np * t;
    }
    const A = al / 255, B = 1 - A;
    o[i] = SRGB[Math.min(4096, r * 4096 | 0)] * A + NEN[0] * B;
    o[i + 1] = SRGB[Math.min(4096, g * 4096 | 0)] * A + NEN[1] * B;
    o[i + 2] = SRGB[Math.min(4096, b * 4096 | 0)] * A + NEN[2] * B;
    o[i + 3] = 255;
  }
}
const heSo = (c, d) => c.map(v => v / d);
function ghep(L, son, xi, out) { ghepN(L[0], [[L[1], L[0], heSo(son, 0.5)], [L[2], L[0], heSo(xi, 0.8)]], out); }

// ---------------------------------------------------------------- nạp lớp (bộ nhớ đệm theo tên)
const kho = new Map();
const coCanvas = (() => { try { return !!document.createElement('canvas').getContext('2d'); } catch { return false; } })();
function napAnh(url) {
  return new Promise((ok, loi) => {
    const im = new Image();
    im.decoding = 'async';
    im.onload = () => {
      const c = document.createElement('canvas');
      c.width = im.naturalWidth; c.height = im.naturalHeight;
      const g = c.getContext('2d', { willReadFrequently: true });
      g.drawImage(im, 0, 0);
      // mở file:// thì canvas bị coi là khác nguồn, không đọc được điểm ảnh → báo lỗi, giữ ảnh mặc định
      try { ok(g.getImageData(0, 0, c.width, c.height).data); } catch (e) { e.khacNguon = true; loi(e); }
    };
    im.onerror = () => loi(new Error('thiếu ' + url));
    im.src = url;
  });
}
function lop(goc, w, ht = ST.son.ht || 'tron', xl = ST.xi.lop) {
  const ten = `${goc}__${ht}__${xl}`;
  const key = ten + '_' + w;
  if (!kho.has(key)) {
    // xi sơn toàn bộ: chỉ có lớp 0 + p (inox đã mang sơn, xi không còn tác dụng) → dùng lớp 0 làm lớp x
    const ks = xl === 'son' ? ['0', 'p'] : ['0', 'p', 'x'];
    const p = Promise.all(ks.map(k => napAnh(`${LOP}${ten}__${k}_${w}.webp`))).then(L => (L.length === 2 ? [L[0], L[1], L[0]] : L));
    p.catch(() => kho.delete(key));
    kho.set(key, p);
  }
  return kho.get(key);
}
// lớp riêng một vùng sơn: vùng đó sơn 0,5, vùng khác đen (render web3d_6 với khoá vung)
function lopVung(goc, w, ht, xl, z) {
  const key = `${goc}__${ht}__${xl}__p${z}_${w}`;
  if (!kho.has(key)) {
    const p = napAnh(`${LOP}${key}.webp`);
    p.catch(() => kho.delete(key));
    kho.set(key, p);
  }
  return kho.get(key);
}
// lớp riêng một chi tiết: c = 0..10 → __c01..__c11
function lopCT(goc, w, ht, xl, c) {
  const key = `${goc}__${ht}__${xl}__c${String(c + 1).padStart(2, '0')}_${w}`;
  if (!kho.has(key)) {
    const p = napAnh(`${LOP}${key}.webp`);
    p.catch(() => kho.delete(key));
    kho.set(key, p);
  }
  return kho.get(key);
}
// trả về [lớp nền, danh sách số hạng] cho ghepN theo số màu đang phối
// mv(z) → {hex, ht} màu vùng z; mặc định là cấu hình đang chọn (kịch bản phối dùng mv riêng — phoi3d.js)
async function boLop(goc, w, mv = ST.mauVung, so = ST.so, xi = ST.xi, mc = ST.mauCT) {
  const xl = xi.lop, xiK = heSo(xi.c, 0.8);
  if (so === 4) {
    // lớp chi tiết render với inox F0 = 0 (bộ xuoc) → trừ nền CÙNG bộ xuoc; xi sơn toàn bộ: chi tiết 01 dùng bộ son
    const m1 = mc[0], L = await lop(goc, w, htM(m1), xl);
    const ds = await Promise.all(mc.map(async (m, c) => {
      const xc = xl === 'son' && c === 0 ? 'son' : 'xuoc';
      const [P, L0] = await Promise.all([lopCT(goc, w, htM(m), xc, c), lop(goc, w, htM(m), xc)]);
      return [P, L0[0], heSo(lin(hexM(m)), 0.5)];
    }));
    return [L[0], [...ds, [L[2], L[0], xiK]]];
  }
  const m1 = mv(1), L = await lop(goc, w, m1.ht, xl);
  if (so === 1) return [L[0], [[L[1], L[0], heSo(lin(m1.hex), 0.5)], [L[2], L[0], xiK]]];
  const vung = await Promise.all([1, 2, 3].map(async z => {
    const m = mv(z);
    const [P, L0] = await Promise.all([lopVung(goc, w, m.ht, xl, z), lop(goc, w, m.ht, xl)]);
    return [P, L0[0], heSo(lin(m.hex), 0.5)];
  }));
  return [L[0], [...vung, [L[2], L[0], xiK]]];
}
const sonLin = () => lin(ST.tuy || ST.son.hex);

// ---------------------------------------------------------------- dải ảnh
const figs = [...sec.querySelectorAll('.x3d-shots figure[data-goc]')];
const tenAnh = sec.querySelector('.x3d-shots-ten');
function moTa() {
  const mt = m => (m.tuy ? `${TU.mautuy} ${m.tuy.toUpperCase()} (${tenMau(m.tuy)})`
    : m.son.k === 'otl' ? TU.otl : `${m.son.ma} ${tenMau(m.son.hex, m.son.nhom)} (${hoanThien(m.son)})`);
  const ds = ST.so === 4 ? ST.mauCT : ST.mau.slice(0, ST.so), co = new Set();
  const s = ds.map(mt).filter(t => !co.has(t) && co.add(t)).join(' / ');
  return TU.mota.replace('{s}', s).replace('{x}', TU.xi[ST.xi.k].toLowerCase());
}
let luot = 0;
async function veDai() {
  const so = ++luot;
  if (tenAnh) tenAnh.textContent = `${TU.anh} · ${moTa()}`;
  if (!coCanvas) return;
  await Promise.all(figs.map(async f => {
    let B;
    try { B = await boLop(f.dataset.goc, 800); } catch (e) {
      if (e.khacNguon && tenAnh) tenAnh.textContent = 'Ảnh render Blender Cycles · đen nhám OTL (mở trang qua web để xem ảnh đổi màu)';
      return;
    }
    if (so !== luot) return;
    const cv = f.querySelector('canvas'), g = cv.getContext('2d');
    const out = g.createImageData(cv.width, cv.height);
    ghepN(B[0], B[1], out);
    g.putImageData(out, 0, 0);
    cv.hidden = false;
    f.querySelector('img').hidden = true;
  }));
}
let hen = 0;
function doiMau() {
  // ô xi sơn toàn bộ mang màu thân máy (inox sơn theo vùng 1)
  const oSonHet = root.querySelector('.x3d-sw-xi button[data-k="son"] i');
  if (oSonHet) oSonHet.style.background = ST.mauVung(1).hex;
  oVung.forEach((b, i) => {
    b.querySelector('i').style.background = hexM(ST.mau[i]);
    b.title = tenM(ST.mau[i]);
  });
  oCT.forEach((b, i) => {
    b.querySelector('i').style.background = hexM(ST.mauCT[i]);
    b.title = tenM(ST.mauCT[i]);
  });
  ST.ap3d && ST.ap3d(ST);
  ST.sauDoi && ST.sauDoi();
  cancelAnimationFrame(hen);
  hen = requestAnimationFrame(veDai);
  if (lb.open) veLon();
}

// ---------------------------------------------------------------- ô màu
const tenSon = root.querySelector('[data-ten="son"]'), tenXi = root.querySelector('[data-ten="xi"]');
const oSon = [...root.querySelectorAll('.x3d-sw-son button[data-k]')];
const oXi = [...root.querySelectorAll('.x3d-sw-xi button[data-k]')];
const tabs = [...root.querySelectorAll('.x3d-tabs button[data-loc]')];
const tim = root.querySelector('.x3d-tim input');
const tuy = root.querySelector('.x3d-tuy input');
const SON = new Map(MAU.son.map(s => [s.k, s])), XI = new Map(MAU.xi.map(x => [x.k, x]));
// 07/12 Thành: nên có tên màu sơn chỗ này → mã · tên màu · hoàn thiện (đúng thứ tiếng của trang)
function tenS(s) { return s.k === 'otl' ? TU.otlTen : `${s.ma} · ${tenMau(s.hex, s.nhom)} · ${hoanThien(s)}`; }
for (const b of oSon) {                                  // rê chuột lên ô màu cũng thấy tên
  const t = tenS(SON.get(b.dataset.k));
  b.title = t; b.setAttribute('aria-label', `${TU.nhan} ${t}`);
}
function loc(nhom) {
  const q = (tim?.value || '').trim().toUpperCase().replace(/\s+/g, '');
  tabs.forEach(t => t.setAttribute('aria-selected', String(!q && t.dataset.loc === nhom)));
  let n = 0;
  for (const b of oSon) {
    const s = SON.get(b.dataset.k);
    const hien = q ? s.ma.toUpperCase().includes(q) || (s.ten || '').toUpperCase().includes(q) : s.nhom === nhom || s.k === 'otl' && nhom === 'den';
    b.hidden = !hien; if (hien) n++;
  }
  const rong = root.querySelector('.x3d-rong');
  if (rong) rong.hidden = n > 0;
  ST.loc = nhom;
}
tabs.forEach(t => t.addEventListener('click', () => { if (tim) tim.value = ''; loc(t.dataset.loc); }));
tim?.addEventListener('input', () => loc(ST.loc || 'den'));
const tenM = m => (m.tuy ? `${TU.tuy} ${m.tuy.toUpperCase()} · ${tenMau(m.tuy)} · ${TU.tron}` : tenS(m.son));
// ô màu, ô tự chọn, tên màu theo màu của vùng đang chọn
function capNhatO() {
  const m = dangMau()[ST.v];
  ST.son = m.son; ST.tuy = m.tuy;
  oSon.forEach(x => x.setAttribute('aria-pressed', String(!m.tuy && x.dataset.k === m.son.k)));
  root.querySelector('.x3d-tuy')?.classList.toggle('on', !!m.tuy);
  if (m.tuy && tuy) tuy.value = m.tuy;
  if (tenSon) tenSon.textContent = tenM(m);
}
function datMau(m) { dangMau()[ST.v] = { ...m, dat: true }; capNhatO(); doiMau(); }
const oSo = [...root.querySelectorAll('.x3d-so button[data-so]')];
const oVung = [...root.querySelectorAll('.x3d-vung button[data-v]')];
const oCT = [...root.querySelectorAll('.x3d-ctiet button[data-c]')];
const hangVung = root.querySelector('.x3d-vung'), hangCT = root.querySelector('.x3d-ctiet');
function chonVung(i) {
  ST.v = i;
  (ST.so === 4 ? oCT : oVung).forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)));
  capNhatO();
}
function datSo(n) {
  ST.so = n; root.dataset.so = n;
  oSo.forEach(x => x.setAttribute('aria-pressed', String(+x.dataset.so === n)));
  if (hangVung) hangVung.hidden = n === 1 || n === 4;
  if (hangCT) hangCT.hidden = n !== 4;
}
oSo.forEach(b => b.addEventListener('click', () => {
  const n = +b.dataset.so, cu = ST.so;
  if (n === cu) return;
  if (n === 4) {
    // vào chế độ từng chi tiết: chi tiết chưa chọn màu lấy màu vùng lớn của nó theo kiểu phối đang xem
    CT.forEach((c, i) => { if (!ST.mauCT[i].dat) ST.mauCT[i] = { ...ST.mau[chiSo(c.v, cu)], dat: false }; });
  }
  datSo(n);
  // vùng mới bật mà chưa chọn màu → bắt đầu bằng màu 1, rồi chọn luôn vùng mới để bấm ô màu là đổi
  if (n !== 4) for (let i = 1; i < n; i++) if (!ST.mau[i].dat) ST.mau[i] = { ...ST.mau[0], dat: false };
  chonVung(n === 1 || n === 4 ? 0 : n - 1);
  doiMau();
}));
// áp một cấu hình (kịch bản phối / mã cấu hình trong link) lên bảng màu, khung 3D và dải ảnh
// so = 4: mau là danh sách màu từng chi tiết
ST.apPhoi = (so, mau, xiK) => {
  const dich = so === 4 ? ST.mauCT : ST.mau;
  mau.forEach((m, i) => { dich[i] = { son: m.son, tuy: m.tuy || null, dat: true }; });
  datSo(so);
  if (xiK && XI.has(xiK)) {
    ST.xi = XI.get(xiK);
    oXi.forEach(x => x.setAttribute('aria-pressed', String(x.dataset.k === xiK)));
    if (tenXi) tenXi.textContent = TU.xi[xiK];
  }
  chonVung(0);
  doiMau();
};
oVung.forEach((b, i) => b.addEventListener('click', () => chonVung(i)));
oCT.forEach((b, i) => b.addEventListener('click', () => chonVung(i)));
oSon.forEach(b => {
  b.addEventListener('click', () => datMau({ son: SON.get(b.dataset.k), tuy: null }));
  // rê chuột lên ô sần / trơn khác loại đang xem → tải sẵn bộ lớp đó để bấm là đổi liền
  b.addEventListener('pointerenter', () => { const ht = SON.get(b.dataset.k).ht; for (const f of figs) lop(f.dataset.goc, 800, ht); }, { passive: true });
});
oXi.forEach(b => b.addEventListener('click', () => {
  ST.xi = XI.get(b.dataset.k);
  oXi.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  if (tenXi) tenXi.textContent = TU.xi[ST.xi.k];
  doiMau();
}));
tuy?.addEventListener('input', () => datMau({ son: { ...SON.get('otl'), k: 'tuy', ht: 'tron' }, tuy: tuy.value }));
loc('den');

// ---------------------------------------------------------------- xem lớn 1920 + tải ảnh
const lb = sec.querySelector('dialog.x3d-lb');
const lbCv = lb?.querySelector('canvas'), lbTen = lb?.querySelector('.x3d-lb-ten'), lbCho = lb?.querySelector('.x3d-lb-cho');
let lbGoc = 0, luotLon = 0;
async function veLon() {
  const f = figs[lbGoc], so = ++luotLon;
  lbTen.textContent = `${f.querySelector('figcaption').textContent} · ${moTa()}`;
  lbCho.hidden = false;
  let B;
  try { B = await boLop(f.dataset.goc, 1920); } catch (e) {
    if (!e.khacNguon) { lbCho.textContent = 'Không tải được ảnh lớn.'; return; }
    // file:// không ghép được màu → vẫn cho xem ảnh render mặc định (vẽ được, chỉ không đọc lại được)
    const im = new Image();
    im.onload = () => { if (so === luotLon) { lbCv.getContext('2d').drawImage(im, 0, 0, 1920, 1080); lbCho.hidden = true; } };
    im.src = `${LOP}${f.dataset.goc}__mac-dinh_1920.webp`;
    return;
  }
  if (so !== luotLon || !lb.open) return;
  const g = lbCv.getContext('2d'), out = g.createImageData(1920, 1080);
  ghepN(B[0], B[1], out);
  g.putImageData(out, 0, 0);
  lbCho.hidden = true;
}
function moLon(i) {
  if (!lb || !coCanvas || typeof lb.showModal !== 'function') return false;
  lbGoc = i;
  lb.showModal();
  veLon();
  return true;
}
figs.forEach((f, i) => f.querySelector('button').addEventListener('click', ev => { if (moLon(i)) ev.preventDefault(); }));
lb?.addEventListener('click', ev => {
  const a = ev.target.closest('[data-lb]')?.dataset.lb;
  if (ev.target === lb || a === 'dong') lb.close();
  else if (a === 'truoc' || a === 'sau') { lbGoc = (lbGoc + (a === 'sau' ? 1 : figs.length - 1)) % figs.length; veLon(); }
  // 06/12 Thành: không cho tải / chụp — đã bỏ nút Tải ảnh
});
lb?.addEventListener('keydown', ev => {
  if (ev.key === 'ArrowRight') lb.querySelector('[data-lb="sau"]').click();
  else if (ev.key === 'ArrowLeft') lb.querySelector('[data-lb="truoc"]').click();
});

// chỉ nạp lớp khi dải ảnh sắp vào màn hình (không tốn mạng nếu khách không cuộn tới)
const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); veDai(); } }, { rootMargin: '600px 0px' });
io.observe(sec.querySelector('.x3d-shots') || root);
ST.ghep = ghep; ST.veDai = veDai;
// dùng chung cho phoi3d.js (kịch bản phối màu + phiếu PDF)
Object.assign(ST, { ghepN, boLop, tenMau, loaiMau, hoanThien, tenM, lin, SON, XI, TU, MAU, figs, CT });
})();
