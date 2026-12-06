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

const M = 4, EV_HT = { tron: 'sơn trơn', san: 'sơn sần' };
// ---------------------------------------------------------------- toán màu (khớp web3d_tonemap.py)
const GIAI = new Float32Array(256).map((_, i) => (i / 255) ** 3 * M);
const SRGB = new Uint8ClampedArray(4097);
for (let i = 0; i <= 4096; i++) {
  const v = i / 4096;
  SRGB[i] = Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055));
}
const lin = h => [1, 3, 5].map(i => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
const NEN = [228, 229, 232];
const START = 0.76, D = 0.24, DESAT = 0.15;

function ghep(L, son, xi, out) {
  const a0 = L[0], ap = L[1], ax = L[2], o = out.data;
  const s0 = son[0] / 0.5, s1 = son[1] / 0.5, s2 = son[2] / 0.5;
  const x0 = xi[0] / 0.8, x1 = xi[1] / 0.8, x2 = xi[2] / 0.8;
  for (let i = 0, n = o.length; i < n; i += 4) {
    const al = a0[i + 3];
    if (al === 0) { o[i] = NEN[0]; o[i + 1] = NEN[1]; o[i + 2] = NEN[2]; o[i + 3] = 255; continue; }
    const b0 = GIAI[a0[i]], b1 = GIAI[a0[i + 1]], b2 = GIAI[a0[i + 2]];
    const k = 255 / al;
    let r = (b0 + s0 * (GIAI[ap[i]] - b0) + x0 * (GIAI[ax[i]] - b0)) * k;
    let g = (b1 + s1 * (GIAI[ap[i + 1]] - b1) + x1 * (GIAI[ax[i + 1]] - b1)) * k;
    let b = (b2 + s2 * (GIAI[ap[i + 2]] - b2) + x2 * (GIAI[ax[i + 2]] - b2)) * k;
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
    const p = Promise.all(['0', 'p', 'x'].map(k => napAnh(`${LOP}${ten}__${k}_${w}.webp`)));
    p.catch(() => kho.delete(key));
    kho.set(key, p);
  }
  return kho.get(key);
}
const sonLin = () => lin(ST.tuy || ST.son.hex);

// ---------------------------------------------------------------- dải ảnh
const figs = [...sec.querySelectorAll('.x3d-shots figure[data-goc]')];
const tenAnh = sec.querySelector('.x3d-shots-ten');
function moTa() {
  const s = ST.tuy ? `màu tự chọn ${ST.tuy.toUpperCase()}` : ST.son.k === 'otl' ? 'đen nhám OTL (màu máy thật)' : `${ST.son.ma} (${EV_HT[ST.son.ht]})`;
  return `sơn ${s} · ${ST.xi.ten.toLowerCase()}`;
}
let luot = 0;
async function veDai() {
  const so = ++luot;
  if (tenAnh) tenAnh.textContent = `Ảnh render Blender Cycles · ${moTa()}`;
  if (!coCanvas) return;
  const son = sonLin(), xi = ST.xi.c;
  await Promise.all(figs.map(async f => {
    let L;
    try { L = await lop(f.dataset.goc, 800); } catch (e) {
      if (e.khacNguon && tenAnh) tenAnh.textContent = 'Ảnh render Blender Cycles · đen nhám OTL (mở trang qua web để xem ảnh đổi màu)';
      return;
    }
    if (so !== luot) return;
    const cv = f.querySelector('canvas'), g = cv.getContext('2d');
    const out = g.createImageData(cv.width, cv.height);
    ghep(L, son, xi, out);
    g.putImageData(out, 0, 0);
    cv.hidden = false;
    f.querySelector('img').hidden = true;
  }));
}
let hen = 0;
function doiMau() {
  ST.ap3d && ST.ap3d(ST);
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
function tenS(s) { return s.k === 'otl' ? s.ten : `${s.ma} · ${EV_HT[s.ht]}`; }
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
oSon.forEach(b => {
  b.addEventListener('click', () => {
    ST.son = SON.get(b.dataset.k); ST.tuy = null;
    oSon.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    root.querySelector('.x3d-tuy')?.classList.remove('on');
    if (tenSon) tenSon.textContent = tenS(ST.son);
    doiMau();
  });
  // rê chuột lên ô sần / trơn khác loại đang xem → tải sẵn bộ lớp đó để bấm là đổi liền
  b.addEventListener('pointerenter', () => { const ht = SON.get(b.dataset.k).ht; for (const f of figs) lop(f.dataset.goc, 800, ht); }, { passive: true });
});
oXi.forEach(b => b.addEventListener('click', () => {
  ST.xi = XI.get(b.dataset.k);
  oXi.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  if (tenXi) tenXi.textContent = ST.xi.ten;
  doiMau();
}));
tuy?.addEventListener('input', () => {
  ST.tuy = tuy.value; ST.son = { ...SON.get('otl'), k: 'tuy', ht: 'tron' };
  oSon.forEach(x => x.setAttribute('aria-pressed', 'false'));
  root.querySelector('.x3d-tuy').classList.add('on');
  if (tenSon) tenSon.textContent = 'Tự chọn ' + tuy.value.toUpperCase() + ' · sơn trơn';
  doiMau();
});
loc('den');

// ---------------------------------------------------------------- xem lớn 1920 + tải ảnh
const lb = sec.querySelector('dialog.x3d-lb');
const lbCv = lb?.querySelector('canvas'), lbTen = lb?.querySelector('.x3d-lb-ten'), lbCho = lb?.querySelector('.x3d-lb-cho');
let lbGoc = 0, luotLon = 0;
async function veLon() {
  const f = figs[lbGoc], so = ++luotLon;
  lbTen.textContent = `${f.querySelector('figcaption').textContent} · ${moTa()}`;
  lbCho.hidden = false;
  let L;
  try { L = await lop(f.dataset.goc, 1920); } catch (e) {
    if (!e.khacNguon) { lbCho.textContent = 'Không tải được ảnh lớn.'; return; }
    // file:// không ghép được màu → vẫn cho xem ảnh render mặc định (vẽ được, chỉ không đọc lại được)
    const im = new Image();
    im.onload = () => { if (so === luotLon) { lbCv.getContext('2d').drawImage(im, 0, 0, 1920, 1080); lbCho.hidden = true; } };
    im.src = `${LOP}${f.dataset.goc}__mac-dinh_1920.webp`;
    return;
  }
  if (so !== luotLon || !lb.open) return;
  const g = lbCv.getContext('2d'), out = g.createImageData(1920, 1080);
  ghep(L, sonLin(), ST.xi.c, out);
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
  else if (a === 'tai') lbCv.toBlob(b => {
    if (!b) return;
    const x = document.createElement('a');
    x.href = URL.createObjectURL(b);
    x.download = `OTL-30_${figs[lbGoc].dataset.goc}_${ST.tuy ? ST.tuy.slice(1) : ST.son.k}_${ST.xi.k}.jpg`;
    x.click();
    setTimeout(() => URL.revokeObjectURL(x.href), 4000);
  }, 'image/jpeg', 0.92);
});
lb?.addEventListener('keydown', ev => {
  if (ev.key === 'ArrowRight') lb.querySelector('[data-lb="sau"]').click();
  else if (ev.key === 'ArrowLeft') lb.querySelector('[data-lb="truoc"]').click();
});

// chỉ nạp lớp khi dải ảnh sắp vào màn hình (không tốn mạng nếu khách không cuộn tới)
const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); veDai(); } }, { rootMargin: '600px 0px' });
io.observe(sec.querySelector('.x3d-shots') || root);
ST.ghep = ghep; ST.veDai = veDai;
})();
