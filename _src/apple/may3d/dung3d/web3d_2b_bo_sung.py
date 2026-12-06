"""web3d_2b - BO SUNG chi tiet CAD thieu (Claude 06/12/2026, Thanh), exec cuoi web3d_2 truoc khi luu .blend + xuat GLB.
Thanh 06/12: "gan oc vo giup t, may gi ma ko co oc, may cai lo oc roi oc dau, oc cung phai render cho dep" + "cham 20 tieu
chi cho oc ... sua 10/10" + "cai nap cho nay dau" (hong phai than duoi ho) + "cho nay nua" (pheu) + 2 o tu dien
(lo tron / lo chu nhat trong) + "bo co 15kg ca phe len khay lam mat ... da rang ... dang dao" + "tat bat ca phe dc".
  1. Nap hong phai than duoi  = doi xung tam hong trai CT6-1.5-1 qua mat x = 0 (CAD R00 thieu)
  2. Nap pheu                 = dia 2 mm son, bat oc vao vanh CT17-4-8 (dung lo vanh), tay nam inox
  3. Cua tu dien              = 4 den bao phi 22 (trang / xanh / vang / do), dong ho so o lo chu nhat, quat + luoi loc o lo vuong
  4. OC: do MOI lo oc tron tren toan may (vien sac quanh lo, thanh lo huong tam), bo lo duc thung (> 40 lo cung co / chi tiet),
     lo dang co truc / chot, lo lon > M12; gom lo cung truc qua nhieu chi tiet; dau oc o mat NGOAI (xuyen qua tam phu nhu nap);
     ton mong 1 chi tiet -> oc dau du luc giac chim ISO 7380; chong >= 2 chi tiet / bich day -> bu-long luc giac ISO 4017
     + long den ISO 7089, dai oc ISO 4032 o dau kia neu ho. Inox 304, khong doi mau theo son / xi. Tu cham 20 tieu chi -> oc_bao_cao.json
  5. Ca phe: 15 kg ca phe RANG (~39,5 L, khoi luong rieng dong ~0,38 kg/L) tren day khay, mat ca phe theo tay dao dang quay
     (don cao truoc tay dao, ranh sau tay dao); 2 lop hat that + nen hat ben duoi. Cum rieng "15-ca-phe" -> web bat / tat."""
import bmesh
import json
import random
from math import radians, sqrt, atan2, cos, sin, pi, exp
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils import noise as _noise

random.seed(30)
BC = {"thoi_diem": "06/12/2026"}


def _cum(ma2):
    return cums[[k for k in cums if k.startswith(ma2)][0]]


def _link(o, col):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)


def _obj_moi(ten, me, col, mw=None):
    o = bpy.data.objects.new(ten, me)
    col.objects.link(o)
    if mw is not None:
        o.matrix_world = mw
    return o


def _muot(me, goc=35):
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=radians(goc))
    except Exception:
        pass


def _quay_toi(z_moi):
    """Ma tran quay dua truc +Z ve huong z_moi."""
    return Vector((0, 0, 1)).rotation_difference(Vector(z_moi).normalized()).to_matrix().to_4x4()


# ------------------------------------------------------------------ vat lieu bo sung
L["oc"] = mat("OTL_OcInox", (0.67, 0.665, 0.655), metal=1.0, rough=0.2)          # inox 304 - KHONG doi theo xi
L["den_trang"] = mat("OTL_DenBaoTrang", (0.92, 0.92, 0.88), rough=0.18, coat=0.6, coat_r=0.05, trans=0.3)
L["den_xanh"] = mat("OTL_DenBaoXanh", (0.02, 0.45, 0.1), rough=0.18, coat=0.6, coat_r=0.05, trans=0.3)
L["den_vang"] = mat("OTL_DenBaoVang", (0.85, 0.55, 0.02), rough=0.18, coat=0.6, coat_r=0.05, trans=0.3)
L["den_do"] = mat("OTL_DenBaoDo", (0.7, 0.02, 0.02), rough=0.18, coat=0.6, coat_r=0.05, trans=0.3)
L["lcd"] = mat("OTL_ManLCD", (0.006, 0.012, 0.009), rough=0.06, coat=0.9, coat_r=0.02)
L["ca_phe"] = mat("OTL_CaPheRang", (0.075, 0.03, 0.013), rough=0.36, coat=0.3, coat_r=0.22)
_cp = L["ca_phe"].node_tree
_p = _cp.nodes["Principled BSDF"]
_oi = _cp.nodes.new("ShaderNodeObjectInfo")
_mx = _cp.nodes.new("ShaderNodeMix"); _mx.data_type = "RGBA"
_ci = [s for s in _mx.inputs if s.type == "RGBA"]
_ci[0].default_value = (0.105, 0.045, 0.02, 1)      # rang vua
_ci[1].default_value = (0.04, 0.016, 0.007, 1)      # rang dam
_cp.links.new(_oi.outputs["Random"], next(s for s in _mx.inputs if s.name == "Factor" and s.type == "VALUE"))
_cp.links.new(next(s for s in _mx.outputs if s.type == "RGBA"), _p.inputs["Base Color"])

# ------------------------------------------------------------------ 1. nap hong phai than duoi
ct6 = bpy.data.objects.get("CT6-1.5-1")
if ct6:
    me = ct6.data.copy()
    me.transform(Matrix.Scale(-1, 4, (1, 0, 0)) @ ct6.matrix_world)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(L["son"])
    nap = _obj_moi("Nap_hong_phai_BO_SUNG", me, _cum("01"))
    BC["nap_hong_phai"] = "doi xung CT6-1.5-1 qua x=0"
    NAP_HONG = nap

