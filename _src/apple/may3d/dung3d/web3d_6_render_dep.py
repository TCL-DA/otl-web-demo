# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 6: render "anh san pham" (Thanh 06/12 cham 5/10: "render chua dep, inox chua bong,
mau son chua that") + render LOP TUYEN TINH de web tu ghep MOI ma mau son TNP & HD ma van la anh Cycles.

  blender -b <OTL30_Web-3D_Nguon-mau.blend> -P web3d_6_render_dep.py -- <cau-hinh.json>

cau-hinh.json:
  {"ra": "...", "w": 1920, "h": 1080, "spp": 1024, "hdri": "...hdr", "viec": [ {...}, ... ]}
  moi viec: {"ten": "home_thu", "goc": "home|truoc|sau-trai|chi-tiet",
             "son": [r,g,b] (tuyen tinh) | "#hex", "hoan_thien": "tron|san",
             "xi": [r,g,b] (F0 tuyen tinh), "xi_r": 0.05, "exr": false}
  exr = true -> ghi OpenEXR half (du lieu tuyen tinh de ghep tren web), nguoc lai PNG 16 bit da qua Khronos PBR Neutral

Khac web3d_3:
- HDRI studio that (Poly Haven CC0, softbox + tuong xam) cho MOI tia, xoay chinh duoc + 2 den softbox lon
  -> inox co vet phan chieu sac (sang / toi xen ke) nhu anh chup san pham, son den co mang sang theo khoi
