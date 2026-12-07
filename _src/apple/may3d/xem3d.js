// xem3d.js — khung 3D xem màu máy (Claude 06/12/2026, bản gọn theo Thành: bỏ cây cụm, mở tủ, đo, tách rời, kiểu hiển thị).
// Mô hình = 14 cụm GLB (meshopt) xáo byte; three.js nạp qua import map khi khung 3D sắp vào màn hình.
// Ánh sáng khớp ảnh Cycles (web3d_6): HDRI studio CHỈ cho phản chiếu (inox bóng gương), khuếch tán từ HDRI giảm còn 8 %
// + đèn chính đổ bóng; Khronos PBR Neutral, exposure −1,6 EV. Màu sơn / xi lấy từ mau3d.js (window.OTL3D).
// Điện thoại / máy tính bảng: chạm Xoay 3D mới bắt cử chỉ (vuốt trang không bị khung 3D giữ lại), độ phân giải ≤ 1,5×,
// tắt đổ bóng khe kẽ (GTAO); chỉ vẽ khi có thay đổi.
(() => {
const root = document.querySelector('.x3d');
if (!root) return;
const ST = window.OTL3D = window.OTL3D || {};
const CAM_UNG = matchMedia('(pointer:coarse)').matches;
init();

function init() {
  if (location.protocol === 'file:') {
    const m = root.querySelector('.x3d-msg');
    if (m) m.textContent = 'Mở trang qua web (http) để xoay mô hình 3D.';
    root.querySelector('.x3d-go')?.remove();
    root.querySelector('.x3d-prog')?.remove();
    return;
  }
  let started = false;
  const go = () => {
    if (started) return;
    started = true;
    boot().catch(err => {
      console.error(err);
      root.classList.add('x3d-err');
      const m = root.querySelector('.x3d-msg');
      if (m) m.textContent = 'Trình duyệt này chưa mở được mô hình 3D — ảnh render bên dưới vẫn đổi màu bình thường.';
    });
  };
  const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); go(); } }, { rootMargin: '400px 0px' });
  io.observe(root);
  root.querySelector('.x3d-go')?.addEventListener('click', go);
}

// Safari / trình duyệt cũ chưa có import map → nạp es-module-shims rồi dùng importShim
async function nap(ds) {
  const coMap = HTMLScriptElement.supports && HTMLScriptElement.supports('importmap');
  if (!coMap && !window.importShim) {
    await new Promise((ok, loi) => {
      const s = document.createElement('script');
      s.src = 'https://cdn.jsdelivr.net/npm/es-module-shims@1.10.1/dist/es-module-shims.min.js';
      s.onload = ok; s.onerror = loi;
      document.head.append(s);
    });
  }
  return Promise.all(ds.map(d => coMap ? import(d) : window.importShim(d)));
}

// Khronos PBR Neutral cho màu xám (1 kênh) và hàm ngược (tìm nhị phân) — để nền khung 3D đúng #e4e5e8 sau hậu kỳ
function toneXam(x) {
  const c = x - (x < 0.08 ? x - 6.25 * x * x : 0.04);
  return c < 0.76 ? c : 1 - 0.0576 / (c - 0.52);
}
function nguocToneMap(y) {
  let a = 0, b = 50;
  for (let i = 0; i < 50; i++) { const m = (a + b) / 2; if (toneXam(m) < y) a = m; else b = m; }
  return (a + b) / 2;
}

// Khoá xáo byte (chỉ để file tải trộm không mở thẳng được — không phải mã hoá thật).
const KHOA = [0x4f, 0x54, 0x4c, 0x33, 0x30, 0x9a, 0x17, 0xc4, 0x5e, 0x21, 0x88, 0x6b, 0xd2, 0x03, 0x7f, 0xe9,
  0x35, 0xa6, 0x0c, 0x91, 0x4d, 0xb8, 0x62, 0x1f, 0xf0, 0x2a, 0x97, 0x58, 0xc3, 0x0e, 0x76, 0xbd];
function moXao(buf) {
  const u = new Uint8Array(buf);
  for (let i = 0; i < u.length; i++) u[i] ^= KHOA[i & 31] ^ ((i >>> 8) & 255);
  return u.buffer;
}