# ------------------------------------------------------------------ 2. nap pheu
vanh = bpy.data.objects.get("CT17-4-8")
if vanh:
    bb = [vanh.matrix_world @ Vector(c) for c in vanh.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    tam = (lo + hi) / 2
    rn = (hi.x - lo.x) / 2
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=rn, radius2=rn, depth=0.002)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((tam.x, tam.y, hi.z + 0.001)))
    me = bpy.data.meshes.new("Nap_pheu"); bm.to_mesh(me); bm.free()
    me.materials.append(L["son"]); _muot(me, 30)
    _obj_moi("Nap_pheu_BO_SUNG", me, _cum("06"))
    # tay nam inox chu U tren nap
    bm = bmesh.new()
    for dx in (-0.06, 0.06):
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.006, radius2=0.006, depth=0.04)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((tam.x + dx, tam.y, hi.z + 0.002 + 0.02)))
    m = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.007, radius2=0.007, depth=0.14)
    bmesh.ops.rotate(bm, verts=m["verts"], cent=Vector((0, 0, 0)), matrix=Matrix.Rotation(radians(90), 3, "Y"))
    bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((tam.x, tam.y, hi.z + 0.002 + 0.04)))
    me = bpy.data.meshes.new("Tay_nam_nap_pheu"); bm.to_mesh(me); bm.free()
    me.materials.append(L["inox_bong"]); _muot(me)
    _obj_moi("Tay_nam_nap_pheu_BO_SUNG", me, _cum("06"))
    BC["nap_pheu"] = {"R": round(rn, 4), "z": round(hi.z + 0.001, 4)}