- Bevel 1,5 mm moi vat lieu (CAD canh sac 90 do khong bat sang -> nhin nhu do hoa)
- son tinh dien: "tron" = vo cam nhe, nham 0,30; "san" = van san (ma ...W/WS/H/L), nham 0,55
"""
import bpy, sys, os, json, math, runpy
from mathutils import Vector

CFG = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
RA, W, H, SPP = CFG["ra"], CFG["w"], CFG["h"], CFG["spp"]
os.makedirs(RA, exist_ok=True)
DIR = os.path.dirname(os.path.abspath(__file__))

# dung canh, camera, san bat bong tu web3d_3 (khong render), roi THAY anh sang + vat lieu
sys.argv = [sys.argv[0], "--", RA, str(W), str(H), str(SPP), "khong"]
ns = runpy.run_path(os.path.join(DIR, "web3d_3_blender_render.py"))
sc = bpy.context.scene
cy = sc.cycles
cy.adaptive_threshold = CFG.get("adaptive", 0.004)
cy.sample_clamp_indirect = CFG.get("clamp", 6.0)
cy.blur_glossy = 0.2
sc.render.use_persistent_data = True
sc.view_settings.exposure = CFG.get("exposure", -1.6)
CFG.setdefault("hdri", os.path.join(r"F:\Kho-anh\07_Render-3D\_HDRI", "studio_small_09_4k.hdr"))
CFG.setdefault("hdri_chi_bong", 0.08)
# 06/12 so ~5000 anh that: inox may that sang bac (phan chieu xuong sang) -> tia bong thay HDRI x3 (thu x1 / x3: x3 giong anh)
CFG.setdefault("hdri_manh", 3.0)

# ------------------------------------------------------------------ the gioi: HDRI studio cho moi tia
w = sc.world
nt = w.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
et = nt.nodes.new("ShaderNodeTexEnvironment")
et.image = bpy.data.images.load(CFG["hdri"])
mp = nt.nodes.new("ShaderNodeMapping")
tc = nt.nodes.new("ShaderNodeTexCoord")
mp.inputs["Rotation"].default_value = (0, 0, math.radians(CFG.get("hdri_xoay", 0)))
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], et.inputs["Vector"])
bg.inputs["Strength"].default_value = CFG.get("hdri_manh", 1.0)
if CFG.get("hdri_chi_bong") is not None:
    # tia phan chieu thay HDRI sang (inox bong guong co canh), tia khuech tan / bong do thay xam toi deu:
    # son den khong bi "rua" xam, bong do gon khong loang
    lp = nt.nodes.new("ShaderNodeLightPath")
    mxw = nt.nodes.new("ShaderNodeMix"); mxw.data_type = "RGBA"
    cin = [s for s in mxw.inputs if s.type == "RGBA"]
    fac_w = next(s for s in mxw.inputs if s.name == "Factor" and s.type == "VALUE")
    v = CFG["hdri_chi_bong"] / CFG.get("hdri_manh", 1.0)    # manh chi nhan cho tia bong; khuech tan giu dung v
    cin[0].default_value = (v, v, v, 1)
    nt.links.new(lp.outputs["Is Glossy Ray"], fac_w)
    nt.links.new(et.outputs["Color"], cin[1])
    nt.links.new(next(s for s in mxw.outputs if s.type == "RGBA"), bg.inputs["Color"])
else:
    nt.links.new(et.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

# den: bo bo den cu, dat softbox moi (ty le theo kich thuoc may)
for o in [o for o in sc.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(o)
C, R = ns["C"], ns["RAD"]
den = ns["den"]
K = (R / 2.3) ** 2
# 06/12 chot sau 4 dot thu (ld1..ld4): HDRI studio_small_09 chi cho tia bong (manh 1,0, khuech tan xam 0,08)
# + 4 softbox, exposure -1,6 -> son den sau co mang sang, inox guong sang (phuong an "F")
for d in CFG.get("den", [
    # ten, huong (tu tam may), nang luong, kich thuoc, mau
    ["Key", [2.6, -3.0, 3.4], 2600, [3.2, 2.0], [1.0, 0.97, 0.93]],
    ["Top", [0.3, 0.0, 4.6], 1400, [4.5, 4.5], [1, 1, 1]],
    ["Rim", [-2.2, 3.4, 3.0], 2000, [3.6, 1.0], [0.95, 0.97, 1.0]],
    ["Strip", [-3.8, -1.2, 1.6], 900, [0.6, 3.6], [1, 1, 1]],
]):
    den(d[0], C + Vector(d[1]) * (R / 2.3), C, d[2] * K, tuple(d[3]), tuple(d[4]))

# ------------------------------------------------------------------ vat lieu
def pb(m):
    return m.node_tree.nodes.get("Principled BSDF")


def bevel(m, r=0.0015):
    """Bevel cho moi vat lieu: canh CAD sac -> bo 1,5 mm bat sang. Neu da co bump thi bump nhan normal tu bevel."""
    t = m.node_tree
    p = pb(m)
    if not p or any(n.type == "BEVEL" for n in t.nodes):
        return
    bv = t.nodes.new("ShaderNodeBevel")
    bv.samples = 8
    bv.inputs["Radius"].default_value = r
    bp = next((n for n in t.nodes if n.type == "BUMP"), None)
    if bp:
        t.links.new(bv.outputs["Normal"], bp.inputs["Normal"])
    elif not p.inputs["Normal"].is_linked:
        t.links.new(bv.outputs["Normal"], p.inputs["Normal"])


for m in bpy.data.materials:
    if m.use_nodes and pb(m):
        bevel(m)


def son_tinh_dien(m):
    """Lam lai OTL_SonVo/SonTu/Gang thanh son tinh dien: 2 nhanh bump (vo cam / van san), chon bang hoan_thien."""
    t = m.node_tree
    p = pb(m)
    for n in [n for n in t.nodes if n.type in ("BUMP", "TEX_NOISE", "TEX_VORONOI", "BEVEL", "MIX")]:
        t.nodes.remove(n)
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Coat Weight"].default_value = 0.0
    p.inputs["IOR"].default_value = 1.5
    p.inputs["Specular IOR Level"].default_value = 0.5
    bv = t.nodes.new("ShaderNodeBevel"); bv.samples = 8; bv.inputs["Radius"].default_value = 0.0015
    tco = t.nodes.new("ShaderNodeTexCoord")
    # vo cam (orange peel) son tinh dien tron: song dai ~3 mm, rat nong
    n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 260.0
    n1.inputs["Detail"].default_value = 2.0; n1.inputs["Roughness"].default_value = 0.4
    t.links.new(tco.outputs["Object"], n1.inputs["Vector"])
    # van san (ma W): hat san ~1,5 mm, cao hon
    n2 = t.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 520.0
    n2.feature = "SMOOTH_F1"
    t.links.new(tco.outputs["Object"], n2.inputs["Vector"])
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "FLOAT"
    fac = next(s for s in mx.inputs if s.name == "Factor" and s.type == "VALUE")
    a_, b_ = [s for s in mx.inputs if s.type == "VALUE" and s.name in ("A", "B")]
    t.links.new(n1.outputs["Fac"], a_)
    t.links.new(n2.outputs["Distance"], b_)
    bp = t.nodes.new("ShaderNodeBump"); bp.name = "BumpSon"
    t.links.new(next(s for s in mx.outputs if s.type == "VALUE"), bp.inputs["Height"])
    t.links.new(bv.outputs["Normal"], bp.inputs["Normal"])
    t.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return fac, bp, p


# 07/12 Thanh: "3 mau son tren may rang + 1 mau inox" -> tach vat lieu son theo VUNG (theo cum Cxx):
#   V1 than may (vo than, vo ngoai khay, mo-to trong, xi-lanh) | V2 mat truoc + pheu | V3 khung de, quat nguoi,
#   cyclone, hop dieu khien, tu dien. Cum khong nam trong bang (bep, ca phe) giu vat lieu goc = tinh la V1.
VUNG = {"1": ("02", "05", "09", "10"), "2": ("04", "06"), "3": ("01", "07", "08", "11", "12", "13", "14")}
# 07/12 Thanh: "them nhieu chi tiet nua, de kha nang custom chi tiet them" -> 11 CHI TIET sơn rieng (moi chi tiet
# nam tron trong 1 vung lon o tren, nen che do 1/2/3 mau giu nguyen). Khop CHI_TIET trong _src/apple/may3d.py.
CHI_TIET = {"01": ("02", "03", "09"), "02": ("04",), "03": ("06",), "04": ("05",), "05": ("10",), "06": ("01",),
            "07": ("07",), "08": ("08",), "09": ("11",), "10": ("12", "14"), "11": ("13",),
            "12": ("02",)}     # 07/12 ong thoat khoi: trong C02 nhung vat lieu rieng OTL_SonVo_Ong (web3d_2c)
VUNG_CT = {ct: next((z for z, v in VUNG.items() if cs[0] in v), "1") for ct, cs in CHI_TIET.items()}
TEN_SON = ("OTL_SonVo", "OTL_SonTu", "OTL_Gang")


runpy.run_path(os.path.join(DIR, "web3d_2c_ong_khoi.py"), run_name="web3d_2c")["tach_ong"]()
TEN_SON = TEN_SON + ("OTL_SonVo_Ong",)


def tach_vung():
    """Ban sao vat lieu son theo CHI TIET (ten <goc>__C<ct>); chi tiet 01 (than may) + cum ngoai bang giu vat lieu goc."""
    ban = {}
    for col in bpy.data.collections:
        if not (len(col.name) > 2 and col.name[0] == "C" and col.name[1:3].isdigit()):
            continue
        ct = next((k for k, v in CHI_TIET.items() if col.name[1:3] in v), "01")
        if ct == "01":
            continue
        for o in col.all_objects:
            for sl in getattr(o, "material_slots", []):
                m = sl.material
                if m and m.name in TEN_SON:
                    if (m.name, ct) not in ban:
                        ban[(m.name, ct)] = m.copy()
                        ban[(m.name, ct)].name = f"{m.name}__C{ct}"
                    sl.link = "OBJECT"                    # mesh dung chung giua 2 cum -> gan theo doi tuong
                    sl.material = ban[(m.name, ct)]
    return len(ban)


print("tach chi tiet son:", tach_vung(), "vat lieu ban sao", flush=True)
SON = []
for m in list(bpy.data.materials):
    goc = m.name.split("__C")[0]
    if goc in TEN_SON and m.use_nodes and pb(m):
        c = m.name.split("__C")[1] if "__C" in m.name else ("12" if goc == "OTL_SonVo_Ong" else "01")
        SON.append((*son_tinh_dien(m), c, goc == "OTL_SonTu"))
INOX = pb(bpy.data.materials["OTL_Inox"])
INOX.inputs["Anisotropic"].default_value = 0.0
# 06/12 doi chieu anh may that (kho anh): them 2 loai inox, cung mau xi (ghep lop tren web van tuyen tinh theo F0)
XI_PHU = {k: pb(bpy.data.materials[k]) for k in ("OTL_InoxBong", "OTL_InoxLuoi") if k in bpy.data.materials}


def vet_xuoc(m):
    """Inox xuoc HL: soi chai mau doc mot huong -> do nham dao dong + bump soi rat nong (chi Cycles, glTF bo qua)."""
    t = m.node_tree
    p = pb(m)
    tco = t.nodes.new("ShaderNodeTexCoord")
    gian = t.nodes.new("ShaderNodeVectorMath"); gian.operation = "MULTIPLY"
    gian.inputs[1].default_value = (900.0, 900.0, 6.0)          # soi dai theo truc Z cua tung chi tiet, day ~1 mm
    t.links.new(tco.outputs["Object"], gian.inputs[0])
    nz = t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 4.0; nz.inputs["Roughness"].default_value = 0.6
    t.links.new(gian.outputs["Vector"], nz.inputs["Vector"])
    mr = t.nodes.new("ShaderNodeMapRange"); mr.name = "XuocNham"
    mr.inputs["To Min"].default_value = 0.1; mr.inputs["To Max"].default_value = 0.2
    t.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    t.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    bp = t.nodes.new("ShaderNodeBump"); bp.name = "XuocBump"
    bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.0002
    t.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    bv = next((n for n in t.nodes if n.type == "BEVEL"), None)
    if bv:
        t.links.new(bv.outputs["Normal"], bp.inputs["Normal"])
    t.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return mr, bp


def luoi_duc_lo(m, buoc=0.008, lo=0.005):
    """Tam luoi duc lo so le 60 do (anh that day khay): lo tron -> Alpha 0 (nhin xuyen xuong buong khay)."""
    t = m.node_tree
    p = pb(m)
    tco = t.nodes.new("ShaderNodeTexCoord")
    s3 = 3 ** 0.5

    def vm(op, a, b=None, v=None):
        n = t.nodes.new("ShaderNodeVectorMath"); n.operation = op
        t.links.new(a, n.inputs[0])
        if b is not None:
            t.links.new(b, n.inputs[1])
        elif v is not None:
            n.inputs[1].default_value = v
        return n.outputs[1] if op == "LENGTH" else n.outputs[0]

    q = vm("MULTIPLY", tco.outputs["Object"], v=(1 / buoc, 1 / (buoc * s3), 0))
    dd = []
    for lech in ((0, 0, 0), (0.5, 0.5, 0)):
        f = vm("FRACTION", vm("ADD", q, v=lech))
        f = vm("MULTIPLY", vm("SUBTRACT", f, v=(0.5, 0.5, 0)), v=(1, s3, 0))
        dd.append(vm("LENGTH", f))
    mn = t.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"
    t.links.new(dd[0], mn.inputs[0]); t.links.new(dd[1], mn.inputs[1])
    gt = t.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = lo / 2 / buoc
    t.links.new(mn.outputs[0], gt.inputs[0])
    t.links.new(gt.outputs[0], p.inputs["Alpha"])


XUOC = vet_xuoc(bpy.data.materials["OTL_Inox"])
if "OTL_InoxLuoi" in bpy.data.materials:
    luoi_duc_lo(bpy.data.materials["OTL_InoxLuoi"])


def lin(h):
    h = h.lstrip("#")
    f = lambda x: x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def dat_son(mau, hoan_thien, vung=None, ct=None):
    """vung = None: moi vung cung mau; '1' | '2' | '3': chi vung do mang mau, vung khac son den tuyet doi (lop ghep web).
    ct = '01'..'11': chi chi tiet do mang mau (lop ghep che do tung chi tiet). mau dict: khoa vung '1'..'3' hoac
    'c01'..'c11' (anh kiem moi chi tiet mot mau)."""
    mv = mau if isinstance(mau, dict) else {"1": mau, "2": mau, "3": mau}
    mv = {k: lin(x) if isinstance(x, str) else tuple(x) for k, x in mv.items()}
    san = hoan_thien == "san"
    for fac, bp, p, c, tu in SON:
        z = VUNG_CT[c]
        mz = mv.get("c" + c, mv.get(z))
        cz = mz if (vung is None or z == vung) and (ct is None or c == ct) else (0.0, 0.0, 0.0)
        p.inputs["Base Color"].default_value = (*cz, 1)
        p.inputs["Roughness"].default_value = (0.58 if san else 0.30) + (0.12 if tu else 0.0)   # tu dien nham hon
        fac.default_value = 1.0 if san else 0.0
        bp.inputs["Strength"].default_value = 0.55 if san else 0.06
        bp.inputs["Distance"].default_value = 0.0006 if san else 0.0004


def dat_inox_son(mau, hoan_thien, vung=None, ct=None):
    """07/12 Thanh: 'se co truong hop khach son full inox luon (chua oc inox ra)' -> moi chi tiet inox (vo trong,
    tay dao, khay, luoi) mang son tinh dien cung mau than; oc la vat lieu rieng OTL_OcInox nen van inox.
    Luoi duc lo van giu lo (Alpha). Lop ghep web: I0 = son 0, Ip = son 0,5 (xi khong con tac dung).
    Phoi nhieu mau: inox son di theo vung 1 (than may) -> lop vung 2/3 de inox den."""
    if isinstance(mau, dict):
        mau = mau.get("c01", mau.get("1"))
    c = lin(mau) if isinstance(mau, str) else tuple(mau)
    if vung not in (None, "1") or ct not in (None, "01"):     # tung chi tiet: inox son theo chi tiet 01 (than may)
        c = (0.0, 0.0, 0.0)
    r = 0.58 if hoan_thien == "san" else 0.30
    for p in [INOX, *XI_PHU.values()]:
        p.inputs["Base Color"].default_value = (*c, 1)
        p.inputs["Metallic"].default_value = 0.0
        p.inputs["Roughness"].default_value = r
        p.inputs["IOR"].default_value = 1.5
    mr, bp = XUOC
    mr.inputs["To Min"].default_value = r
    mr.inputs["To Max"].default_value = r
    bp.inputs["Strength"].default_value = 0.0


def dat_xi(f0, r):
    """r = do nham vo trong / pheu (inox chinh). Tay dao + lot khay luon bong; day luoi satin."""
    for p in [INOX, *XI_PHU.values()]:
        p.inputs["Metallic"].default_value = 1.0          # tra lai kim loai sau viec inox_son
    INOX.inputs["Base Color"].default_value = (*f0, 1)
    mr, bp = XUOC
    xuoc = r >= 0.1
    mr.inputs["To Min"].default_value = r * (0.7 if xuoc else 1.0)
    mr.inputs["To Max"].default_value = r * (1.35 if xuoc else 1.0)
    bp.inputs["Strength"].default_value = 0.02 if xuoc else 0.0
    for k, p in XI_PHU.items():
        p.inputs["Base Color"].default_value = (*f0, 1)
        p.inputs["Roughness"].default_value = min(r, 0.05) if k == "OTL_InoxBong" else max(r, 0.18)


# ------------------------------------------------------------------ chay
GOCS, dat_cam, gom = ns["GOCS"], ns["dat_cam"], ns["gom"]
cua = bpy.data.objects.get("BanLeCuaTu")
if cua:
    cua.rotation_euler = (0, 0, math.radians(90))
import time
t0 = time.time()
for v in CFG["viec"]:
    exr = v.get("exr", False)
    f = os.path.join(RA, v["ten"] + (".exr" if exr else ".png"))
    if os.path.exists(f) and not CFG.get("ghi_de"):
        continue
    # 06/12 anh dai dien san pham (w30 tren web): goc tu do + an cum (vd "08" cyclone), khung theo cac cum con hien
    an = set(v.get("an", []))
    for col in bpy.data.collections:
        if len(col.name) > 2 and col.name[0] == "C" and col.name[1:3].isdigit():
            col.hide_render = col.name[1:3] in an
    g = v.get("cam") or GOCS[v["goc"]]
    if v.get("cam") and "tam" in v["cam"]:          # can canh: tam / ban kinh cho san (Blender, met)
        g = dict(v["cam"], tam=Vector(v["cam"]["tam"]))
    elif v.get("cam"):
        m1 = Vector((1e9,) * 3); m2 = Vector((-1e9,) * 3)
        for col in bpy.data.collections:
            if len(col.name) > 2 and col.name[0] == "C" and col.name[1:3].isdigit() and not col.hide_render:
                for o in col.all_objects:
                    if o.type == "MESH" and not o.hide_render:
                        for p in o.bound_box:
                            ww = o.matrix_world @ Vector(p)
                            m1 = Vector(map(min, m1, ww)); m2 = Vector(map(max, m2, ww))
        g = dict(g, tam=(m1 + m2) / 2, ban_kinh=(m2 - m1).length / 2)
    if g == "mat":
        tt, rr = gom("04")
        dat_cam((0.5, -1, 0.3), tam=tt, ban_kinh=rr * 1.05, fov_doc=30.0, them=0.9)
    else:
        dat_cam(**g)
    dat_son(v.get("son", "#1d1e20"), v.get("hoan_thien", "tron"), v.get("vung"), v.get("ct"))
    dat_xi(v.get("xi", (0.63, 0.62, 0.6)), v.get("xi_r", 0.06))
    if v.get("inox_son"):
        dat_inox_son(v.get("son", "#1d1e20"), v.get("hoan_thien", "tron"), v.get("vung"), v.get("ct"))
    st = sc.render.image_settings
    if exr:
        st.file_format = "OPEN_EXR"; st.color_depth = "16"; st.color_mode = "RGBA"; st.exr_codec = "ZIP"
    else:
        st.file_format = "PNG"; st.color_depth = "16"; st.color_mode = "RGBA"
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    print("XONG", v["ten"], round(time.time() - t0), "s", flush=True)
print("HET", round(time.time() - t0), "s", flush=True)
