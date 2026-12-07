# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 2 (Blender 5.3, chay nen): dung .blend NGUON MAU + xuat 14 GLB cho web.

  blender -b --factory-startup -P web3d_2_blender_dung.py -- <thu-muc-glb-tho> <ra.blend> <thu-muc-glb-web>

- nhap 14 cum (cascadio, Z dung, met) -> moi cum 1 collection "Cxx"
- gan vat lieu PBR theo TEN chi tiet (mau CAD hau het la xam mac dinh Inventor nen khong dung duoc)
- cua tu dien: file dang MO 90 do -> dat Empty "BanLeCuaTu" tai truc ban le, xoay +90 do = DONG (web xoay ve 0 de mo)
- luu .blend roi xuat moi cum 1 GLB (Y dung theo glTF), vat lieu giu ten OTL_* de web doi mau vo theo ten.
"""
import bpy, sys, os, glob, math, re, unicodedata
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:]
VAO, BLEND, RA = a[0], a[1], a[2]
os.makedirs(RA, exist_ok=True)
os.makedirs(os.path.dirname(BLEND), exist_ok=True)
HINGE = (-0.58893, 1.21920)          # truc ban le cua tu (m, toa do may Z dung) - do tu TUDIEN-008/009, xem 00_DOC-TRUOC.txt

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def kd(t):
    t = t.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c)).lower()


# ------------------------------------------------------------------ thu vien vat lieu
def mat(ten, base, metal=0.0, rough=0.5, coat=0.0, coat_r=0.3, aniso=0.0, trans=0.0, ior=1.5, spec=0.5, bump=0.0):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["IOR"].default_value = ior
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = coat_r
    if aniso:
        p.inputs["Anisotropic"].default_value = aniso
    if trans:
        p.inputs["Transmission Weight"].default_value = trans
    if bump:      # van cat / van son: chi cho anh render Cycles (glTF bo qua nut bump thu tuc)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 900.0
        nz.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.0004
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


L = {
    # 06/12 doi chieu anh may that (Thanh gui): son den NHAM satin, inox bong (vo trong gan nhu guong)
    "son": mat("OTL_SonVo", (0.014, 0.0145, 0.016), rough=0.55, coat=0.08, coat_r=0.4, bump=0.04),
    "tu": mat("OTL_SonTu", (0.012, 0.012, 0.013), rough=0.7, bump=0.2),
    "inox": mat("OTL_Inox", (0.64, 0.635, 0.625), metal=1.0, rough=0.16),
    # 06/12 doi chieu ~5000 anh kho (iphone-photo, anh-google): vo trong / pheu = inox XUOC HL (vet sang rong, mem);
    # tay dao, ong lot long khay = inox BONG (phan chieu sac); day khay = tam LUOI DUC LO so le (lo ~5 mm, buoc ~8 mm)
    "inox_bong": mat("OTL_InoxBong", (0.64, 0.635, 0.625), metal=1.0, rough=0.05),
    "inox_luoi": mat("OTL_InoxLuoi", (0.64, 0.635, 0.625), metal=1.0, rough=0.2),
    "gang": mat("OTL_Gang", (0.016, 0.0165, 0.018), metal=0.0, rough=0.55, coat=0.08, bump=0.04),
    "teflon": mat("OTL_Teflon", (0.80, 0.80, 0.78), rough=0.48),
    "nhom": mat("OTL_Nhom", (0.80, 0.80, 0.80), metal=1.0, rough=0.34),
    "moto": mat("OTL_SonMoTo", (0.55, 0.56, 0.57), metal=0.6, rough=0.36),     # mo-to bac nhom (anh may that)
    "kem": mat("OTL_ThepMa", (0.72, 0.72, 0.70), metal=1.0, rough=0.3),
    "kinh": mat("OTL_Kinh", (0.95, 0.97, 0.97), rough=0.02, trans=1.0, ior=1.5),
    "thau": mat("OTL_DongThau", (0.86, 0.60, 0.30), metal=1.0, rough=0.28),
    "amiang": mat("OTL_GioangAmiang", (0.42, 0.10, 0.04), rough=0.9),
    "nhua": mat("OTL_NhuaDen", (0.015, 0.015, 0.016), rough=0.35),
    "hmi": mat("OTL_HMI", (0.02, 0.02, 0.022), rough=0.25, coat=0.6, coat_r=0.05),
    "do": mat("OTL_DoDungKhan", (0.62, 0.02, 0.02), rough=0.35, coat=0.4),
    "caosu": mat("OTL_CaoSu", (0.02, 0.02, 0.02), rough=0.85),
    # 06/12 Thanh: dau bep KHONG phai inox -> thep chiu nhiet xam den, khong doi theo mau son / mau xi
    "bep": mat("OTL_ThepBep", (0.10, 0.095, 0.09), metal=0.85, rough=0.55),
}


def chon_vat_lieu(cum, ten, c):
    k = _chon(cum, ten, c)
    t = kd(ten)
    if t.startswith("cyclone 30kg - ong lo xo"):       # 06/12 Thanh: ong lo xo noi cyclone KHONG phai inox -> son theo than
        return "son"
    if cum == "03" and k == "inox":                     # 06/12 Thanh: dau bep KHONG phai inox
        return "bep"
    return k


def _chon(cum, ten, c):
    t = kd(ten)
    r, g, b = c[:3]
    xam = abs(r - g) < 0.02 and abs(g - b) < 0.02
    if "kinh 60" in t:
        return "kinh"
    if "teflon" in t:
        return "teflon"
    if "amiang" in t:
        return "amiang"
    if "thau" in t or t.startswith("vu mo"):
        return "thau"
    if "e-stop" in t:
        return "do"
    if "dop-110" in t:
        return "hmi" if "pat" not in t else "nhom"
    if cum == "05" and t.startswith("ct11-2-2 - 304"):   # vong tren khay: anh that SON DEN toi vanh (co hang bulong)
        return "son"
    if cum == "05" and (t.startswith("cua nia") or t.startswith("ct31-2-1")):   # 06/12 Thanh: cua hong khay = SON
        return "son"
    if "inox" in t or "304" in t:
        return "inox"
    if t.startswith("ct17 & "):         # 06/12 Thanh: 2 vien cong 2 dau vo trong (CT17 & 18 / CT17 & 41) la SON, khong phai inox
        return "son"
    if t.startswith("ca50"):            # mo-to quat cyclone: bac nhom
        return "moto"
    if "mat gang" in t:
        return "gang"
    if "chen chan" in t:
        return "kem"
    if "gioang" in t:
        return "caosu"
    if abs(r - 0.515) < 0.006 and abs(g - 0.503) < 0.006 and abs(b - 0.491) < 0.006:    # xam mac dinh Inventor
        if cum in ("12", "13"):
            return "tu"
        # khay lam nguoi: VO NGOAI SON DEN (anh may that); inox chi vanh, long khay, luoi, tay dao, cua xa
        # 06/12 Thanh: cua hong khay (Cua nia + CT31-2-1, khung cua) la SON, khong phai inox
        if "luoi" in t or (cum == "05" and any(k in t for k in ("vien", "v 3 cuon", "tay xa", "nia 30kg"))):
            return "inox"
        return "son"
    if max(r, g, b) < 0.06:
        return "nhua"
    if r > 0.97 and b > 0.9:          # mau kem trong CAD = chi tiet inox (bep, rut mau, tham ca, 304 HL)
        return "inox"
    if xam and 0.40 <= r <= 0.46:     # mo-to giam toc, xilanh MBL/SC, cam bien, khoa cai
        return "moto" if any(k in t for k in ("motor", "gearhead", "terminal", "fan cover", "ry1410", "n030")) else "nhom"
    if xam and 0.50 <= r <= 0.53:
        return "nhom"
    if xam and 0.2 <= r <= 0.22:      # INOX KINH, chan luoi nia
        return "inox"
    return None                       # giu mau CAD (hop so xanh, o USB cam, khoa tu ...)


# ------------------------------------------------------------------ nhap
files = sorted(glob.glob(os.path.join(VAO, "*.glb")))
assert len(files) == 14, files
thong_ke = {}
cums = {}
for f in files:
    ma = os.path.basename(f)[:-4]
    cum = ma[:2]
    col = bpy.data.collections.new("C" + ma)
    sc.collection.children.link(col)
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    moi = [o for o in bpy.data.objects if o not in old]
    for o in moi:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.type != "MESH":
            continue
        if not any(s.material for s in o.material_slots):     # khoi khong mau trong STEP = xam mac dinh Inventor
            k = chon_vat_lieu(cum, o.name.split(".")[0], (0.515, 0.503, 0.491, 1)) or "son"
            if o.material_slots:
                for s in o.material_slots:
                    s.material = L[k]
            else:
                o.data.materials.append(L[k])
            thong_ke["trong:" + k] = thong_ke.get("trong:" + k, 0) + 1
            continue
        for s in o.material_slots:
            m0 = s.material
            if not m0:
                continue
            p = m0.node_tree.nodes.get("Principled BSDF")
            c = tuple(p.inputs["Base Color"].default_value) if p else (0.5, 0.5, 0.5, 1)
            k = chon_vat_lieu(cum, o.name.split(".")[0], c)
            if k:
                s.material = L[k]
                thong_ke[k] = thong_ke.get(k, 0) + 1
            else:
                p.inputs["Roughness"].default_value = 0.42
                thong_ke["cad"] = thong_ke.get("cad", 0) + 1
    cums[ma] = col
print("VAT LIEU:", thong_ke, flush=True)

# ------------------------------------------------------------------ truc: phai Z dung (cascadio ghi Z dung trong glTF Y dung)
roots = [o for o in bpy.data.objects if o.parent is None]
dz = bpy.data.objects.new("_xoay", None)
sc.collection.objects.link(dz)


def hop(objs):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx


bpy.context.view_layer.update()
mn, mx = hop(bpy.data.objects)
print("hop truoc xoay", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx))
# Blender doi glTF (x,y,z) -> (x,-z,y); file cascadio da Z dung nen may nam ngua: cao theo -Y.
# Xoay -90 do quanh X: (x,y,z) -> (x,z,-y) = dung lai toa do may goc (Z dung, mat truoc -Y).
if mn.y < -2.0 and mx.y < 0.05:
    for o in roots:
        o.parent = dz
    dz.rotation_euler = (math.radians(-90), 0, 0)
    bpy.context.view_layer.update()
    for o in roots:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
mn, mx = hop(bpy.data.objects)
print("hop sau xoay", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx))
bpy.data.objects.remove(dz)

# ------------------------------------------------------------------ tay dao khay (STEP R00 thieu)
# Lay NGUYEN hinh bo tay dao tu 3D OTL-30 doi cu cua cong ty (may chu OTESLA-MAYCHU): 3 "TY canh dao", khung
# "han tay gat", 4 "tay gat tep long", "goi truc nia" + "truc nia". Khay cu luoi phi 1,18 m, khay moi phi ~1,06 m
# -> thu deu theo ti le ban kinh luoi, dat tam truc vao tam khay moi, mat duoi = mat luoi. Toan bo INOX (Thanh 06/12).
GLB_CU = r"F:\Kho-anh\01_May-rang\OTL-ROASTER-maychu\Roaster\ROASTER OTL-30\ROASTER-OTL-30\ROASTER-OTL-30.glb"
GIU_TAY = re.compile(r"^(ty canh dao|tay gat tep long|han tay gat|goi truc nia|truc nia)")


def them_tay_dao(tam, zl, rr, col):
    if not os.path.exists(GLB_CU):
        print("CANH BAO: khong thay 3D doi cu -> khong co tay dao", flush=True)
        return
    co = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_CU)
    bpy.context.view_layer.update()
    moi = [o for o in bpy.data.objects if o not in co]

    def luoi_con(ds):        # nut glTF thuong la Empty, hinh nam o con -> hop() chi do MESH
        return [d for o in ds for d in [o, *o.children_recursive] if d.type == "MESH"]
    goc = [o for o in moi if GIU_TAY.match(kd(o.name))]
    giu = set(luoi_con(goc))
    truc = luoi_con([o for o in goc if kd(o.name).startswith("truc nia")])
    luoi = luoi_con([o for o in moi if kd(o.name).startswith("luoi nia")])
    if not (giu and truc and luoi):
        print("CANH BAO: 3D doi cu thieu tay dao / truc / luoi -> bo qua", flush=True)
        for o in moi:
            bpy.data.objects.remove(o, do_unlink=True)
        return
    t1, t2 = hop(truc)
    l1, l2 = hop(luoi)
    c_cu = Vector(((t1.x + t2.x) / 2, (t1.y + t2.y) / 2, l2.z))
    k = rr / ((l2.x - l1.x) / 2)
    T = Matrix.Translation(Vector((tam.x, tam.y, zl + 0.0015))) @ Matrix.Scale(k, 4) @ Matrix.Translation(-c_cu)
    for o in giu:
        mw = T @ o.matrix_world
        o.parent = None
        o.matrix_world = mw
        o.name = "TayDao_OTL30cu_" + o.name
        o.data.materials.clear()
        o.data.materials.append(L["inox_bong"])     # anh that: tay dao ong tron inox bong, vet sang sac
        for p in o.data.polygons:
            p.material_index = 0
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    for o in moi:
        if o not in giu:
            bpy.data.objects.remove(o, do_unlink=True)
    a, b = hop(list(giu))
    print("them tay dao: %d manh, ti le %.3f, z %.3f..%.3f, phi %.3f" % (len(giu), k, a.z, b.z, max(b.x - a.x, b.y - a.y)),
          flush=True)


# ------------------------------------------------------------------ luoi day khay (CAD thieu tam luoi duc lo)
# Anh may that: long khay inox sang. STEP khong co tam luoi -> them dia inox 3 mm tai cao do vanh do luoi,
# ten "Luoi_nia_BO_SUNG_cho_anh" de ai doc .blend biet day KHONG phai chi tiet co khi.
vanh = next((o for o in bpy.data.objects if o.type == "MESH" and kd(o.name).startswith("ct11-2-2 - 304")), None)
if vanh:
    m1, m2 = hop([vanh])
    tam = (m1 + m2) / 2
    rr = min(m2.x - m1.x, m2.y - m1.y) / 2 - 0.03
    than = next((o for o in bpy.data.objects if o.type == "MESH" and kd(o.name).startswith("ct27 & 28-2-1")), None)
    if than:      # thanh tru than khay (R ~0,55) dung len toi vanh -> lot / day phai nam TRONG no moi thay duoc
        a1, a2 = hop([than])
        rr = min(rr, min(a2.x - a1.x, a2.y - a1.y) / 2 - 0.02)
    # 06/12 Thanh "ko co tay dao khay lam mat?" + "do la chi tiet inox": STEP R00 KHONG co tay dao / truc giua
    # ("V 3 cuon tron 1100" chi la vong thanh V sat thanh, "TAY XA" = tay nam cua xa). Luoi nam tren la do
    # "chan luoi nia" (z 0,777) - vanh tren CT11-2-2 cao 18 cm y nhu khay doi cu -> tay dao lay tu 3D OTL-30 doi cu.
    do_luoi = next((o for o in bpy.data.objects if o.type == "MESH" and "chan luoi nia" in kd(o.name)), None)
    zl = hop([do_luoi])[1].z + 0.002 if do_luoi else m1.z + 0.03
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=rr, depth=0.003, location=(tam.x, tam.y, zl))
    dl = bpy.context.active_object
    dl.name = "Luoi_nia_BO_SUNG_cho_anh"
    dl.data.materials.append(L["inox_luoi"])
    for c in list(dl.users_collection):
        c.objects.unlink(dl)
    cums[[k for k in cums if k.startswith("05")][0]].objects.link(dl)
    # lot inox mat trong vong tren (anh that: long khay inox, vo ngoai son den) - ong ho 2 dau, sat mat trong
    cao = m2.z - zl - 0.004
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=rr + 0.012, depth=cao, end_fill_type="NOTHING",
                                        location=(tam.x, tam.y, zl + cao / 2))
    lt = bpy.context.active_object
    lt.name = "Lot_trong_nia_BO_SUNG_cho_anh"
    lt.data.materials.append(L["inox_bong"])
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode="OBJECT")      # mat nhin vao trong
    for c in list(lt.users_collection):
        c.objects.unlink(lt)
    cums[[k for k in cums if k.startswith("05")][0]].objects.link(lt)
    print("them luoi day khay: R %.3f z %.3f, lot trong cao %.3f" % (rr, zl, cao), flush=True)
    them_tay_dao(tam, zl, rr, cums[[k for k in cums if k.startswith("05")][0]])

# ------------------------------------------------------------------ ban le cua tu
cua = cums[[k for k in cums if k.startswith("13")][0]]
piv = bpy.data.objects.new("BanLeCuaTu", None)
piv.empty_display_size = 0.15
cua.objects.link(piv)
piv.location = (HINGE[0], HINGE[1], 0)
bpy.context.view_layer.update()
for o in [o for o in cua.objects if o.parent is None and o is not piv]:
    mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
piv.rotation_euler = (0, 0, math.radians(90))      # dong cua
bpy.context.view_layer.update()
mc, xc = hop(list(cua.all_objects))
print("cua dong: hop", tuple(round(x, 3) for x in mc), tuple(round(x, 3) for x in xc))

# 06/12 bo sung chi tiet CAD thieu: nap hong, nap pheu, thiet bi cua tu, OC, 15 kg ca phe (Thanh)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web3d_2b_bo_sung.py"), encoding="utf-8").read())
sc.unit_settings.system = "METRIC"
# 07/12 Thanh: co cau tay gat mat gang la inox (STEP gan nham son)
runpy_ = __import__("runpy")
print("inox tay gat:", runpy_.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web3d_2d_inox_tay_gat.py"),
                                       run_name="web3d_2d")["sua_tay_gat"](), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
# 07/12 ong thoat khoi -> vat lieu OTL_SonVo_Ong (chi luc xuat GLB, .blend giu nguyen; web3d_6/8 tu tach lai)
import runpy
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web3d_2c_ong_khoi.py"), run_name="web3d_2c")["tach_ong"]()
print("da luu", BLEND, flush=True)

# ------------------------------------------------------------------ xuat GLB tung cum
for ma, col in cums.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in col.all_objects:
        o.select_set(True)
    out = os.path.join(RA, ma + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_cameras=False, export_lights=False,
                              export_extras=False, export_animations=False)
    print("xuat", ma, round(os.path.getsize(out) / 1e6, 2), "MB", flush=True)