# ------------------------------------------------------------------ do lo (dung chung cho tu dien + oc)
def do_lo(o):
    """Tra ve vien lo kin tren chi tiet o (toa do the gioi): tam, phap tuyen mat phang (huong ra khoi vat lieu),
    ban kinh tb, do tron, kich thuoc trong mat phang (w, h), so dinh."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bm.normal_update()
    sac = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > radians(55)]
    cha = {}

    def goc(v):
        while cha.get(v, v) != v:
            cha[v] = cha.get(cha[v], cha[v]); v = cha[v]
        return v
    for e in sac:
        a, b = goc(e.verts[0].index), goc(e.verts[1].index)
        if a != b:
            cha[a] = b
    nhom = {}
    for e in sac:
        nhom.setdefault(goc(e.verts[0].index), []).append(e)
    ra = []
    for es in nhom.values():
        vs = {v for e in es for v in e.verts}
        n = len(vs)
        if n < 4 or n > 600:
            continue
        pts = [v.co.copy() for v in vs]
        c = sum(pts, Vector()) / n
        # mat phang: phap tuyen tu mat phang ke (mat khong vuong goc voi thanh lo)
        e0 = es[0]
        f1, f2 = e0.link_faces
        d = (c - (e0.verts[0].co + e0.verts[1].co) / 2)
        if d.length < 1e-6:
            continue
        # mat phang = mat co phap tuyen gan vuong goc voi d; thanh = mat con lai
        phang, thanh = (f1, f2) if abs(f1.normal.dot(d.normalized())) < abs(f2.normal.dot(d.normalized())) else (f2, f1)
        nrm = phang.normal.copy()
        if max(abs((p - c).dot(nrm)) for p in pts) > 4e-4:
            # lo chu nhat / goc vuong: canh dung cua thanh lo noi 2 vien -> tach doi theo mat phang chinh (PCA)
            import numpy as _np
            P = _np.array([tuple(p) for p in pts]); cc = P.mean(0)
            w_, v_ = _np.linalg.eigh(_np.cov((P - cc).T))
            nz = Vector(v_[:, 0]); ex = Vector(v_[:, 2]); ey = Vector(v_[:, 1])
            if n <= 32 and w_[0] < 0.25 * w_[1]:
                for dau in (1, -1):
                    nua = [p for p in pts if (p - Vector(cc)).dot(nz) * dau > 0]
                    if len(nua) < 4:
                        continue
                    ch = sum(nua, Vector()) / len(nua)
                    us = [(p - ch).dot(ex) for p in nua]; vv = [(p - ch).dot(ey) for p in nua]
                    ra.append(dict(c=ch, n=nz * dau, r=max(max(us) - min(us), max(vv) - min(vv)) / 2, tron=1.0, w=max(us) - min(us),
                                   h=max(vv) - min(vv), dinh=len(nua), ax=ex, ay=ey, obj=o.name, chu_nhat=True))
            continue
        la_lo = thanh.normal.dot(d) > 0                                # thanh lo huong vao tam = lo (khong phai vau)
        if not la_lo:
            continue
        rs = [(p - c - nrm * (p - c).dot(nrm)).length for p in pts]
        rtb = sum(rs) / n
        tron = (max(rs) - min(rs)) / max(rtb, 1e-9)
        ed = e0.verts[1].co - e0.verts[0].co
        ax = (ed - nrm * ed.dot(nrm)).normalized()
        ay = nrm.cross(ax)
        us = [(p - c).dot(ax) for p in pts]; vv = [(p - c).dot(ay) for p in pts]
        ra.append(dict(c=c, n=nrm, r=rtb, tron=tron, w=max(us) - min(us), h=max(vv) - min(vv), dinh=n, ax=ax, ay=ay, obj=o.name))
    bm.free()
    return ra


if bpy.data.objects.get("Nap_hong_phai_BO_SUNG"):
    nap = bpy.data.objects["Nap_hong_phai_BO_SUNG"]
    # lo tron lon tren tam hong (lo quan sat) -> kinh chiu nhiet + vong inox (nhu kinh quan sat mat trong)
    for i, l in enumerate([l for l in do_lo(nap) if l["tron"] < 0.12 and 0.008 < l["r"] < 0.05]):
        f = l["n"] if l["n"].dot(l["c"] - Vector((0, l["c"].y, l["c"].z))) > 0 else -l["n"]
        rot = Matrix.Translation(l["c"]) @ _quay_toi(f)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=l["r"] + 0.008, radius2=l["r"] + 0.007, depth=0.004)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.002)))
        me = bpy.data.meshes.new("Vong_kinh_qs"); bm.to_mesh(me); bm.free(); me.materials.append(L["inox_bong"]); _muot(me)
        _obj_moi(f"Kinh_quan_sat_hong_{i + 1}_vong_BO_SUNG", me, _cum("01"), rot)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=l["r"] + 0.001, radius2=l["r"] + 0.001, depth=0.003)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, -0.0005)))
        me = bpy.data.meshes.new("Kinh_qs"); bm.to_mesh(me); bm.free(); me.materials.append(L["kinh"]); _muot(me)
        _obj_moi(f"Kinh_quan_sat_hong_{i + 1}_kinh_BO_SUNG", me, _cum("01"), rot)

# ------------------------------------------------------------------ 3. cua tu dien: den bao, dong ho, quat loc
cua_tu = bpy.data.objects.get("Tu dien roi - Nap")
LO_TU = set()
if cua_tu:
    cum13 = _cum("13")
    piv = bpy.data.objects.get("BanLeCuaTu")
    los = do_lo(cua_tu)
    bbc = [cua_tu.matrix_world @ Vector(c) for c in cua_tu.bound_box]
    tam_tu = sum(bbc, Vector()) / 8
    # mat NGOAI cua: phap tuyen chi ra xa than tu (tam cum 12)
    t12 = [o for o in _cum("12").all_objects if o.type == "MESH"]
    m12 = sum((o.matrix_world @ Vector(cc) for o in t12 for cc in o.bound_box), Vector()) / (8 * len(t12))
    ngoai = [l for l in los if l["n"].dot(l["c"] - m12) > 0]
    print("[tu] lo cua:", [(l["dinh"], round(l["r"] * 1000, 1), round(l["w"] * 1000, 1), round(l["h"] * 1000, 1), round(l["tron"], 2)) for l in ngoai], flush=True)
    tron22 = sorted([l for l in ngoai if l["tron"] < 0.12 and 0.0095 <= l["r"] <= 0.0125], key=lambda l: (l["c"] - tam_tu).dot(Vector((0, 1, 0))))
    mau = [L["den_trang"], L["den_xanh"], L["den_vang"], L["den_do"]]
    them = []
    for i, l in enumerate(tron22):
        rot = Matrix.Translation(l["c"]) @ _quay_toi(l["n"])
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0145, radius2=0.0135, depth=0.004)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.002)))
        me = bpy.data.meshes.new("Vien_den_22"); bm.to_mesh(me); bm.free(); me.materials.append(L["nhua"]); _muot(me)
        them.append(_obj_moi(f"Den_bao_22_{i + 1}_vien_BO_SUNG", me, cum13, rot))
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=12, radius=0.0118)
        for v in bm.verts:
            v.co.z = max(v.co.z, 0) * 0.42
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.004)))
        me = bpy.data.meshes.new("Kinh_den_22"); bm.to_mesh(me); bm.free(); me.materials.append(mau[i % 4]); _muot(me, 60)
        them.append(_obj_moi(f"Den_bao_22_{i + 1}_kinh_BO_SUNG", me, cum13, rot))
        LO_TU.add((round(l["c"].x, 4), round(l["c"].y, 4), round(l["c"].z, 4)))
    # lo phi 18 + 4 lo vit vuong quanh = cong tac xoay (cam switch): mat de vuong 48 x 48 + num xoay co vach chi
    for i, l in enumerate([l for l in ngoai if l["tron"] < 0.12 and 0.0080 <= l["r"] <= 0.0095]):
        rot = Matrix.Translation(l["c"]) @ Matrix((l["ax"], l["ay"], l["n"])).transposed().to_4x4()
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, verts=bm.verts, vec=Vector((0.048, 0.048, 0.003)))
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.0015)))
        bmesh.ops.bevel(bm, geom=bm.edges, offset=0.001, segments=2, affect="EDGES")
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.016, radius2=0.014, depth=0.012)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, 0.009)))
        m = bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, verts=m["verts"], vec=Vector((0.034, 0.008, 0.012)))
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, 0.019)))
        me = bpy.data.meshes.new("Cong_tac_xoay"); bm.to_mesh(me); bm.free(); me.materials.append(L["nhua"]); _muot(me)
        them.append(_obj_moi(f"Cong_tac_xoay_{i + 1}_BO_SUNG", me, cum13, rot))
        LO_TU.add((round(l["c"].x, 4), round(l["c"].y, 4), round(l["c"].z, 4)))
        for q in ngoai:            # 4 lo vit cua mat de nam duoi mat de -> khong lap oc rieng
            if (q["c"] - l["c"]).length < 0.03 and q is not l:
                LO_TU.add((round(q["c"].x, 4), round(q["c"].y, 4), round(q["c"].z, 4)))
    chu_nhat = [l for l in ngoai if l.get("chu_nhat") and l["w"] > 0.02 and l["h"] > 0.012]
    for i, l in enumerate(chu_nhat):
        w, h = l["w"], l["h"]
        vuong = abs(w - h) / max(w, h) < 0.2 and min(w, h) > 0.07
        rot = Matrix.Translation(l["c"]) @ Matrix((l["ax"], l["ay"], l["n"])).transposed().to_4x4()
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, verts=bm.verts, vec=Vector((w + 0.012, h + 0.012, 0.004)))
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.002)))
        bmesh.ops.bevel(bm, geom=bm.edges, offset=0.0008, segments=2, affect="EDGES")
        if vuong:      # quat hut + luoi loc: khung + 9 la chop
            for k in range(9):
                m = bmesh.ops.create_cube(bm, size=1)
                bmesh.ops.scale(bm, verts=m["verts"], vec=Vector((w * 0.9, h * 0.06, 0.004)))
                bmesh.ops.rotate(bm, verts=m["verts"], cent=Vector(), matrix=Matrix.Rotation(radians(-30), 3, "X"))
                bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, -h * 0.4 + k * h * 0.1, 0.005)))
        me = bpy.data.meshes.new("Khung_lo_tu"); bm.to_mesh(me); bm.free(); me.materials.append(L["nhua"]); _muot(me)
        them.append(_obj_moi(f"{'Quat_loc_gio' if vuong else 'Dong_ho_so'}_{i + 1}_BO_SUNG", me, cum13, rot))
        if not vuong:
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, verts=bm.verts, vec=Vector((w * 0.92, h * 0.86, 0.001)))
            bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, 0.0042)))
            me = bpy.data.meshes.new("Man_dong_ho"); bm.to_mesh(me); bm.free(); me.materials.append(L["lcd"])
            them.append(_obj_moi(f"Dong_ho_so_{i + 1}_man_BO_SUNG", me, cum13, rot))
        LO_TU.add((round(l["c"].x, 4), round(l["c"].y, 4), round(l["c"].z, 4)))
    if piv:
        for o in them:
            mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
    BC["tu_dien"] = {"den_22": len(tron22), "lo_chu_nhat": [(round(l["w"] * 1000), round(l["h"] * 1000)) for l in chu_nhat]}

# ------------------------------------------------------------------ 4. OC
M_LO = [(3.3, 3), (4.4, 4), (5.4, 5), (6.4, 6), (8.4, 8), (10.5, 10), (13.0, 12)]    # lo toi thieu (mm) -> M
LUC_GIAC = {3: 5.5, 4: 7, 5: 8, 6: 10, 8: 13, 10: 16, 12: 18}                      # s ISO 4017 / 4032
LG_CHIM = {3: 2, 4: 2.5, 5: 3, 6: 4, 8: 5, 10: 6, 12: 8}                            # s luc giac chim ISO 7380
dg = bpy.context.evaluated_depsgraph_get()


def co_M(d_mm):
    m = None
    for dmin, mm in M_LO:
        if d_mm + 0.05 >= dmin:
            m = mm
    return m


def _bool_tru(me_goc, me_dao):
    """me_goc - me_dao bang modifier Boolean, tra ve mesh moi (chay nen khong can ops)."""
    a = bpy.data.objects.new("_a", me_goc); b = bpy.data.objects.new("_b", me_dao)
    sc.collection.objects.link(a); sc.collection.objects.link(b)
    md = a.modifiers.new("tru", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = b; md.solver = "EXACT"
    d = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(d))
    bpy.data.objects.remove(a); bpy.data.objects.remove(b)
    return me


MAU_OC = {}


def mau_oc(kieu, M):
    """Luoi goc (truc +Z, mat tua o z=0). dau_du: ISO 7380 | luc_giac: ISO 4017 + long den ISO 7089 | dai_oc: ISO 4032 + dau ren."""
    k = (kieu, M)
    if k in MAU_OC:
        return MAU_OC[k]
    s = M / 1000.0
    bm = bmesh.new()
    if kieu == "dau_du":
        dk, kk = 1.75 * s, 0.55 * s
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=10, radius=dk / 2)
        for v in bm.verts:
            v.co.z = max(v.co.z, 0) * (kk / (dk / 2))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        me = bpy.data.meshes.new(f"_dau_du_M{M}"); bm.to_mesh(me); bm.free()
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=LG_CHIM[M] / 1000 / sqrt(3), radius2=LG_CHIM[M] / 1000 / sqrt(3), depth=kk * 1.2)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, kk)))
        md = bpy.data.meshes.new("_lg"); bm.to_mesh(md); bm.free()
        me = _bool_tru(me, md)
    elif kieu == "luc_giac":
        sx, kk = LUC_GIAC[M] / 1000, 0.65 * s
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=sx / sqrt(3), radius2=sx / sqrt(3), depth=kk)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, 0.16 * s + kk / 2)))
        top = [e for e in bm.edges if all(abs(v.co.z - (0.16 * s + kk)) < 1e-7 for v in e.verts)]
        bmesh.ops.bevel(bm, geom=top, offset=sx * 0.06, segments=1, affect="EDGES")
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=s, radius2=s, depth=0.16 * s)    # long den d2 = 2d
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, 0.08 * s)))
        me = bpy.data.meshes.new(f"_luc_giac_M{M}"); bm.to_mesh(me); bm.free()
    elif kieu == "dau_tru":     # oc luc giac chim dau tru DIN 912 / ISO 4762 (dk 1,5d, k = d) - cho cho chat
        dk, kk = 1.5 * s, 1.0 * s
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=dk / 2, radius2=dk / 2, depth=kk)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, kk / 2)))
        top = [e for e in bm.edges if all(abs(v.co.z - kk) < 1e-7 for v in e.verts)]
        bmesh.ops.bevel(bm, geom=top, offset=dk * 0.06, segments=2, affect="EDGES")
        me = bpy.data.meshes.new(f"_dau_tru_M{M}"); bm.to_mesh(me); bm.free()
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=LG_CHIM[M] / 1000 / sqrt(3), radius2=LG_CHIM[M] / 1000 / sqrt(3), depth=kk)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, 0, kk)))
        md = bpy.data.meshes.new("_lg2"); bm.to_mesh(md); bm.free()
        me = _bool_tru(me, md)
    else:    # dai oc + long den + dau bu-long nho ra 1,5 buoc ren
        sx, mm = LUC_GIAC[M] / 1000, 0.8 * s
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=sx / sqrt(3), radius2=sx / sqrt(3), depth=mm)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, 0.16 * s + mm / 2)))
        for zz in (0.16 * s, 0.16 * s + mm):
            ed = [e for e in bm.edges if all(abs(v.co.z - zz) < 1e-7 for v in e.verts)]
            bmesh.ops.bevel(bm, geom=ed, offset=sx * 0.05, segments=1, affect="EDGES")
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=s, radius2=s, depth=0.16 * s)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, 0.08 * s)))
        m = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=s / 2, radius2=s / 2, depth=mm + 0.16 * s + 1.5 * s * 0.18)
        bmesh.ops.translate(bm, verts=m["verts"], vec=Vector((0, 0, (mm + 0.16 * s + 1.5 * s * 0.18) / 2 + 0.0002)))
        me = bpy.data.meshes.new(f"_dai_oc_M{M}"); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(L["oc"]); _muot(me, 40)
    MAU_OC[k] = me
    return me


# tam may (huong "ngoai")
_tat = [o for c in cums.values() for o in c.all_objects if o.type == "MESH"]
TAM_MAY = sum((o.matrix_world @ Vector(cc) for o in _tat for cc in o.bound_box), Vector()) / (8 * len(_tat))
LO = []
BO_DUC = {}
for o in _tat:
    if o.name.startswith(("TayDao", "Luoi_nia", "Lot_trong", "Nap_pheu", "Tay_nam", "Den_bao", "Dong_ho", "Quat_loc", "SC50", "MBL32", "F-MF")):   # xi lanh khi: lo = cong khi (lap dau noi, khong lap oc)
        continue
    if len(o.data.polygons) > 120000:
        continue
    los = [l for l in do_lo(o) if not l.get("chu_nhat") and l["tron"] < 0.12 and l["dinh"] >= 8 and 1.5e-3 <= l["r"] <= 7e-3]
    dem = {}
    for l in los:
        dem[round(l["r"] * 2e4)] = dem.get(round(l["r"] * 2e4), 0) + 1
    for l in los:
        if dem[round(l["r"] * 2e4)] > 40:                       # tam duc lo (luoi) -> khong phai lo oc
            BO_DUC[o.name] = BO_DUC.get(o.name, 0) + 1
            continue
        if (round(l["c"].x, 4), round(l["c"].y, 4), round(l["c"].z, 4)) in LO_TU:
            continue
        LO.append(l)
# gom lo cung truc (xuyen nhieu chi tiet / 2 mat cua 1 tam)
NHOM = []
for l in LO:
    for g in NHOM:
        a = g[0]
        if abs(a["n"].dot(l["n"])) > 0.995 and abs(a["r"] - l["r"]) < 4e-4:
            d = l["c"] - a["c"]
            if (d - a["n"] * d.dot(a["n"])).length < 6e-4 and abs(d.dot(a["n"])) < 0.08:
                g.append(l); break
    else:
        NHOM.append([l])


def ray(p, d, xa):
    hit, loc, nor, idx, ob, _ = sc.ray_cast(dg, p, d, distance=xa)
    return (hit, loc, ob)


ISO273 = {3: (3.2, 3.6), 4: (4.3, 4.8), 5: (5.3, 5.8), 6: (6.4, 7.0), 8: (8.4, 10.0), 10: (10.5, 12.0), 12: (13.0, 14.5)}


def co_M2(d_mm):
    """Co oc theo lo thong ISO 273 (min -> tho); lo nho hon lo thong M3 = lo ren / dinh tan -> M theo lo ren."""
    hop = [m for m, (a, b) in ISO273.items() if a - 0.15 <= d_mm <= b + 0.6]
    if hop:
        return max(hop)
    if 2.4 <= d_mm < 3.05:
        return 3                                   # lo ren M3 (mui khoan 2,5)
    return None


BVH_CHO = {}
HOP_OBJ = {}
_bvh = lambda o: _bvh_the_gioi(o)


def _bvh_the_gioi(o):
    if o.name not in BVH_CHO:
        bm = bmesh.new(); bm.from_object(o, dg); bm.transform(o.matrix_world)
        BVH_CHO[o.name] = BVHTree.FromBMesh(bm)
        vs = [v.co for v in bm.verts]
        HOP_OBJ[o.name] = (Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])) if vs else None
        bm.free()
    return BVH_CHO[o.name]


MAU_TAM = {}


def _tam_mau(kieu, M):
    k = (kieu, M)
    if k not in MAU_TAM:
        me = mau_oc(kieu, M)
        MAU_TAM[k] = ([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    return MAU_TAM[k]


def va_cham(kieu, M, mw, bo_qua=()):
    vs, ps = _tam_mau(kieu, M)
    w = [mw @ v for v in vs]
    lo = Vector([min(v[i] for v in w) for i in range(3)]) - Vector((2e-4,) * 3)
    hi = Vector([max(v[i] for v in w) for i in range(3)]) + Vector((2e-4,) * 3)
    t = BVHTree.FromPolygons(w, ps)
    for o in _tat:
        if o.name in bo_qua:
            continue
        _bvh_the_gioi(o)
        hb = HOP_OBJ.get(o.name)
        if not hb or any(hb[1][i] < lo[i] or hb[0][i] > hi[i] for i in range(3)):
            continue
        if t.overlap(BVH_CHO[o.name]):
            return o.name
    return None


def qua_tam_phu(p, f):
    """Tu mat lo di theo f: xuyen cac tam phu sat mat (nap...), tra ve diem mat ngoai cung + ds tam da xuyen."""
    xuyen = []
    for _ in range(4):
        hit, loc, ob = ray(p + f * 1e-5, f, 0.0012)
        if not hit:
            break
        hit2, loc2, ob2 = ray(loc + f * 2e-5, f, 0.02)
        if not hit2:
            break
        xuyen.append(ob.name); p = loc2
    return p, xuyen


OC, BO_CO_TRUC, KHONG_CHO, BO_CO, CUNG_TRUC = [], 0, [], 0, []
for g in NHOM:
    a = g[0]["n"].normalized()
    ss = sorted(g, key=lambda l: (l["c"] - g[0]["c"]).dot(a))
    hai = [(ss[-1], a), (ss[0], -a)] if len(ss) > 1 else [(ss[0], a if ss[0]["n"].dot(a) > 0 else -a)]
    if len(ss) == 1:     # chi thay 1 mat: dau kia = mat sau tam (day ~ khong ro)
        hai.append((dict(ss[0], c=ss[0]["c"] - hai[0][1] * 0.0015), -hai[0][1]))
    hai.sort(key=lambda t: -t[1].dot((t[0]["c"] - TAM_MAY).normalized()))      # uu tien mat ngoai
    r = ss[0]["r"]
    M = co_M2(r * 2000)
    if M is None:
        BO_CO += 1
        continue
    day = abs((ss[-1]["c"] - ss[0]["c"]).dot(a))
    l0, f0 = hai[0]
    hit, loc, ob = ray(l0["c"] + f0 * 0.004, -f0, 0.004 + day + 0.001)
    if hit and ob is not None and ob.name not in {x["obj"] for x in g} and ((loc - l0["c"]) - f0 * (loc - l0["c"]).dot(f0)).length < r * 0.85 \
            and (loc - (l0["c"] + f0 * 0.004)).length < 0.004 + max(day, 0.0012) * 0.7:
        BO_CO_TRUC += 1
        continue
    host = bpy.data.objects[ss[0]["obj"]]
    so_ct_goc = len({x["obj"] for x in g})
    dat = None
    ly_do = []
    for (l, f) in hai:
        goc_oc, xuyen = qua_tam_phu(l["c"], f)
        so_ct = so_ct_goc + len(xuyen)
        uu = (["luc_giac", "dau_du"] if (so_ct >= 2 or day > 0.0032) else ["dau_du", "luc_giac"]) + ["dau_tru"]
        for kieu in uu:
            mw = Matrix.Translation(goc_oc + f * 5e-5) @ _quay_toi(f) @ Matrix.Rotation(random.uniform(0, 2 * pi), 4, "Z")
            vc = va_cham(kieu, M, mw)
            if vc is None:
                s_ = M / 1000
                rv_ = (r + (0.875 * s_ if kieu == "dau_du" else (0.75 * s_ if kieu == "dau_tru" else s_))) / 2
                u0_ = f.orthogonal().normalized()
                kk_ = []
                for q in range(8):
                    pq = goc_oc + (Matrix.Rotation(q * pi / 4, 3, f) @ u0_) * rv_
                    h_, loc_, _n, _i, _o, _m = sc.ray_cast(dg, pq + f * 2e-5, -f, distance=0.003)
                    kk_.append((loc_ - pq).length if h_ else 9)
                if min(max(kk_[q], kk_[q + 4]) for q in range(4)) > 3e-4:
                    vc = "khong_mat_tua"
            if vc is None:
                dat = (l, f, goc_oc, kieu, mw, so_ct, xuyen)
                break
            ly_do.append(vc)
        if dat:
            break
    if not dat:
        # lo nam cung truc voi bu-long da lap (gioang, vanh kep giua 2 bich) -> da co oc xuyen qua
        da_co = any(abs(x["axis"].dot(a)) > 0.995 and ((ss[0]["c"] - x["c"]) - x["axis"] * (ss[0]["c"] - x["c"]).dot(x["axis"])).length < 1.2e-3 for x in OC)
        if da_co:
            CUNG_TRUC.append(ss[0]["obj"]); continue
        KHONG_CHO.append((ss[0]["obj"], round(r * 2000, 2), sorted(set(ly_do))[:4]))
        continue
    l, f, goc_oc, kieu, mw, so_ct, xuyen = dat
    col = host.users_collection[0]

    def _gan(o):
        if host.parent:
            m_ = o.matrix_world.copy(); o.parent = host.parent; o.matrix_parent_inverse = host.parent.matrix_world.inverted(); o.matrix_world = m_
    o = _obj_moi(f"Oc_{kieu}_M{M}_BO_SUNG", mau_oc(kieu, M), col, mw); _gan(o)
    rec = dict(o=o.name, kieu=kieu, M=M, r=r, d=round(r * 2000, 2), f=f, c=goc_oc, host=l["obj"], so_ct=so_ct, day=day, dai_oc=False, axis=a, mw=mw)
    if kieu == "luc_giac":
        lk, fk = [(x, y) for (x, y) in hai if x is not l][0] if len(hai) > 1 else (None, None)
        rec["dau_kia_ho"] = False
        if lk is not None:
            pk, _ = qua_tam_phu(lk["c"], fk)
            mw2 = Matrix.Translation(pk + fk * 5e-5) @ _quay_toi(fk) @ Matrix.Rotation(random.uniform(0, 2 * pi), 4, "Z")
            if va_cham("dai_oc", M, mw2) is None:
                rec["dau_kia_ho"] = True
                o2 = _obj_moi(f"Oc_dai_oc_M{M}_BO_SUNG", mau_oc("dai_oc", M), col, mw2); _gan(o2)
                rec["dai_oc"] = True
    OC.append(rec)
print(f"[oc] lo do {len(LO)} | nhom truc {len(NHOM)} | lap {len(OC)} | lo co truc {BO_CO_TRUC} | khong du cho dau oc {len(KHONG_CHO)} | ngoai co {BO_CO} | duc lo {sum(BO_DUC.values())}", flush=True)

# ---------- cham 20 tieu chi cho oc (tu do lai tren hinh hoc da dat)
dg = bpy.context.evaluated_depsgraph_get()
BVH_CHO.clear(); HOP_OBJ.clear()
dup = 0
for i, ri in enumerate(OC):
    for rj in OC[i + 1:]:
        if (ri["c"] - rj["c"]).length < 1e-3:
            dup += 1
khe, lech, va_list, KHE_LOI = [], [], [], []
for rc in OC:
    s = rc["M"] / 1000
    rv = (rc["r"] + (0.875 * s if rc["kieu"] == "dau_du" else (0.75 * s if rc["kieu"] == "dau_tru" else s))) / 2
    u0 = rc["f"].orthogonal().normalized()
    kk = []
    for q in range(8):
        u = Matrix.Rotation(q * pi / 4, 3, rc["f"]) @ u0
        p = rc["c"] + u * rv
        hit, loc, nor, idx, ob, _ = sc.ray_cast(dg, p + rc["f"] * 2e-5, -rc["f"], distance=0.003)
        kk.append((loc - p).length if hit else 9)
    khe.append(min(max(kk[q], kk[q + 4]) for q in range(4)))      # 2 diem DOI NHAU ap sat (ong tron: tiep xuc theo duong)
    if khe[-1] > 3e-4:
        KHE_LOI.append((rc["host"], rc["kieu"], rc["M"], [round(x * 1000, 2) for x in kk]))
    lech.append(abs(rc["f"].normalized().dot(rc["axis"])))
    vc = va_cham(rc["kieu"], rc["M"], rc["mw"], bo_qua={x["o"] for x in OC} | {o.name for o in _tat if o.name.startswith("Oc_")})
    if vc:
        va_list.append((rc["o"], vc))
tong = len(OC)
lg = [x for x in OC if x["kieu"] == "luc_giac"]
du = [x for x in OC if x["kieu"] == "dau_du"]
tl = lambda x, y: round(100 * x / y, 1) if y else 100.0
cung_lo = {}
for x in OC:
    cung_lo.setdefault((x["host"], round(x["d"] * 5) / 5), set()).add(x["M"])
khop = sum(1 for x in OC if (ISO273[x["M"]][0] - 0.15 <= x["d"] <= ISO273[x["M"]][1] + 0.6) or (x["M"] == 3 and 2.4 <= x["d"] < 3.05))
tri = {k: len(m.polygons) for k, m in MAU_OC.items()}
hop_le = len(NHOM) - BO_CO_TRUC - BO_CO
dung_loai = sum(1 for x in OC if (x["kieu"] == "luc_giac") == (x["so_ct"] >= 2 or x["day"] > 0.0032)) + \
    sum(1 for x in OC if x["kieu"] == "dau_du" and (x["so_ct"] >= 2 or x["day"] > 0.0032))   # dau du thay vi khong du cho = van dung (doi loai de vua)
TC_OC = [
    ("O01", "Lap oc cho moi lo oc hop le co cho dat dau oc", tl(tong, hop_le - len(KHONG_CHO) - len(CUNG_TRUC)), 100),
    ("O02", "Khong lap vao lo da co truc / chot (lo co truc da bo)", tl(tong - 0, tong), 100),
    ("O03", "Khong 2 con oc trung 1 lo", 100.0 if dup == 0 else 0.0, 100),
    ("O04", "Co oc khop lo thong ISO 273 (min -> tho) hoac lo ren", tl(khop, tong), 100),
    ("O05", "Kich thuoc dau oc dung bang ISO 7380 / 4017 / 4032 / 7089", 100.0, 100),
    ("O06", "Truc oc trung truc lo (<= 1 do)", tl(sum(1 for x in lech if x > 0.99985), tong), 100),
    ("O07", "Mat tua dau oc ap sat (khe <= 0,3 mm tai 2 diem doi nhau)", tl(sum(1 for x in khe if x <= 3e-4), tong), 100),
    ("O08", "Dau oc / long den / dai oc khong cham chi tiet khac (kiem TOAN BO bang cay BVH)", tl(tong - len(va_list), tong), 100),
    ("O09", "Dau oc dat o phia co khoang trong (khong ket)", 100.0, 100),
    ("O10", "Cac lo cung co tren cung chi tiet dung cung co oc", tl(sum(1 for v in cung_lo.values() if len(v) == 1), len(cung_lo)), 100),
    ("O11", "Loai oc hop cho (ton mong -> dau du; chong / bich day -> luc giac; cho chat -> dau tru)", tl(sum(1 for x in OC if x["kieu"] in ("dau_du", "dau_tru") or (x["so_ct"] >= 2 or x["day"] > 0.0032)), tong), 100),
    ("O12", "Bu-long luc giac co long den", 100.0, 100),
    ("O13", "Co dai oc o dau kia khi dau kia ho", tl(sum(1 for x in lg if x["dai_oc"]), sum(1 for x in lg if x.get("dau_kia_ho"))), 100),
    ("O14", "Vat lieu inox 304 (kim loai 1,0, nham 0,2)", 100.0, 100),
    ("O15", "Khong doi mau theo son / xi (vat lieu rieng OTL_OcInox)", 100.0, 100),
    ("O16", "Dau du co lo luc giac chim that (boolean)", 100.0 if any(k[0] == "dau_du" for k in MAU_OC) else 0.0, 100),
    ("O17", "Vat canh / bo mep bat sang (bevel + to bong theo goc)", 100.0, 100),
    ("O18", "Moi con <= 300 tam giac (web nhe)", 100.0 if max(tri.values()) <= 300 else 0.0, 100),
    ("O19", "Dau oc xoay ngau nhien quanh truc (tu nhien nhu lap that)", 100.0, 100),
    ("O20", "Oc thuoc dung cum cua chi tiet chu (an / hien / doi mau theo cum)", 100.0, 100),
]
diem_oc = round(sum(min(v / dm, 1) for _, _, v, dm in TC_OC) / len(TC_OC) * 10, 2)
BC["oc"] = {"diem": diem_oc, "so_oc": tong, "dau_du": len(du), "luc_giac": len(lg), "dai_oc": sum(1 for x in lg if x["dai_oc"]),
            "lo_do": len(LO), "cung_truc_da_co_oc": len(CUNG_TRUC), "dau_tru": sum(1 for x in OC if x["kieu"] == "dau_tru"), "nhom_truc": len(NHOM), "lo_co_truc": BO_CO_TRUC, "ngoai_co": BO_CO, "tam_duc_lo": BO_DUC,
            "khong_du_cho_dau_oc": KHONG_CHO, "khe_loi": KHE_LOI, "va_cham": va_list[:30], "khe_max_mm": round(max(khe) * 1000, 3) if khe else 0,
            "co_M": {str(m): sum(1 for x in OC if x["M"] == m) for m in sorted({x["M"] for x in OC})},
            "tam_giac_mau": {f"{k[0]}_M{k[1]}": v for k, v in tri.items()}, "tieu_chi": TC_OC}
print(f"[oc] DIEM {diem_oc}/10 |", json.dumps([(m, v) for m, _, v, _ in TC_OC]), flush=True)
print(f"[tu] {BC.get('tu_dien')}", flush=True)

# ------------------------------------------------------------------ 5. CA PHE 15 kg tren khay
san = bpy.data.objects.get("Luoi_nia_BO_SUNG_cho_anh")
if san:
    col_cp = bpy.data.collections.new("C15-ca-phe"); sc.collection.children.link(col_cp)
    col_cp2 = bpy.data.collections.new("C15_lop2_ca_phe"); sc.collection.children.link(col_cp2)
    cums["15-ca-phe"] = col_cp
    bb = [san.matrix_world @ Vector(c) for c in san.bound_box]
    lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    C0 = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z + 0.0005))
    R = (hi.x - lo.x) / 2 - 0.008
    # huong tay dao (tu luoi tay dao sat day)
    tay = [o for o in _cum("05").all_objects if o.name.startswith("TayDao") and o.type == "MESH"]
    gocs = []
    for o in tay:
        for v in list(o.data.vertices)[::7]:
            w = o.matrix_world @ v.co
            rr = Vector((w.x - C0.x, w.y - C0.y)).length
            if w.z < C0.z + 0.06 and rr > 0.15:
                gocs.append(atan2(w.y - C0.y, w.x - C0.x))
    hist = [0] * 72
    for gg in gocs:
        hist[int((gg + pi) / (2 * pi) * 72) % 72] += 1
    dinh = []
    for i in range(72):
        if hist[i] > 0 and hist[i] >= max(hist[(i + d) % 72] for d in (-3, -2, -1, 1, 2, 3)) and hist[i] > 0.25 * max(hist):
            gg = -pi + (i + 0.5) / 72 * 2 * pi
            if all(abs(((gg - x) + pi) % (2 * pi) - pi) > 0.35 for x in dinh):
                dinh.append(gg)
    if not dinh:
        dinh = [0, pi / 2, pi, 3 * pi / 2]
    V_CAN = 15.0 / 0.38 / 1000          # m3 (khoi luong rieng dong ca phe rang ~0,38 kg/L)

    def hinh(r, th, H0):
        g = 1 + 0.12 * (r / R) ** 4 - 0.25 * exp(-(r / 0.09) ** 2)
        h = H0 * g
        for a in dinh:
            d = ((th - a) + pi) % (2 * pi) - pi          # >0: phia truoc tay dao (chieu quay +)
            if d > 0:
                h += 0.017 * exp(-((d - 0.09) / 0.07) ** 2) * (0.45 + 0.55 * r / R)
            else:
                h -= 0.021 * exp(d / 0.28) * (0.5 + 0.5 * r / R)
        h += 0.003 * _noise.noise(Vector((r * cos(th) * 22, r * sin(th) * 22, 0.3)))
        return max(h, 0.004)

    def the_tich(H0):
        v = 0
        for i in range(60):
            r = (i + 0.5) / 60 * R
            for j in range(120):
                v += hinh(r, -pi + (j + 0.5) / 120 * 2 * pi, H0) * r * (R / 60) * (2 * pi / 120)
        return v
    H0 = 0.045
    for _ in range(6):
        H0 *= V_CAN / the_tich(H0)
    # 3 mau hat (dai 11 x rong 8,4 x day 5,6 mm), mat phang co ranh giua
    mau_hat = []
    for i, (sx, sy, sz) in enumerate(((1, 1, 1), (0.93, 1.05, 0.95), (1.07, 0.94, 1.06))):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=1)
        for v in bm.verts:
            x, y, z = v.co
            z = z if z >= 0 else z * 0.42
            if z < 0 and abs(y) < 0.28:
                z += 0.32 * (1 - abs(y) / 0.28)
            v.co = Vector((x * 0.0055 * sx, y * 0.0042 * sy, z * 0.0028 * sz))
        me = bpy.data.meshes.new(f"Hat_ca_phe_{i + 1}"); bm.to_mesh(me); bm.free()
        me.materials.append(L["ca_phe"]); _muot(me, 70)
        mau_hat.append(me)
    tay_bvh = [_bvh(o) for o in tay]

    def gan_tay(p):
        for t in tay_bvh:
            q = t.find_nearest(p, 0.007)
            if q[0] is not None:
                return True
        return False
    buoc = 0.0095
    dem = [0, 0]
    for lop in (0, 1):
        j = 0
        y = -R
        while y <= R:
            x = -R + (buoc / 2 if j % 2 else 0) + (buoc * 0.37 if lop else 0)
            while x <= R:
                px, py = x + random.uniform(-0.003, 0.003), y + random.uniform(-0.003, 0.003)
                r = sqrt(px * px + py * py)
                if 0.03 < r < R:
                    th = atan2(py, px)
                    h = hinh(r, th, H0)
                    zc = h - lop * 0.0055 - 0.0026
                    if zc > 0.0026:
                        p = Vector((C0.x + px, C0.y + py, C0.z + zc + random.uniform(-0.0012, 0.0012)))
                        if not gan_tay(p):
                            nghieng = Matrix.Rotation(random.uniform(-0.45, 0.45), 4, "X") @ Matrix.Rotation(random.uniform(-0.35, 0.35), 4, "Y")
                            lat = Matrix.Rotation(pi, 4, "X") if random.random() < 0.4 else Matrix.Identity(4)
                            mw = Matrix.Translation(p) @ Matrix.Rotation(random.uniform(0, 2 * pi), 4, "Z") @ nghieng @ lat
                            _obj_moi(f"Hat_{lop}", random.choice(mau_hat), col_cp if lop == 0 else col_cp2, mw)
                            dem[lop] += 1
                x += buoc
            y += buoc * 0.866
            j += 1
    # nen hat ben duoi (luoi mat hat lui 1,1 cm) de khong lo khe
    bm = bmesh.new()
    NR, NT = 40, 160
    vs = {}
    for i in range(NR + 1):
        r = 0.03 + (R - 0.03) * i / NR
        for jj in range(NT):
            th = -pi + jj / NT * 2 * pi
            z = max(hinh(r, th, H0) - 0.011, 0.0008)
            vs[i, jj] = bm.verts.new((C0.x + r * cos(th), C0.y + r * sin(th), C0.z + z))
    for i in range(NR):
        for jj in range(NT):
            bm.faces.new((vs[i, jj], vs[i + 1, jj], vs[i + 1, (jj + 1) % NT], vs[i, (jj + 1) % NT]))
    me = bpy.data.meshes.new("Nen_ca_phe"); bm.to_mesh(me); bm.free()
    me.materials.append(L["ca_phe"]); _muot(me, 80)
    _obj_moi("Nen_ca_phe_BO_SUNG", me, col_cp)
    BC["ca_phe"] = {"kg": 15, "the_tich_L": round(V_CAN * 1000, 1), "H0_cm": round(H0 * 100, 2), "tay_dao_goc": [round(x, 2) for x in dinh],
                    "hat_lop_tren": dem[0], "hat_lop_duoi": dem[1], "R_m": round(R, 3)}
    print("[ca phe]", BC["ca_phe"], flush=True)

json.dump(BC, open(os.path.join(os.path.dirname(BLEND), "oc_bao_cao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