async function boot() {
  const ds = ['three', 'three/addons/controls/OrbitControls.js', 'three/addons/loaders/GLTFLoader.js',
    'three/addons/libs/meshopt_decoder.module.js', 'three/addons/loaders/RGBELoader.js'];
  if (!CAM_UNG) ds.push('three/addons/postprocessing/EffectComposer.js', 'three/addons/postprocessing/RenderPass.js',
    'three/addons/postprocessing/GTAOPass.js', 'three/addons/postprocessing/OutputPass.js');
  const [T, { OrbitControls }, { GLTFLoader }, { MeshoptDecoder }, { RGBELoader }, ...pp] = await nap(ds);

  const $ = s => root.querySelector(s);
  const vp = $('.x3d-vp'), cv = $('.x3d-cv'), msg = $('.x3d-msg'), bar = $('.x3d-prog i'), stt = $('.x3d-status');
  const DS = JSON.parse(root.dataset.files);
  const BASE = root.dataset.base;

  // ---------------------------------------------------------------- khung vẽ
  const R = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: false });
  R.setPixelRatio(Math.min(devicePixelRatio || 1, CAM_UNG ? 1.5 : 2));
  R.outputColorSpace = T.SRGBColorSpace;
  R.toneMapping = T.NeutralToneMapping;          // = view transform Khronos PBR Neutral của Cycles
  R.toneMappingExposure = 2 ** -1.3;             // Cycles −1,6 EV; three thiếu nảy sáng gián tiếp nên mở thêm 0,3 EV (canh theo ảnh so 06/12)
  R.shadowMap.enabled = true;
  R.shadowMap.type = T.PCFSoftShadowMap;
  R.shadowMap.autoUpdate = false;
  cv.appendChild(R.domElement);
  R.domElement.addEventListener('mousedown', e => { if (e.button === 1) e.preventDefault(); });
  R.domElement.setAttribute('aria-label', root.dataset.name + ' — mô hình 3D');
  R.domElement.setAttribute('role', 'img');
  R.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); stt.textContent = 'Mất khung đồ hoạ — tải lại trang để xoay tiếp.'; });

  const S = new T.Scene();
  S.background = new T.Color(0xe4e5e8);
  const pm = new T.PMREMGenerator(R);
  const hdr = await new RGBELoader().loadAsync(BASE + '../env/studio_512.hdr');
  // môi trường phản chiếu = HDRI studio + 4 tấm softbox sáng (Cycles thấy được đèn diện tích trong phản chiếu inox,
  // đèn hướng của three thì không) → inox bóng gương có vệt sáng dài như ảnh render
  // Blender: u = 0,5 − atan2(y, −x)/2π (Z đứng); three: u = atan2(z, x)/2π + 0,5 (Y đứng) → ảnh phải LẬT GƯƠNG + lệch nửa vòng
  // thì vệt sáng phản chiếu trên inox mới trùng ảnh Cycles: điểm ảnh mới[x] = cũ[(W/2 − x − 1) mod W]
  {
    const d = hdr.image.data, W = hdr.image.width, H = hdr.image.height, n = new d.constructor(d.length);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const s = ((((W >> 1) - x - 1) % W) + W) % W, a = (y * W + x) * 4, b = (y * W + s) * 4;
      n[a] = d[b]; n[a + 1] = d[b + 1]; n[a + 2] = d[b + 2]; n[a + 3] = d[b + 3];
    }
    hdr.image.data = n;
    hdr.needsUpdate = true;
  }
  const mt = new T.Scene();
  hdr.mapping = T.EquirectangularReflectionMapping;
  mt.background = hdr;
  const tam = (bx, by, bz, w, h, sang, c = [1, 1, 1]) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c[0] * sang, c[1] * sang, c[2] * sang), side: T.DoubleSide }));
    m.position.set(bx, bz, -by).normalize().multiplyScalar(10);
    m.lookAt(0, 0, 0);
    mt.add(m);
  };
  const SB = window.OTL3D_SB || { key: 6, top: 3, rim: 5, strip: 3 };
  tam(2.6, -3.0, 3.4, 6.4, 4.0, SB.key, [1, 0.97, 0.93]);
  tam(0.3, 0, 4.6, 9, 9, SB.top);
  tam(-2.2, 3.4, 3.0, 7.2, 2.0, SB.rim, [0.95, 0.97, 1]);
  tam(-3.8, -1.2, 1.6, 1.2, 7.2, SB.strip);
  // sàn studio xám sáng: Cycles thấy sàn/vách trong phản chiếu lòng khay inox; thiếu nó lòng khay soi xuống nửa cầu tối → đen
  {
    const s = SB.san ?? 0.8;                  // 06/12 so ảnh máy thật: 2,0 làm inox trắng xoá, 0,8 ra bạc có chuyển sắc
    const san = new T.Mesh(new T.CircleGeometry(60, 48), new T.MeshBasicMaterial({ color: new T.Color(s, s, s * 1.02), side: T.DoubleSide }));
    san.rotation.x = -Math.PI / 2; san.position.y = -1.2;
    mt.add(san);
  }
  S.environment = pm.fromScene(mt, 0, 0.1, 100).texture;
  S.environmentIntensity = 1.6;
  hdr.dispose(); pm.dispose();
  // đèn = 4 softbox của Cycles (hướng Blender (x, y, z) → three (x, z, −y)); chỉ đèn chính đổ bóng
  const den = (bx, by, bz, cd, bong = false) => {
    const l = new T.DirectionalLight(0xffffff, cd);
    l.userData.huong = new T.Vector3(bx, bz, -by).normalize();
    if (bong) {
      l.castShadow = true;
      l.shadow.mapSize.setScalar(CAM_UNG ? 1024 : 2048);
      l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02; l.shadow.radius = 4;
    }
    S.add(l, l.target);
    return l;
  };
  const DEN = [den(2.6, -3.0, 3.4, 18, true), den(0.3, 0, 4.6, 10), den(-2.2, 3.4, 3.0, 12), den(-3.8, -1.2, 1.6, 5)];
  const ground = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShadowMaterial({ opacity: 0.2 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  S.add(ground);
  const M = new T.Group();
  S.add(M);

  const cam = new T.PerspectiveCamera(32, 1, 0.01, 200);
  const ctl = new OrbitControls(cam, R.domElement);
  ctl.enableDamping = true;
  ctl.dampingFactor = 0.12;
  ctl.screenSpacePanning = true;
  ctl.zoomToCursor = true;
  ctl.minDistance = 0.4;
  ctl.maxDistance = 30;
  ctl.autoRotateSpeed = 0.9;
  // 07/12 Thành hỏi sao không dùng được chuột giữa → như Inventor / EPLAN / AutoCAD: giữ chuột giữa kéo = dời,
  // Shift + chuột giữa = xoay (OrbitControls tự đổi PAN → ROTATE khi giữ Shift), cuộn = phóng to, nhấp đúp chuột giữa = vừa khung;
  // trái xoay, phải dời; cảm ứng: 1 ngón xoay, 2 ngón dời + phóng
  ctl.mouseButtons = { LEFT: T.MOUSE.ROTATE, MIDDLE: T.MOUSE.PAN, RIGHT: T.MOUSE.PAN };
  ctl.touches = { ONE: T.TOUCH.ROTATE, TWO: T.TOUCH.DOLLY_PAN };
  ctl.addEventListener('change', req);
  ctl.addEventListener('start', () => { tween = null; vp.classList.add('drag'); });
  ctl.addEventListener('end', () => vp.classList.remove('drag'));

  // cảm ứng: mặc định để vuốt cuộn trang; chạm Xoay 3D mới giữ cử chỉ cho mô hình
  const nutCU = $('.x3d-cham');
  function batCU(v) {
    ctl.enabled = v;
    vp.classList.toggle('cu-on', v);
    R.domElement.style.touchAction = v ? 'none' : 'pan-y';     // OrbitControls tự gán 'none' → vuốt trang bị kẹt
    if (nutCU) { nutCU.setAttribute('aria-pressed', String(v)); nutCU.querySelector('span').textContent = v ? 'Xong' : 'Chạm để xoay 3D'; }
  }
  if (CAM_UNG && nutCU) {
    nutCU.hidden = false;
    batCU(false);
    nutCU.addEventListener('click', () => batCU(!ctl.enabled));
    new IntersectionObserver(es => { if (!es[0].isIntersecting) batCU(false); }).observe(vp);
  }

  // ---------------------------------------------------------------- vòng vẽ theo yêu cầu
  let raf = 0, dirty = true, onScreen = true, tween = null;
  function req() { dirty = true; if (!raf && onScreen) raf = requestAnimationFrame(tick); }
  function tick(t) {
    raf = 0;
    const tw = stepTween(t);
    const mv = ctl.update();
    if (dirty || mv || tw || ctl.autoRotate) { draw(); dirty = false; }
    if ((mv || tw || ctl.autoRotate) && onScreen && !raf) raf = requestAnimationFrame(tick);
  }
  new IntersectionObserver(es => { onScreen = es[0].isIntersecting; if (onScreen) req(); }).observe(vp);
  document.addEventListener('visibilitychange', () => { onScreen = !document.hidden; if (onScreen) req(); });

  // máy bàn: đổ bóng khe kẽ GTAO + MSAA 4×; điện thoại / máy tính bảng: vẽ thẳng cho mượt và mát máy
  let comp = null;
  if (pp.length) {
    const [{ EffectComposer }, { RenderPass }, { GTAOPass }, { OutputPass }] = pp;
    comp = new EffectComposer(R, new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, samples: 4 }));
    const ao = new GTAOPass(S, cam, 1, 1);
    ao.updateGtaoMaterial({ radius: 0.2, distanceExponent: 1.4, thickness: 1.2, scale: 1, samples: 16 });
    ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
    ao.blendIntensity = 0.8;
    comp.addPass(new RenderPass(S, cam)); comp.addPass(ao); comp.addPass(new OutputPass());
  }
  // qua hậu kỳ thì nền cũng bị tone map → đặt nền trước tone map sao cho ra đúng #e4e5e8; gọi lại mỗi lần đổi exposure
  function datNen() {
    if (!comp) return;
    const nen = new T.Color(0xe4e5e8);          // hex sRGB → tuyến tính
    S.background = new T.Color(nguocToneMap(nen.r), nguocToneMap(nen.g), nguocToneMap(nen.b)).multiplyScalar(1 / R.toneMappingExposure);
  }
  datNen();
  let veCube = null;                           // ViewCube (gán ở mục khung nhìn)
  function draw() { if (comp) comp.render(); else R.render(S, cam); if (veCube) veCube(); }
  function size() {
    const w = Math.max(cv.clientWidth, 1), h = Math.max(cv.clientHeight, 1);
    R.setSize(w, h, false);
    if (comp) { comp.setPixelRatio(R.getPixelRatio()); comp.setSize(w, h); }
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
    req();
  }
  new ResizeObserver(size).observe(cv);

  // ---------------------------------------------------------------- vật liệu: khuếch tán từ HDRI chỉ 8 % như Cycles
  const KHUECH_TAN = { value: 0.2 };
  const CHUNK = T.ShaderChunk.lights_fragment_maps.replace(
    'iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += uKhuechTan * getIBLIrradiance( geometryNormal );');
  function chuanBi(mt) {
    mt.onBeforeCompile = sh => {
      sh.uniforms.uKhuechTan = KHUECH_TAN;
      sh.fragmentShader = 'uniform float uKhuechTan;\n' + sh.fragmentShader.replace('#include <lights_fragment_maps>', CHUNK);
    };
    mt.customProgramCacheKey = () => 'otl-kt';
    mt.userData.c0 = mt.color.clone();
    return mt;
  }
  // đáy khay = tấm lưới đục lỗ so le 60° như máy thật (lỗ ~5 mm, bước ~8 mm): mặt nạ alpha lặp lại, UV chiếu phẳng
  // theo khung bao của đĩa (GLB không có UV). Nhìn xa mipmap gộp thành inox satin; lại gần thấy từng lỗ.
  let mnLuoi = null;
  function luoiDucLo(o) {
    if (!mnLuoi) {
      const w = 64, h = Math.round(w * Math.sqrt(3)), c = document.createElement('canvas');
      c.width = w; c.height = h;
      const g = c.getContext('2d'), r = w * 0.3125;
      g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#000';
      for (const [x, y] of [[w / 2, h / 2], [0, 0], [w, 0], [0, h], [w, h]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
      mnLuoi = new T.CanvasTexture(c);
      mnLuoi.wrapS = mnLuoi.wrapT = T.RepeatWrapping;
      mnLuoi.anisotropy = R.capabilities.getMaxAnisotropy();
    }
    const ge = o.geometry, p = ge.attributes.position;
    ge.computeBoundingBox();
    const b = ge.boundingBox, sx = b.max.x - b.min.x, sz = b.max.z - b.min.z, uv = new Float32Array(p.count * 2);
    for (let i = 0; i < p.count; i++) { uv[2 * i] = (p.getX(i) - b.min.x) / sx; uv[2 * i + 1] = (p.getZ(i) - b.min.z) / sz; }
    ge.setAttribute('uv', new T.BufferAttribute(uv, 2));
    const so = 1.06 / 0.008;                     // đĩa Ø ~1,06 m / bước lỗ 8 mm
    const m = o.material;
    m.alphaMap = mnLuoi.clone(); m.alphaMap.repeat.set(so, so / Math.sqrt(3));
    m.alphaTest = 0.5; m.alphaToCoverage = true; m.side = T.DoubleSide;
    m.needsUpdate = true;
  }
  const LA_SON = /^OTL_(SonVo|SonTu|Gang)/, LA_XI = /^OTL_Inox/;
  const mats = new Set();
  function apMau(st = ST) {
    if (!st.son) return;
    // 07/12 phối 2 / 3 màu: mỗi vật liệu sơn mang số vùng của cụm (data-files v); mau3d.js cho màu từng vùng
    const mv = z => (st.mauVung ? st.mauVung(z) : { hex: st.tuy || st.son.hex, ht: st.son.ht });
    // 07/12 Thành: khách có thể sơn full cả phần inox, chừa ốc inox → xi son: inox mang sơn thân (vùng 1);
    // ốc là vật liệu riêng OTL_OcInox (không khớp LA_XI) nên vẫn inox
    const sonHet = st.xi && st.xi.k === 'son';
    for (const m0 of mats) {
      const laSon = LA_SON.test(m0.name);
      if (laSon || (sonHet && LA_XI.test(m0.name))) {
        // từng chi tiết (mau3d.js ST.so = 4): màu theo chi tiết của cụm; inox sơn toàn bộ theo chi tiết 0 (thân máy)
        const d = laSon ? m0.userData.cum || {} : { v: 1, c: 0 };
        const c = st.mauCum ? st.mauCum(d) : mv(d.v || 1);
        m0.color.set(c.hex);                     // hex sRGB → three đổi sang tuyến tính (như Blender)
        m0.metalness = 0;
        m0.roughness = (c.ht === 'san' ? 0.58 : 0.30) + (/SonTu/.test(m0.name) ? 0.12 : 0);
        if ('clearcoat' in m0) m0.clearcoat = 0;
      } else if (LA_XI.test(m0.name) && st.xi) {
        m0.color.setRGB(st.xi.c[0], st.xi.c[1], st.xi.c[2]);
        m0.metalness = 1;
        // như ảnh render Cycles: tay đảo / lót khay luôn bóng, đáy lưới satin, vỏ trống theo lựa chọn xi
        m0.roughness = m0.name === 'OTL_InoxBong' ? Math.min(st.xi.r, 0.05)
          : m0.name === 'OTL_InoxLuoi' ? Math.max(st.xi.r, 0.18) : st.xi.r;
      }
    }
    R.shadowMap.needsUpdate = true;
    req();
  }
  ST.ap3d = apMau;

  // ---------------------------------------------------------------- khung nhìn
  const box = new T.Box3(), sph = new T.Sphere();
  const HOME = new T.Vector3(1, 0.55, 1).normalize();
  let r0 = 2;
  function bound() { box.setFromObject(M); return box.getBoundingSphere(sph); }
  function dat(s) {
    const r = s.radius;
    r0 = r;
    ground.scale.setScalar(r * 8);
    ground.position.y = box.min.y;
    for (const l of DEN) {
      l.position.copy(s.center).addScaledVector(l.userData.huong, r * 3);
      l.target.position.copy(s.center);
      if (l.castShadow) {
        const c = l.shadow.camera;
        c.left = c.bottom = -r * 1.4; c.right = c.top = r * 1.4; c.near = r * 0.5; c.far = r * 6;
        c.updateProjectionMatrix();
      }
    }
    ctl.maxDistance = r * 8;
    R.shadowMap.needsUpdate = true;
  }
  function flyTo(center, dir, radius, anim = true) {
    const fov = T.MathUtils.degToRad(cam.fov);
    const aspect = Math.max(cam.aspect, 0.5);
    const fit = Math.max(radius / Math.sin(fov / 2), radius / Math.sin(Math.atan(Math.tan(fov / 2) * aspect)));
    const to = { p: center.clone().addScaledVector(dir, fit * 0.8), t: center.clone() };
    if (!anim) { cam.position.copy(to.p); ctl.target.copy(to.t); cam.lookAt(to.t); req(); return; }
    tween = { t0: performance.now(), dur: 650, p0: cam.position.clone(), q0: ctl.target.clone(), to };
    req();
  }
  function stepTween(now) {
    if (!tween) return false;
    const k = Math.min(1, (now - tween.t0) / tween.dur);
    const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    const a = tween.p0.clone().sub(tween.q0), b = tween.to.p.clone().sub(tween.to.t);
    const la = a.length(), lb = b.length();
    const q = new T.Quaternion().setFromUnitVectors(a.clone().normalize(), b.clone().normalize());
    const tgt = tween.q0.clone().lerp(tween.to.t, e);
    cam.position.copy(tgt).add(a.normalize().applyQuaternion(new T.Quaternion().slerp(q, e)).multiplyScalar(la + (lb - la) * e));
    ctl.target.copy(tgt);
    cam.lookAt(tgt);
    if (k >= 1) tween = null;
    return true;
  }
  const veNha = (anim = true) => { const s = bound(); flyTo(s.center, HOME, s.radius, anim); };

  // ViewCube kiểu Inventor (07/12 lắp lại sau khi lỡ gỡ 06/12): bấm mặt / cạnh / góc → nhìn theo 26 hướng.
  // Nhãn mặt lấy từ thẻ chữ ẩn trong HTML (đã dịch theo thứ tiếng trang); thứ tự mặt BoxGeometry: +X −X +Y −Y +Z −Z.
  const cubeBox = $('.x3d-cube');
  if (cubeBox) {
    const VR = new T.WebGLRenderer({ alpha: true, antialias: true });
    VR.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    VR.setSize(cubeBox.clientWidth || 96, cubeBox.clientHeight || 96, false);
    cubeBox.prepend(VR.domElement);
    const VS = new T.Scene(), VC = new T.OrthographicCamera(-1.75, 1.75, 1.75, -1.75, 0.1, 10);
    const nhan = [...cubeBox.querySelectorAll('[data-mat]')].map(e => e.textContent.trim());
    const cube = new T.Mesh(new T.BoxGeometry(2, 2, 2), nhan.map(n => new T.MeshBasicMaterial({ map: nhanMat(T, n) })));
    VS.add(cube, new T.LineSegments(new T.EdgesGeometry(cube.geometry), new T.LineBasicMaterial({ color: 0x55575c })));
    const diem = new T.Mesh(new T.SphereGeometry(0.36, 16, 12),
      new T.MeshBasicMaterial({ color: 0xdc2626, transparent: true, opacity: 0.55, depthTest: false }));
    diem.visible = false;
    VS.add(diem);
    const tia = new T.Raycaster(), nc = new T.Vector2();
    veCube = () => {
      VC.position.copy(cam.position).sub(ctl.target).normalize().multiplyScalar(4);
      VC.up.copy(cam.up);
      VC.lookAt(0, 0, 0);
      VR.render(VS, VC);
    };
    const huong = ev => {
      const r = VR.domElement.getBoundingClientRect();
      nc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
      tia.setFromCamera(nc, VC);
      const h = tia.intersectObject(cube, false)[0];
      if (!h) return null;
      const p = h.point, v = new T.Vector3(...[p.x, p.y, p.z].map(a => (Math.abs(a) > 0.55 ? Math.sign(a) : 0)));
      return v.lengthSq() ? v : null;
    };
    VR.domElement.addEventListener('pointermove', ev => {
      const v = huong(ev);
      diem.visible = !!v;
      if (v) diem.position.copy(v).multiplyScalar(0.98);
      VR.domElement.style.cursor = v ? 'pointer' : 'default';
      req();
    });
    VR.domElement.addEventListener('pointerleave', () => { diem.visible = false; req(); });
    VR.domElement.addEventListener('click', ev => {
      const v = huong(ev);
      if (!v) return;
      const s = bound();
      flyTo(s.center, v.normalize(), s.radius);
    });
  }

  // nhấp đúp: lấy điểm trên máy làm tâm xoay (như Inventor)
  const ray = new T.Raycaster(), nd = new T.Vector2();
  R.domElement.addEventListener('dblclick', ev => {
    const r = R.domElement.getBoundingClientRect();
    nd.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(nd, cam);
    const h = ray.intersectObject(M, true)[0];
    if (h) flyTo(h.point, cam.position.clone().sub(ctl.target).normalize(), r0 * 0.45);
  });
  // nhấp đúp chuột giữa = vừa khung (như AutoCAD / Inventor); trình duyệt không bắn dblclick cho chuột giữa → tự đếm
  let giuaXuong = null, giuaTruoc = 0;
  R.domElement.addEventListener('pointerdown', ev => { if (ev.button === 1) giuaXuong = { x: ev.clientX, y: ev.clientY }; });
  R.domElement.addEventListener('pointerup', ev => {
    if (ev.button !== 1 || !giuaXuong) return;
    const dungYen = Math.hypot(ev.clientX - giuaXuong.x, ev.clientY - giuaXuong.y) < 5;
    giuaXuong = null;
    if (!dungYen) { giuaTruoc = 0; return; }
    const bay = performance.now();
    if (bay - giuaTruoc < 400) { giuaTruoc = 0; $('[data-a="fit"]')?.click(); }
    else giuaTruoc = bay;
  });

  // ---------------------------------------------------------------- thanh công cụ
  const nut = (a, v) => $(`[data-a="${a}"]`)?.setAttribute('aria-pressed', String(v));
  const bat = a => $(`[data-a="${a}"]`)?.getAttribute('aria-pressed') === 'true';
  let CAFE = null;
  root.addEventListener('click', ev => {
    const b = ev.target.closest('[data-a]');
    if (!b || !root.contains(b)) return;
    switch (b.dataset.a) {
      case 'home': veNha(); break;
      case 'fit': { const s = bound(); flyTo(s.center, cam.position.clone().sub(ctl.target).normalize(), s.radius); break; }
      case 'spin': { const v = !bat('spin'); ctl.autoRotate = v; nut('spin', v); req(); break; }
      case 'full': toanMH(); break;
      // 06/12 Thành: tắt bật cà phê dc — 15 kg cà phê rang trên khay làm nguội
      case 'cafe': { const v = !bat('cafe'); nut('cafe', v); if (CAFE) CAFE.visible = v; R.shadowMap.needsUpdate = true; req(); break; }
    }
  });
  root.addEventListener('keydown', ev => {
    if (ev.target.closest('input,select,textarea')) return;
    const k = ev.key.toLowerCase();
    if (k === 'f') $('[data-a="fit"]').click();
    else if (k === 'h') veNha();
    else return;
    ev.preventDefault();
  });
  // 06/12 Thành: không cho chụp / tải → bỏ hàm chụp PNG; khung vẽ không giữ bộ đệm (preserveDrawingBuffer false)
  // toàn màn hình: iPhone không có Fullscreen API cho phần tử → phóng khung bằng CSS
  function toanMH() {
    const fs = document.fullscreenElement || document.webkitFullscreenElement;
    if (fs) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    else if (root.requestFullscreen || root.webkitRequestFullscreen) (root.requestFullscreen || root.webkitRequestFullscreen).call(root);
    else { const v = !root.classList.contains('x3d-fs'); root.classList.toggle('x3d-fs', v); document.documentElement.classList.toggle('x3d-khoa', v); nut('full', v); if (CAM_UNG) batCU(v); requestAnimationFrame(size); }
  }
  const doiFS = () => { nut('full', (document.fullscreenElement || document.webkitFullscreenElement) === root); requestAnimationFrame(size); };
  document.addEventListener('fullscreenchange', doiFS);
  document.addEventListener('webkitfullscreenchange', doiFS);

  // ---------------------------------------------------------------- nạp cụm (sau cùng: mọi biến đã khai báo)
  size();
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const tong = DS.reduce((a, d) => a + d.bytes, 0);
  let daTai = 0, tris = 0, daDat = false;
  msg.textContent = 'Đang tải mô hình 3D…';
  const kq = await Promise.allSettled(DS.map(d => fetch(BASE + d.f + '.bin')
    .then(r => { if (!r.ok) throw new Error(d.f + ' ' + r.status); return r.arrayBuffer(); })
    .then(b => { daTai += b.byteLength; bar.style.width = (100 * daTai / tong).toFixed(1) + '%'; return loader.parseAsync(moXao(b), ''); })
    .then(gl => {
      gl.scene.traverse(o => {
        if (!o.isMesh) return;
        o.castShadow = o.receiveShadow = true;
        if (!mats.has(o.material)) {
          // d.m: vật liệu riêng trong cụm thuộc chi tiết khác (07/12: ống thoát khói nằm trong cụm khung trên)
          const c = d.m && o.material.name in d.m ? d.m[o.material.name] : d.c || 0;
          chuanBi(o.material); o.material.userData.vung = d.v || 1; o.material.userData.cum = { v: d.v || 1, c }; mats.add(o.material);
        }
        if (o.material.name === 'OTL_InoxLuoi') luoiDucLo(o);
        // 06/12: màu hạt cà phê rang (Blender pha màu ngẫu nhiên theo hạt — glTF không mang được, đặt màu rang vừa ở đây)
        if (o.material.name === 'OTL_CaPheRang') { o.material.color.set('#4a2d1c'); o.material.roughness = 0.42; o.material.metalness = 0; }
        tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
      });
      if (d.f === '15-ca-phe') { CAFE = gl.scene; CAFE.visible = bat('cafe'); }
      M.add(gl.scene);
      apMau();
      if (!daDat) { daDat = true; const s = bound(); dat(s); flyTo(s.center, HOME, s.radius, false); }
      R.shadowMap.needsUpdate = true;
      req();
    })));
  const loi = kq.filter(k => k.status === 'rejected');
  if (loi.length === DS.length) throw loi[0].reason;
  root.classList.add('x3d-ready');
  dat(bound().clone());
  veNha(false);
  apMau();
  msg.textContent = '';
  stt.textContent = loi.length ? `Thiếu ${loi.length} cụm do lỗi mạng — tải lại trang để xem đủ.`
    : `${DS.length} cụm · ${Math.round(tris).toLocaleString('vi-VN')} tam giác`;
  window.__x3d = { S, R, M, cam: () => cam, ctl: () => ctl, draw, apMau, ST, DEN, KHUECH_TAN, T, flyTo, veNha, datNen };
}

// nhãn một mặt ViewCube: chữ in hoa, cỡ chữ co theo độ dài (nhãn tiếng Pháp / Tây Ban Nha dài hơn)
function nhanMat(T, t) {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = '#f4f4f5'; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = '#c9cacd'; g.lineWidth = 4; g.strokeRect(2, 2, 124, 124);
  g.fillStyle = '#2c2e33';
  const s = t.toLocaleUpperCase(document.documentElement.lang || 'vi');
  g.font = `600 ${Math.min(28, Math.floor(180 / Math.max(s.length, 1)))}px Inter, system-ui, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(s, 64, 66, 116);
  const tx = new T.CanvasTexture(c);
  tx.colorSpace = T.SRGBColorSpace;
  tx.anisotropy = 4;
  return tx;
}
})();
