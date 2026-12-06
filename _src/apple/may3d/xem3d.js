// xem3d.js — trình xem 3D kiểu Inventor cho trang máy (Claude 06/12/2026).
// Mô hình = nhiều cụm GLB (meshopt) đã xáo byte; three.js + three-mesh-bvh nạp qua import map khi khung 3D sắp vào màn hình.
// Tính năng: ViewCube 26 hướng, trang chủ / vừa khung, phối cảnh ↔ trực giao, 5 kiểu hiển thị, cây cụm (ẩn / chọn / cô lập),
// mặt cắt X·Y·Z có tô mặt cắt, tách rời, đo khoảng cách, mở cửa tủ điện, nhấp đúp đặt tâm xoay, chụp ảnh, toàn màn hình.
// Script thường (defer), không phải module: three.js nạp bằng import() động qua import map khi khung 3D sắp hiện.
(() => {
const root = document.querySelector('.x3d');
if (!root) return;
// bảng màu dùng chung với Blender (mau_otl30.json): sơn ngoại quan + xi inox; ST = lựa chọn hiện tại
const MAU = JSON.parse(root.dataset.mau || '{"son":[],"xi":[],"goc_anh":[]}');
const ST = { son: MAU.son[0] && MAU.son[0].k, xi: MAU.xi[0] && MAU.xi[0].k, tuy: null, ap3d: null, chup: null };
init(root);

// ---------------------------------------------------------------- chọn màu + dải ảnh render bên dưới (chạy cả khi 3D chưa nạp)
function mauUI(root) {
  const sec = root.closest('section') || document;
  const base = root.dataset.base;
  const shots = [...sec.querySelectorAll('.x3d-shots a[data-goc]')];
  const tenAnh = sec.querySelector('.x3d-shots-ten');
  const tenOf = (ds, k) => (ds.find(x => x.k === k) || {}).ten || '';
  const duong = (g, s, x, w) => `${base}bt/${g}__${s}__${x}_${w}.webp`;
  function capNhatAnh() {
    const xiT = tenOf(MAU.xi, ST.xi);
    if (ST.tuy) {
      if (!ST.chup) { if (tenAnh) tenAnh.textContent = 'Màu tự chọn: ảnh xem nhanh hiện sau khi mô hình 3D nạp xong.'; return; }
      for (const a of shots) {
        const url = ST.chup(a.dataset.goc);
        a.querySelector('img').src = url;
        a.href = url; a.download = `OTL-30_${a.dataset.goc}_${ST.tuy.slice(1)}_${ST.xi}.webp`; a.removeAttribute('target');
      }
      if (tenAnh) tenAnh.textContent = `Ảnh xem nhanh từ mô hình 3D · sơn tự chọn ${ST.tuy.toUpperCase()} · ${xiT}. Màu có sẵn trong bảng có ảnh render Blender.`;
      return;
    }
    for (const a of shots) {
      a.querySelector('img').src = duong(a.dataset.goc, ST.son, ST.xi, 800);
      a.href = duong(a.dataset.goc, ST.son, ST.xi, 1920); a.removeAttribute('download'); a.target = '_blank';
    }
    if (tenAnh) tenAnh.textContent = `Ảnh render Blender (Cycles) · sơn ${tenOf(MAU.son, ST.son)} · ${xiT}`;
  }
  function napTruoc(nhom, k) {      // rê lên ô màu → tải sẵn 3 ảnh để bấm là hiện liền
    for (const a of shots) {
      const s = nhom === 'son' ? k : ST.son, x = nhom === 'xi' ? k : ST.xi;
      new Image().src = duong(a.dataset.goc, s, x, 800);
    }
  }
  function nhan(nhom, t) { const e = root.querySelector(`[data-ten-nhom="${nhom}"]`); if (e) e.textContent = t; }
  root.querySelectorAll('.x3d-sw button[data-nhom]').forEach(b => {
    b.addEventListener('pointerenter', () => napTruoc(b.dataset.nhom, b.dataset.k));
    b.addEventListener('click', () => {
      const nhom = b.dataset.nhom;
      ST[nhom] = b.dataset.k;
      if (nhom === 'son') { ST.tuy = null; root.querySelector('.x3d-tuy')?.classList.remove('on'); }
      root.querySelectorAll(`.x3d-sw button[data-nhom="${nhom}"]`).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      nhan(nhom, tenOf(MAU[nhom], ST[nhom]));
      ST.ap3d && ST.ap3d(ST);
      capNhatAnh();
    });
  });
  const tuy = root.querySelector('.x3d-tuy input');
  let hen = 0;
  tuy?.addEventListener('input', () => {
    ST.tuy = tuy.value;
    root.querySelectorAll('.x3d-sw button[data-nhom="son"]').forEach(x => x.setAttribute('aria-pressed', 'false'));
    root.querySelector('.x3d-tuy').classList.add('on');
    nhan('son', 'Tự chọn ' + tuy.value.toUpperCase());
    ST.ap3d && ST.ap3d(ST);
    clearTimeout(hen); hen = setTimeout(capNhatAnh, 450);       // chụp lại ảnh khi ngừng kéo màu
  });
  ST.capNhatAnh = capNhatAnh;
  capNhatAnh();
}

function init(root) {
  mauUI(root);
  if (location.protocol === 'file:') {      // mở file trực tiếp: trình duyệt chặn fetch mô hình → giữ ảnh render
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
    boot(root).catch(err => {
      console.error(err);
      root.classList.add('x3d-err');
      const m = root.querySelector('.x3d-msg');
      if (m) m.textContent = 'Không mở được mô hình 3D trên trình duyệt này. Hãy thử Chrome, Edge hoặc Safari bản mới.';
    });
  };
  const io = new IntersectionObserver(es => {
    if (es.some(e => e.isIntersecting)) { io.disconnect(); go(); }
  }, { rootMargin: '500px 0px' });
  io.observe(root);
  root.querySelector('.x3d-go')?.addEventListener('click', go);
}

// Khoá xáo byte (chỉ để file tải trộm không mở thẳng được — không phải mã hoá thật).
const KHOA = [0x4f, 0x54, 0x4c, 0x33, 0x30, 0x9a, 0x17, 0xc4, 0x5e, 0x21, 0x88, 0x6b, 0xd2, 0x03, 0x7f, 0xe9,
  0x35, 0xa6, 0x0c, 0x91, 0x4d, 0xb8, 0x62, 0x1f, 0xf0, 0x2a, 0x97, 0x58, 0xc3, 0x0e, 0x76, 0xbd];
function moXao(buf) {
  const u = new Uint8Array(buf);
  for (let i = 0; i < u.length; i++) u[i] ^= KHOA[i & 31] ^ ((i >>> 8) & 255);
  return u.buffer;
}

const NHAN_MAT = ['PHẢI', 'TRÁI', 'TRÊN', 'DƯỚI', 'TRƯỚC', 'SAU'];   // thứ tự mặt BoxGeometry: +X −X +Y −Y +Z −Z
const MAU_CAT = 'vec3(0.80,0.15,0.13)';

async function boot(root) {
  const [T, { OrbitControls }, { GLTFLoader }, { MeshoptDecoder }, { RoomEnvironment }, BVH,
    { EffectComposer }, { RenderPass }, { GTAOPass }, { OutputPass }] = await Promise.all([
    import('three'), import('three/addons/controls/OrbitControls.js'), import('three/addons/loaders/GLTFLoader.js'),
    import('three/addons/libs/meshopt_decoder.module.js'), import('three/addons/environments/RoomEnvironment.js'),
    import('three-mesh-bvh'),
    import('three/addons/postprocessing/EffectComposer.js'), import('three/addons/postprocessing/RenderPass.js'),
    import('three/addons/postprocessing/GTAOPass.js'), import('three/addons/postprocessing/OutputPass.js')]);
  T.Mesh.prototype.raycast = BVH.acceleratedRaycast;
  T.BufferGeometry.prototype.computeBoundsTree = BVH.computeBoundsTree;

  const $ = s => root.querySelector(s);
  const $$ = s => [...root.querySelectorAll(s)];
  const vp = $('.x3d-vp'), cv = $('.x3d-cv'), msg = $('.x3d-msg'), bar = $('.x3d-prog i'), tip = $('.x3d-tip');
  const stt = $('.x3d-status'), measBox = $('.x3d-meas');
  const DS = JSON.parse(root.dataset.files);
  const BASE = root.dataset.base;
  const CUA = DS.findIndex(d => d.door);     // cụm cửa tủ: GLB có nút bản lề "BanLeCuaTu" (Blender, đang đóng)

  // ---------------------------------------------------------------- khung vẽ
  const R = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  R.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  R.outputColorSpace = T.SRGBColorSpace;
  R.toneMapping = T.NeutralToneMapping;      // = "Khronos PBR Neutral" của ảnh Cycles: giữ đúng màu sơn / xi
  R.toneMappingExposure = 0.9;
  R.shadowMap.enabled = true;
  R.shadowMap.type = T.PCFSoftShadowMap;
  R.shadowMap.autoUpdate = false;
  cv.appendChild(R.domElement);
  R.domElement.addEventListener('mousedown', e => { if (e.button === 1) e.preventDefault(); });   // chặn cuộn tự động của Windows
  R.domElement.setAttribute('aria-label', root.dataset.name + ' — mô hình 3D');
  R.domElement.setAttribute('role', 'img');

  const S = new T.Scene();
  S.background = new T.Color(0xe4e5e8);
  const pm = new T.PMREMGenerator(R);
  // Phòng studio ảo = đúng 4 đèn khổ lớn của cảnh Cycles (web3d_3: Key, Rim, Top, Fill) trên nền xám.
  // Kim loại / xi phản chiếu các tấm sáng này như ảnh Blender (HDRI studio.exr phần lớn tối → inox ra đen).
  S.environment = pm.fromScene(phongStudio(T), 0.01).texture;
  S.environmentIntensity = 1.0;
  S.add(new T.HemisphereLight(0xffffff, 0x9a9da3, 0.55));
  const sun = new T.DirectionalLight(0xffffff, 1.5);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  S.add(sun, sun.target);
  const ground = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShadowMaterial({ opacity: 0.16 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  S.add(ground);

  const M = new T.Group();            // máy (m, Y đứng — Blender đã đổi trục khi xuất); mặt trước máy quay về +Z
  S.add(M);

  const persp = new T.PerspectiveCamera(32, 1, 0.01, 200);
  const ortho = new T.OrthographicCamera(-1, 1, 1, -1, -100, 200);
  let cam = persp;
  let ctl = mkCtl(cam);
  let orthoHalf = 2;

  function mkCtl(c, target) {
    const k = new OrbitControls(c, R.domElement);
    k.enableDamping = true;
    k.dampingFactor = 0.12;
    k.screenSpacePanning = true;
    k.zoomToCursor = true;
    k.minDistance = 0.15;
    k.maxDistance = 40;
    k.autoRotateSpeed = 0.9;
    // như Blender: chuột giữa = xoay, Shift + chuột giữa = dời (OrbitControls: ROTATE + Shift → PAN); trái xoay, phải dời
    k.mouseButtons = { LEFT: T.MOUSE.ROTATE, MIDDLE: T.MOUSE.ROTATE, RIGHT: T.MOUSE.PAN };
    if (target) k.target.copy(target);
    k.addEventListener('change', req);
    k.addEventListener('start', () => { stopTween(); vp.classList.add('drag'); });
    k.addEventListener('end', () => vp.classList.remove('drag'));
    return k;
  }

  // ---------------------------------------------------------------- vòng vẽ theo yêu cầu
  let raf = 0, dirty = true, onScreen = true, tween = null, anim = [];
  function req() { dirty = true; if (!raf && onScreen) raf = requestAnimationFrame(tick); }
  function tick(t) {
    raf = 0;
    const tw = stepTween(t);
    const an = stepAnim(t);
    const mv = ctl.update();
    if (dirty || mv || tw || an || ctl.autoRotate) { draw(); dirty = false; }
    // ctl.update() phát 'change' → req() có thể đã xếp khung: KHÔNG xếp thêm (trước đây nhân đôi mỗi khung → treo trang)
    if ((mv || tw || an || ctl.autoRotate) && onScreen && !raf) raf = requestAnimationFrame(tick);
  }
  new IntersectionObserver(es => { onScreen = es[0].isIntersecting; if (onScreen) req(); }).observe(vp);

  // hậu kỳ cho kiểu "Thực tế": đổ bóng khe kẽ GTAO + khử răng cưa MSAA 4× (tắt trên điện thoại cho mượt)
  const coAO = !matchMedia('(pointer:coarse)').matches;
  const rt = new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, samples: 4 });
  const comp = new EffectComposer(R, rt);
  const rp = new RenderPass(S, persp);
  const ao = new GTAOPass(S, persp, 1, 1);
  ao.updateGtaoMaterial({ radius: 0.22, distanceExponent: 1.4, thickness: 1.2, scale: 1, samples: 16 });
  ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
  ao.blendIntensity = 0.85;
  comp.addPass(rp); comp.addPass(ao); comp.addPass(new OutputPass());

  function size() {
    const w = Math.max(cv.clientWidth, 1), h = Math.max(cv.clientHeight, 1);
    R.setSize(w, h, false);
    comp.setPixelRatio(R.getPixelRatio());
    comp.setSize(w, h);
    persp.aspect = w / h;
    persp.updateProjectionMatrix();
    setOrthoFrustum();
    req();
  }
  function setOrthoFrustum() {
    const w = Math.max(cv.clientWidth, 1), h = Math.max(cv.clientHeight, 1);
    ortho.left = -orthoHalf * w / h; ortho.right = orthoHalf * w / h;
    ortho.top = orthoHalf; ortho.bottom = -orthoHalf;
    ortho.updateProjectionMatrix();
  }
  new ResizeObserver(size).observe(cv);

  // ---------------------------------------------------------------- nạp cụm
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const G = [];             // {g: Group, meshes: [], name, tris}
  const meshes = [];

  function them(i, sc) {
    const d = DS[i];
    const g = new T.Group();
    g.name = d.n;
    let tris = 0;
    const ms = [];
    sc.traverse(o => {
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true;
      o.material = chuanBi(o.material);
      o.userData.mat0 = o.material;
      o.userData.gi = i;
      o.geometry.computeBoundsTree();
      tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
      ms.push(o);
    });
    g.add(sc);
    const piv = d.door ? sc.getObjectByName('BanLeCuaTu') : null;
    if (piv) { piv.userData.dong = piv.rotation.y; g.userData.piv = piv; }
    M.add(g);
    G[i] = { g, meshes: ms, name: d.n, tris };
    meshes.push(...ms);
    ap(ms);
    const li = $$('.x3d-tree li')[i];
    li?.classList.add('ok');
    li?.querySelector('.tc')?.replaceChildren(fmt(tris));
    if (!fitted) { fitAll(false, true); }
    R.shadowMap.needsUpdate = true;
    req();
  }

  function chuanBi(mt) {             // giữ nguyên vật liệu PBR từ Blender, chỉ thêm đẩy lớp cho nét cạnh + tô mặt cắt
    mt.polygonOffset = true; mt.polygonOffsetFactor = 1; mt.polygonOffsetUnits = 1;
    mt.userData.c0 = mt.color.clone();
    tMatCat(mt);
    return mt;
  }
  function tMatCat(mt) {   // mặt sau (chỉ lộ ra qua mặt cắt) tô đỏ như vùng gạch của Inventor
    mt.onBeforeCompile = sh => {
      sh.fragmentShader = sh.fragmentShader.replace('#include <dithering_fragment>',
        `#include <dithering_fragment>\nif(!gl_FrontFacing) gl_FragColor = vec4(${MAU_CAT},1.0);`);
    };
    mt.customProgramCacheKey = () => 'cat';
  }

  // ---------------------------------------------------------------- khung nhìn
  const box = new T.Box3(), sph = new T.Sphere();
  let fitted = false;
  const HOME = new T.Vector3(1, 0.55, 1).normalize();
  function bound(list) {
    box.makeEmpty();
    for (const x of list) if (x.g.visible) box.expandByObject(x.g);
    if (box.isEmpty()) for (const x of list) box.expandByObject(x.g);
    return box.getBoundingSphere(sph);
  }
  function fitAll(anim = true, keepDir = false) {
    const s = bound(G.filter(Boolean));
    if (!fitted) { fitted = true; dat(s); }
    const dir = keepDir && fitted ? HOME : dirNow();
    flyTo(s.center, dir, s.radius, anim);
  }
  function dat(s) {             // đèn, bóng, mặt đất theo cỡ máy
    const r = s.radius;
    ground.scale.setScalar(r * 8);
    sun.position.copy(s.center).add(new T.Vector3(r * 1.2, r * 2.4, r * 1.6));
    sun.target.position.copy(s.center);
    const c = sun.shadow.camera;
    c.left = c.bottom = -r * 1.6; c.right = c.top = r * 1.6; c.near = 0.1; c.far = r * 6;
    c.updateProjectionMatrix();
    orthoHalf = r * 1.15;
    setOrthoFrustum();
  }
  function dirNow() { return cam.position.clone().sub(ctl.target).normalize(); }
  function upFor(dir) {
    if (Math.abs(dir.y) > 0.999) return new T.Vector3(0, 0, dir.y > 0 ? -1 : 1);
    return new T.Vector3(0, 1, 0);
  }
  function flyTo(center, dir, radius, anim = true) {
    const fov = T.MathUtils.degToRad(persp.fov);
    const aspect = Math.max(persp.aspect, 0.4);
    const fit = Math.max(radius / Math.sin(fov / 2), radius / Math.sin(Math.atan(Math.tan(fov / 2) * aspect)));
    const dist = fit * 0.8;           // cầu bao rộng hơn máy thật → thu lại cho máy đầy khung
    const to = { p: center.clone().add(dir.clone().multiplyScalar(cam.isOrthographicCamera ? radius * 4 : dist)),
      t: center.clone(), up: upFor(dir), z: cam.isOrthographicCamera ? orthoHalf / (radius * 0.85) : cam.zoom };
    if (!anim) { cam.position.copy(to.p); ctl.target.copy(to.t); cam.up.copy(to.up); cam.zoom = to.z; cam.updateProjectionMatrix(); cam.lookAt(to.t); req(); return; }
    tween = { t0: performance.now(), dur: 650, p0: cam.position.clone(), t0v: ctl.target.clone(), u0: cam.up.clone(), z0: cam.zoom, to };
    req();
  }
  function stepTween(now) {
    if (!tween) return false;
    const k = Math.min(1, (now - tween.t0) / tween.dur);
    const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    const { to } = tween;
    // nội suy theo cầu quanh tâm để camera đi vòng cung, không xuyên qua máy
    const a = tween.p0.clone().sub(tween.t0v), b = to.p.clone().sub(to.t);
    const la = a.length(), lb = b.length();
    const q = new T.Quaternion().setFromUnitVectors(a.clone().normalize(), b.clone().normalize());
    const qe = new T.Quaternion().slerp(q, e);
    const tgt = tween.t0v.clone().lerp(to.t, e);
    cam.position.copy(tgt).add(a.normalize().applyQuaternion(qe).multiplyScalar(la + (lb - la) * e));
    cam.up.copy(tween.u0).lerp(to.up, e).normalize();
    ctl.target.copy(tgt);
    cam.zoom = tween.z0 + (to.z - tween.z0) * e;
    cam.updateProjectionMatrix();
    cam.lookAt(tgt);
    if (k >= 1) { tween = null; cam.up.copy(to.up); }
    dirty = true;
    return true;
  }
  function stopTween() { tween = null; }

  function setProj(o) {
    const want = o ? ortho : persp;
    if (want === cam) return;
    const tgt = ctl.target.clone(), dir = dirNow(), dist = cam.position.distanceTo(tgt);
    if (o) {
      const half = dist * Math.tan(T.MathUtils.degToRad(persp.fov) / 2) / persp.zoom;
      ortho.zoom = orthoHalf / half;
      ortho.position.copy(tgt).add(dir.multiplyScalar(Math.max(dist, sph.radius * 4)));
    } else {
      const half = orthoHalf / ortho.zoom;
      const d = half / Math.tan(T.MathUtils.degToRad(persp.fov) / 2);
      persp.zoom = 1;
      persp.position.copy(tgt).add(dir.multiplyScalar(d));
    }
    want.up.copy(cam.up);
    want.updateProjectionMatrix();
    ctl.dispose();
    cam = want;
    ctl = mkCtl(cam, tgt);
    ctl.autoRotate = $('[data-a="spin"]').getAttribute('aria-pressed') === 'true';
    cam.lookAt(tgt);
    req();
  }

  // ---------------------------------------------------------------- vẽ + ViewCube
  const VR = new T.WebGLRenderer({ alpha: true, antialias: true });
  VR.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  const cubeBox = $('.x3d-cube');
  VR.setSize(cubeBox.clientWidth || 104, cubeBox.clientHeight || 104, false);
  cubeBox.prepend(VR.domElement);
  const VS = new T.Scene();
  const VC = new T.OrthographicCamera(-1.75, 1.75, 1.75, -1.75, 0.1, 10);
  const cube = new T.Mesh(new T.BoxGeometry(2, 2, 2), NHAN_MAT.map(n => new T.MeshBasicMaterial({ map: nhanMat(T, n) })));
  VS.add(cube, new T.LineSegments(new T.EdgesGeometry(cube.geometry), new T.LineBasicMaterial({ color: 0x55575c })));
  const vcHover = new T.Mesh(new T.SphereGeometry(0.36, 16, 12), new T.MeshBasicMaterial({ color: 0xdc2626, transparent: true, opacity: 0.55, depthTest: false }));
  vcHover.visible = false;
  VS.add(vcHover);

  function draw() {
    if (coAO && kieu === 'real' && cam === persp) comp.render();     // GTAO chỉ dựng cho camera phối cảnh
    else R.render(S, cam);
    const d = dirNow();
    VC.position.copy(d).multiplyScalar(4);
    VC.up.copy(cam.up);
    VC.lookAt(0, 0, 0);
    VR.render(VS, VC);
    veDo();
  }

  const ray = new T.Raycaster();
  ray.firstHitOnly = true;
  const nd = new T.Vector2();
  function huongCube(ev) {
    const r = VR.domElement.getBoundingClientRect();
    nd.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(nd, VC);
    const h = ray.intersectObject(cube, false)[0];
    if (!h) return null;
    const p = h.point, v = new T.Vector3(
      Math.abs(p.x) > 0.55 ? Math.sign(p.x) : 0, Math.abs(p.y) > 0.55 ? Math.sign(p.y) : 0, Math.abs(p.z) > 0.55 ? Math.sign(p.z) : 0);
    return v.lengthSq() ? v : null;
  }
  VR.domElement.addEventListener('pointermove', ev => {
    const v = huongCube(ev);
    vcHover.visible = !!v;
    if (v) vcHover.position.copy(v).multiplyScalar(0.98);
    VR.domElement.style.cursor = v ? 'pointer' : 'default';
    req();
  });
  VR.domElement.addEventListener('pointerleave', () => { vcHover.visible = false; req(); });
  VR.domElement.addEventListener('click', ev => {
    const v = huongCube(ev);
    if (!v) return;
    const s = bound(G.filter(Boolean));
    flyTo(s.center, v.normalize(), s.radius);
  });

  // ---------------------------------------------------------------- kiểu hiển thị
  let kieu = 'real', chon = -1, hover = -1, cat = null;
  const lineMat = { edges: new T.LineBasicMaterial({ color: 0x15171a, transparent: true, opacity: 0.5 }),
    hidden: new T.LineBasicMaterial({ color: 0x15171a }),
    xray: new T.LineBasicMaterial({ color: 0x2b2f36, transparent: true, opacity: 0.22, depthWrite: false }) };
  const trang = new T.MeshBasicMaterial({ color: 0xffffff, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const trangChon = trang.clone(); trangChon.color.setHex(0xcfdcff);
  const trangHover = trang.clone(); trangHover.color.setHex(0xe8eeff);
  [trang, trangChon, trangHover].forEach(tMatCat);
  const cache = new Map();
  function bien(mt, ten, f) {
    let c = cache.get(mt);
    if (!c) cache.set(mt, c = {});
    if (!c[ten]) { c[ten] = mt.clone(); f(c[ten]); tMatCat(c[ten]); }
    return c[ten];
  }
  function ap(list = meshes) {
    const canh = kieu === 'edges' || kieu === 'hidden' || kieu === 'xray';
    const side = cat ? T.DoubleSide : T.FrontSide;
    for (const m of list) {
      const gi = m.userData.gi, m0 = m.userData.mat0;
      const sel = gi === chon, hov = gi === hover && !sel;
      let mt;
      if (kieu === 'wire') mt = bien(m0, 'wire', x => { x.wireframe = true; });
      else if (kieu === 'hidden') mt = sel ? trangChon : hov ? trangHover : trang;
      else if (kieu === 'xray' && !sel) mt = bien(m0, 'xray', x => { x.transparent = true; x.opacity = 0.16; x.depthWrite = false; });
      else mt = m0;
      if (mt.emissive) {
        const e = (kieu === 'xray' || kieu === 'hidden') ? 0 : sel ? 0x1d4ed8 : hov ? 0x3b82f6 : 0;
        mt.emissive.setHex(e);
        mt.emissiveIntensity = sel ? 0.42 : 0.22;
      }
      if (mt.side !== side) { mt.side = side; mt.needsUpdate = true; }
      m.material = mt;
      m.castShadow = kieu === 'real' || kieu === 'edges';
      let ln = m.userData.line;
      if (canh && !ln) {
        ln = new T.LineSegments(new T.EdgesGeometry(m.geometry, 28), lineMat.edges);
        ln.raycast = () => {};
        m.add(ln);
        m.userData.line = ln;
      }
      if (ln) { ln.visible = canh; ln.material = lineMat[kieu] || lineMat.edges; }
    }
    ground.visible = kieu === 'real' || kieu === 'edges';
    R.shadowMap.needsUpdate = true;
    req();
  }
  // màu sơn ngoại quan (OTL_SonVo / SonTu / Gang) + màu xi (OTL_Inox) — cùng bảng mau_otl30.json với Blender
  const LA_SON = /^OTL_(SonVo|SonTu|Gang)/, LA_XI = /^OTL_Inox/, XI_ENV = 1.15;
  function apMau(st) {
    const son = MAU.son.find(s => s.k === st.son), xi = MAU.xi.find(x => x.k === st.xi);
    const daLam = new Set();
    for (const m of meshes) {
      const m0 = m.userData.mat0;
      if (daLam.has(m0)) continue;
      daLam.add(m0);
      if (LA_SON.test(m0.name)) {
        if (st.tuy) m0.color.set(st.tuy);                 // hex sRGB → three tự đổi sang tuyến tính (như Blender)
        else if (!son || son.goc) m0.color.copy(m0.userData.c0);
        else m0.color.set(son.hex);
      } else if (LA_XI.test(m0.name) && xi) {
        m0.color.setRGB(xi.c[0], xi.c[1], xi.c[2]);      // hệ số phản xạ kim loại thật, tuyến tính
        m0.roughness = xi.r;
        m0.envMapIntensity = XI_ENV;                      // bù đèn khổ lớn mà Cycles phản chiếu được, three thì không
      } else continue;
      const c = cache.get(m0);
      if (c) for (const k in c) { c[k].color.copy(m0.color); c[k].roughness = m0.roughness; c[k].envMapIntensity = m0.envMapIntensity; }
    }
    R.shadowMap.needsUpdate = true;
    req();
  }
  ST.ap3d = apMau;

  // ảnh "xem nhanh" cho màu tự chọn (chưa có ảnh Blender): chụp từ khung 3D theo đúng 3 góc camera của Cycles
  function chupGoc(goc) {
    const tmp = new T.PerspectiveCamera(32, 16 / 9, 0.01, 200);
    const all = new T.Box3();
    G.forEach(x => x && all.expandByObject(x.g));
    let tam = all.getCenter(new T.Vector3()), r = all.getSize(new T.Vector3()).length() / 2;
    let dir, fov = 32, them = 0.78;                        // hướng Blender (x, y, z) → three (x, z, −y)
    if (goc === 'truoc') { dir = new T.Vector3(0.22, 0.14, 1); fov = 24; them = 0.74; }
    else if (goc === 'sau-trai') dir = new T.Vector3(-1, 0.5, -1);
    else {
      const b = new T.Box3().setFromObject(G[3].g);
      tam = b.getCenter(new T.Vector3()); r = b.getSize(new T.Vector3()).length() / 2 * 1.05;
      dir = new T.Vector3(0.5, 0.3, 1); fov = 30; them = 0.9;
    }
    const fv = T.MathUtils.degToRad(fov) / 2, fh = Math.atan(Math.tan(fv) * 16 / 9);
    tmp.fov = fov; tmp.updateProjectionMatrix();
    tmp.position.copy(tam).add(dir.normalize().multiplyScalar(Math.max(r / Math.sin(fv), r / Math.sin(fh)) * them));
    tmp.lookAt(tam);
    R.setSize(1280, 720, false);
    R.render(S, tmp);
    const url = R.domElement.toDataURL('image/webp', 0.9);
    size(); draw();
    return url;
  }
  ST.chup = chupGoc;

  // ---------------------------------------------------------------- cây cụm
  const lis = $$('.x3d-tree li');
  function chonCum(i, bay = false) {
    chon = i;
    lis.forEach((li, k) => li.classList.toggle('sel', k === i));
    ap();
    if (i >= 0 && G[i]) {
      stt.textContent = `${G[i].name} · ${fmt(G[i].tris)} tam giác`;
      if (bay) { const s = bound([G[i]]); flyTo(s.center, dirNow(), Math.max(s.radius, 0.2)); }
    } else if (!doMode) stt.textContent = '';
  }
  function hien(i, v) {
    if (!G[i]) return;
    G[i].g.visible = v;
    lis[i].classList.toggle('off', !v);
    lis[i].querySelector('.eye').setAttribute('aria-pressed', String(v));
    R.shadowMap.needsUpdate = true;
    req();
  }
  lis.forEach((li, i) => {
    li.querySelector('.eye').addEventListener('click', () => hien(i, !(G[i]?.g.visible ?? true)));
    const nm = li.querySelector('.nm');
    nm.addEventListener('click', () => chonCum(chon === i ? -1 : i, chon !== i));
    nm.addEventListener('dblclick', () => coLap(i));
    li.querySelector('.iso')?.addEventListener('click', () => coLap(i));
    li.addEventListener('pointerenter', () => { hover = i; ap(G[i]?.meshes || []); });
    li.addEventListener('pointerleave', () => { hover = -1; ap(G[i]?.meshes || []); });
  });
  function coLap(i) {
    G.forEach((x, k) => x && hien(k, k === i));
    chonCum(i, true);
  }
  $('[data-a="all"]')?.addEventListener('click', () => { G.forEach((x, k) => x && hien(k, true)); chonCum(-1); fitAll(); });

  // ---------------------------------------------------------------- chọn / rê trên khung 3D
  function trung(ev) {
    const r = R.domElement.getBoundingClientRect();
    nd.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(nd, cam);
    const vis = meshes.filter(m => m.visible && G[m.userData.gi].g.visible);
    const hs = ray.intersectObjects(vis, false);
    return hs.find(h => !cat || cat.distanceToPoint(h.point) >= 0) || null;
  }
  let down = null, moveQ = null;
  R.domElement.addEventListener('pointerdown', ev => { down = { x: ev.clientX, y: ev.clientY, t: performance.now() }; });
  R.domElement.addEventListener('pointerup', ev => {
    if (!down) return;
    const tap = Math.hypot(ev.clientX - down.x, ev.clientY - down.y) < 6 && performance.now() - down.t < 500;
    down = null;
    if (!tap) return;
    if (!doMode) return;      // 06/12: không tô màu cụm khi bấm — khung 3D để xem đúng màu máy
    const h = trung(ev);
    if (h) diemDo(h.point);
  });
  R.domElement.addEventListener('dblclick', ev => {          // như Inventor: nhấp đúp lấy điểm làm tâm xoay
    const h = trung(ev);
    if (!h) return;
    flyTo(h.point, dirNow(), cam.position.distanceTo(ctl.target) * 0.55 * Math.sin(T.MathUtils.degToRad(persp.fov / 2)) * 2);
  });
  R.domElement.addEventListener('pointermove', ev => {
    if (!root.querySelector('.x3d-tree')) return;    // không có cây cụm → không rê tô màu / chú thích tên
    if (ev.pointerType !== 'mouse' || ev.buttons) return;
    moveQ = ev;
    if (moveQ.__q) return;
    requestAnimationFrame(() => {
      const e = moveQ; moveQ = null;
      if (!e) return;
      const h = trung(e);
      const gi = h ? h.object.userData.gi : -1;
      if (gi !== hover) {
        const old = hover; hover = gi;
        ap([...(G[old]?.meshes || []), ...(G[gi]?.meshes || [])]);
      }
      if (h && !doMode) {
        tip.textContent = G[gi].name;
        const r = vp.getBoundingClientRect();
        tip.style.transform = `translate(${e.clientX - r.left + 14}px,${e.clientY - r.top + 14}px)`;
        tip.hidden = false;
      } else tip.hidden = true;
    });
  });
  R.domElement.addEventListener('pointerleave', () => { tip.hidden = true; if (hover >= 0) { const o = hover; hover = -1; ap(G[o]?.meshes || []); } });

  // ---------------------------------------------------------------- đo khoảng cách
  let doMode = false, diem = [];
  const doLine = new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(), new T.Vector3()]),
    new T.LineBasicMaterial({ color: 0xdc2626, depthTest: false }));
  doLine.renderOrder = 10; doLine.visible = false; doLine.frustumCulled = false;
  S.add(doLine);
  const dots = [0, 1].map(() => { const d = document.createElement('i'); d.className = 'x3d-dot'; d.hidden = true; vp.append(d); return d; });
  const nhanDo = document.createElement('b'); nhanDo.className = 'x3d-len'; nhanDo.hidden = true; vp.append(nhanDo);
  function diemDo(p) {
    if (diem.length >= 2) diem = [];
    diem.push(p.clone());
    if (diem.length === 2) {
      doLine.geometry.setFromPoints(diem);
      const d = diem[1].clone().sub(diem[0]);
      const mm = v => Math.round(Math.abs(v) * 1000).toLocaleString('vi-VN');
      nhanDo.textContent = mm(d.length()) + ' mm';
      measBox.innerHTML = `<b>${mm(d.length())} mm</b><span>ngang ${mm(d.x)} · cao ${mm(d.y)} · sâu ${mm(d.z)}</span>`;
    } else measBox.innerHTML = '<span>Chọn điểm thứ hai.</span>';
    req();
  }
  const pv = new T.Vector3();
  function chieu(p, el) {
    pv.copy(p).project(cam);
    const show = pv.z < 1;
    el.hidden = !show;
    if (show) el.style.transform = `translate(${(pv.x + 1) / 2 * cv.clientWidth}px,${(1 - pv.y) / 2 * cv.clientHeight}px)`;
  }
  function veDo() {
    const on = doMode && diem.length;
    dots.forEach((d, k) => { if (on && diem[k]) chieu(diem[k], d); else d.hidden = true; });
    doLine.visible = on && diem.length === 2;
    if (on && diem.length === 2) chieu(diem[0].clone().add(diem[1]).multiplyScalar(0.5), nhanDo); else nhanDo.hidden = true;
  }
  function batDo(v) {
    doMode = v;
    diem = [];
    vp.classList.toggle('do', v);
    measBox.hidden = !v;
    measBox.innerHTML = '<span>Chọn điểm đầu trên bề mặt máy.</span>';
    nut('meas', v);
    req();
  }

  // ---------------------------------------------------------------- mặt cắt
  const plane = new T.Plane(new T.Vector3(-1, 0, 0), 0);
  let catTruc = 'x', catDao = false;
  const catSl = $('.x3d-cut input[type=range]');
  function datCat() {
    if (!cat) { R.clippingPlanes = []; ap(); return; }
    const s = new T.Box3();
    G.forEach(x => x && s.expandByObject(x.g));
    const a = { x: 'x', y: 'y', z: 'z' }[catTruc];
    const lo = s.min[a], hi = s.max[a];
    const v = lo + (hi - lo) * (catSl.value / 1000);
    const n = new T.Vector3(); n[a] = catDao ? 1 : -1;
    plane.set(n, catDao ? -v : v);
    cat = plane;
    R.clippingPlanes = [plane];
    R.shadowMap.needsUpdate = true;
    req();
  }
  function batCat(v) {
    cat = v ? plane : null;
    $('.x3d-cut').hidden = !v;
    nut('cut', v);
    ap();
    datCat();
  }
  catSl.addEventListener('input', datCat);
  $$('.x3d-cut [data-ax]').forEach(b => b.addEventListener('click', () => {
    catTruc = b.dataset.ax;
    $$('.x3d-cut [data-ax]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    datCat();
  }));
  $('.x3d-cut [data-a="flip"]').addEventListener('click', () => { catDao = !catDao; datCat(); });

  // ---------------------------------------------------------------- tách rời
  const tachSl = $('.x3d-exp input[type=range]');
  let tam = null;
  function tachRoi() {
    const k = tachSl.value / 100;
    if (!tam) {
      const mb = new T.Box3();
      G.forEach(x => x && (x.g.position.set(0, 0, 0), mb.expandByObject(x.g)));
      const mc = M.worldToLocal(mb.getCenter(new T.Vector3()));
      tam = G.map(x => {
        if (!x) return null;
        const c = M.worldToLocal(new T.Box3().setFromObject(x.g).getCenter(new T.Vector3()));
        const d = c.sub(mc);
        if (d.length() < 0.05) d.set(0, 0, 0);     // cụm nằm giữa (khung) đứng yên
        return d;
      });
    }
    G.forEach((x, i) => x && x.g.position.copy(tam[i]).multiplyScalar(k * 1.25));
    R.shadowMap.needsUpdate = true;
    req();
  }
  tachSl.addEventListener('input', tachRoi);
  function batTach(v) {
    $('.x3d-exp').hidden = !v;
    nut('exp', v);
    if (!v) { tachSl.value = 0; tachRoi(); }
  }

  // ---------------------------------------------------------------- cửa tủ, hoạt cảnh
  function stepAnim(now) {
    if (!anim.length) return false;
    anim = anim.filter(a => {
      const k = Math.min(1, (now - (a.t0 ??= now)) / a.dur);
      const e = 1 - Math.pow(1 - k, 3);
      a.set(a.from + (a.to - a.from) * e);
      return k < 1;
    });
    R.shadowMap.needsUpdate = true;
    dirty = true;
    return true;
  }
  function cuaTu(mo) {
    const piv = G[CUA]?.g.userData.piv;
    if (!piv) return;
    const dong = piv.userData.dong;
    anim.push({ from: piv.rotation.y, to: mo ? dong - Math.PI / 2 : dong, dur: 900, set: v => { piv.rotation.y = v; } });
    nut('door', mo);
    const tu = G.filter((x, k) => x && k >= CUA - 1 && k <= CUA + 1);   // vỏ + cửa + tấm lắp
    if (mo && tu.length) {     // tủ nằm phía sau bên trái máy → bay tới phía cửa cho thấy bên trong
      const s = bound(tu);
      flyTo(s.center, new T.Vector3(-1, 0.45, -0.25).normalize(), s.radius * 2.6);
    }
    req();
  }

  // ---------------------------------------------------------------- thanh công cụ
  function nut(a, v) { $(`[data-a="${a}"]`)?.setAttribute('aria-pressed', String(v)); }
  const bat = a => $(`[data-a="${a}"]`)?.getAttribute('aria-pressed') === 'true';
  root.addEventListener('click', ev => {
    const b = ev.target.closest('[data-a]');
    if (!b || !root.contains(b)) return;
    switch (b.dataset.a) {
      case 'home': { const s = bound(G.filter(Boolean)); flyTo(s.center, HOME, s.radius); break; }
      case 'fit': fitAll(); break;
      case 'proj': setProj(!bat('proj')); nut('proj', !bat('proj')); break;
      case 'cut': batCat(!bat('cut')); break;
      case 'exp': batTach(!bat('exp')); break;
      case 'meas': batDo(!bat('meas')); break;
      case 'door': cuaTu(!bat('door')); break;
      case 'spin': { const v = !bat('spin'); ctl.autoRotate = v; nut('spin', v); req(); break; }
      case 'shot': chup(); break;
      case 'full': toanMH(); break;
      case 'tree': { const v = !bat('tree'); root.classList.toggle('tree-on', v); nut('tree', v); break; }
    }
  });
  $('.x3d-style').addEventListener('change', ev => { kieu = ev.target.value; ap(); });
  // nút Trực giao: aria-pressed = đang trực giao
  root.addEventListener('keydown', ev => {
    if (ev.target.closest('input,select')) return;
    const k = ev.key.toLowerCase();
    if (k === 'f') fitAll();
    else if (k === 'h') $('[data-a="home"]').click();
    else if (k === 'm') batDo(!doMode);
    else if (k === 'escape') { if (doMode) batDo(false); else chonCum(-1); }
    else return;
    ev.preventDefault();
  });

  function chup() {
    draw();
    R.domElement.toBlob(b => {
      if (!b) return;
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      a.download = (root.dataset.name || 'OTL') + '_3D.png';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    }, 'image/png');
  }
  function toanMH() {
    if (document.fullscreenElement) document.exitFullscreen();
    else (root.requestFullscreen || root.webkitRequestFullscreen)?.call(root);
  }
  document.addEventListener('fullscreenchange', () => { nut('full', document.fullscreenElement === root); requestAnimationFrame(size); });

  // ---------------------------------------------------------------- nạp (sau cùng: mọi biến trạng thái đã khai báo)
  size();
  const tong = DS.reduce((a, d) => a + d.bytes, 0);
  let daTai = 0;
  msg.textContent = 'Đang tải mô hình 3D…';
  const tai = DS.map((d, i) => fetch(BASE + d.f + '.bin')
    .then(r => { if (!r.ok) throw new Error(d.f + ' ' + r.status); return r.arrayBuffer(); })
    .then(b => { daTai += b.byteLength; bar.style.width = (100 * daTai / tong).toFixed(1) + '%'; return loader.parseAsync(moXao(b), ''); })
    .then(gl => them(i, gl.scene)));
  const kq = await Promise.allSettled(tai);
  const loi = kq.filter(k => k.status === 'rejected');
  if (loi.length === DS.length) throw loi[0].reason;
  root.classList.add('x3d-ready');
  apMau(ST);                                   // áp màu khách đã chọn trong lúc mô hình đang tải
  if (ST.tuy) ST.capNhatAnh();
  dat(bound(G.filter(Boolean)).clone());      // đèn, bóng, khung trực giao theo CẢ máy (lần đầu chỉ có cụm đến trước)
  fitAll(false, true);
  R.shadowMap.needsUpdate = true;
  msg.textContent = '';
  stt.textContent = loi.length ? `Thiếu ${loi.length} cụm do lỗi mạng — tải lại trang để xem đủ.`
    : `${G.filter(Boolean).length} cụm · ${fmt(G.reduce((a, x) => a + (x ? x.tris : 0), 0))} tam giác`;
  window.__x3d = { S, R, G, cam: () => cam, ctl: () => ctl, M, draw, flyTo, T, apMau, ST, setStyle: v => { kieu = v; ap(); }, cuaTu, batCat, batTach, batDo, tachSl, catSl, datCat, tachRoi, chonCum };
}

function phongStudio(T) {
  const sc = new T.Scene();
  const vo = new T.Mesh(new T.SphereGeometry(30, 48, 24), new T.MeshBasicMaterial({ side: T.BackSide, vertexColors: true }));
  const pos = vo.geometry.attributes.position, mau = [];
  for (let i = 0; i < pos.count; i++) {                  // trên xám sáng, dưới (sàn) xám tối như sàn Blender
    const y = pos.getY(i) / 30, v = y > 0 ? 0.42 + 0.12 * y : 0.2 + 0.22 * (1 + y);
    mau.push(v, v, v * 1.02);
  }
  vo.geometry.setAttribute('color', new T.Float32BufferAttribute(mau, 3));
  sc.add(vo);
  // hướng Blender (x, y, z) → three (x, z, −y); khoảng cách ~ R máy × 2,2; độ sáng tương đối theo năng lượng đèn
  const den = (bx, by, bz, w, h, sang, c = [1, 1, 1]) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c[0] * sang, c[1] * sang, c[2] * sang), side: T.DoubleSide }));
    m.position.set(bx, bz, -by).multiplyScalar(2.2);
    m.lookAt(0, 0, 0);
    sc.add(m);
  };
  den(2.4, -3.2, 3.2, 5.6, 3.4, 14, [1, 0.97, 0.93]);     // Key
  den(-1.0, 3.6, 3.4, 6.4, 2.6, 11);                       // Rim
  den(0, 0, 4.4, 8.6, 8.6, 4);                             // Top
  den(-3.6, -2.2, 1.4, 7.2, 5.2, 3, [0.92, 0.96, 1]);      // Fill
  return sc;
}

function nhanMat(T, t) {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = '#f4f4f5'; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = '#c9cacd'; g.lineWidth = 4; g.strokeRect(2, 2, 124, 124);
  g.fillStyle = '#2c2e33';
  g.font = `600 ${t.length > 4 ? 25 : 28}px Inter, system-ui, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(t, 64, 66);
  const tx = new T.CanvasTexture(c);
  tx.colorSpace = T.SRGBColorSpace;
  tx.anisotropy = 4;
  return tx;
}

function fmt(n) { return Math.round(n).toLocaleString('vi-VN'); }
})();
