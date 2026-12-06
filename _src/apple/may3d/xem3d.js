// xem3d.js — trình xem 3D kiểu Inventor cho trang máy (Claude 06/12/2026).
// Mô hình = nhiều cụm GLB (meshopt) đã xáo byte; three.js + three-mesh-bvh nạp qua import map khi khung 3D sắp vào màn hình.
// Tính năng: ViewCube 26 hướng, trang chủ / vừa khung, phối cảnh ↔ trực giao, 5 kiểu hiển thị, cây cụm (ẩn / chọn / cô lập),
// mặt cắt X·Y·Z có tô mặt cắt, tách rời, đo khoảng cách, mở cửa tủ điện, nhấp đúp đặt tâm xoay, chụp ảnh, toàn màn hình.
// Script thường (defer), không phải module: three.js nạp bằng import() động qua import map khi khung 3D sắp hiện.
(() => {
const root = document.querySelector('.x3d');
if (root) init(root);

function init(root) {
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
  const [T, { OrbitControls }, { GLTFLoader }, { MeshoptDecoder }, { RoomEnvironment }, BVH] = await Promise.all([
    import('three'), import('three/addons/controls/OrbitControls.js'), import('three/addons/loaders/GLTFLoader.js'),
    import('three/addons/libs/meshopt_decoder.module.js'), import('three/addons/environments/RoomEnvironment.js'),
    import('three-mesh-bvh')]);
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
  R.toneMapping = T.AgXToneMapping;          // cùng AgX với ảnh render Cycles
  R.toneMappingExposure = 1.05;
  R.shadowMap.enabled = true;
  R.shadowMap.type = T.PCFSoftShadowMap;
  R.shadowMap.autoUpdate = false;
  cv.appendChild(R.domElement);
  R.domElement.setAttribute('aria-label', root.dataset.name + ' — mô hình 3D');
  R.domElement.setAttribute('role', 'img');

  const S = new T.Scene();
  S.background = new T.Color(0xe4e5e8);
  const pm = new T.PMREMGenerator(R);
  S.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  S.environmentIntensity = 0.85;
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

  function size() {
    const w = Math.max(cv.clientWidth, 1), h = Math.max(cv.clientHeight, 1);
    R.setSize(w, h, false);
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
    R.render(S, cam);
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
  // màu vỏ: chỉ vật liệu sơn vỏ "OTL_SonVo" (đặt tên trong .blend nguồn màu) — inox, gang, tủ điện giữ nguyên
  function mauVo(v) {
    const tgt = { black: null, white: new T.Color().setRGB(0.80, 0.80, 0.78), grey: new T.Color().setRGB(0.20, 0.21, 0.22) }[v];
    for (const m of meshes) {
      const m0 = m.userData.mat0, c0 = m0.userData.c0;
      if (!m0.name.startsWith('OTL_SonVo')) continue;
      m0.color.copy(tgt || c0);
      const c = cache.get(m0);
      if (c) for (const k in c) c[k].color.copy(m0.color);
    }
    req();
  }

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
  $('.x3d-color')?.addEventListener('change', ev => mauVo(ev.target.value));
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
  dat(bound(G.filter(Boolean)).clone());      // đèn, bóng, khung trực giao theo CẢ máy (lần đầu chỉ có cụm đến trước)
  fitAll(false, true);
  R.shadowMap.needsUpdate = true;
  msg.textContent = '';
  stt.textContent = loi.length ? `Thiếu ${loi.length} cụm do lỗi mạng — tải lại trang để xem đủ.`
    : `${G.filter(Boolean).length} cụm · ${fmt(G.reduce((a, x) => a + (x ? x.tris : 0), 0))} tam giác`;
  window.__x3d = { G, cam: () => cam, ctl: () => ctl, M, draw, flyTo, T, mauVo, setStyle: v => { kieu = v; ap(); }, cuaTu, batCat, batTach, batDo, tachSl, catSl, datCat, tachRoi, chonCum };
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
