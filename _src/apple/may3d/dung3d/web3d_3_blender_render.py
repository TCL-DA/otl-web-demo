# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 3: render Cycles (GPU OptiX) tu .blend nguon mau, nen trong suot + bong do (shadow catcher).

  blender -b <OTL30_Web-3D_Nguon-mau.blend> -P web3d_3_blender_render.py -- <thu-muc-ra> <rong> <cao> <samples> [goc ...]

goc: home (dung huong khung 3D tren web), truoc, sau-trai, chi-tiet, tu-mo. Mac dinh: tat ca.
Do phan giai / samples cao nhat: 3840 2160 2048 (khu nhieu OptiX, nguong thich ung 0,003).
"""
import bpy, sys, os, math
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
RA, W, H, SPP = a[0], int(a[1]), int(a[2]), int(a[3])
GOC = a[4:] or ["home", "truoc", "sau-trai", "chi-tiet", "tu-mo"]
if GOC == ["khong"]:      # web3d_5 goi: chi dung canh, khong render
    GOC = []
os.makedirs(RA, exist_ok=True)
sc = bpy.context.scene

# ------------------------------------------------------------------ Cycles GPU
pr = bpy.context.preferences.addons["cycles"].preferences
for kieu in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = kieu
        pr.get_devices()
        dv = [d for d in pr.devices if d.type == kieu]
        if dv:
            for d in pr.devices:
                d.use = d.type == kieu
            print("GPU:", kieu, [d.name for d in dv], flush=True)
            break
    except Exception as e:
        print("bo qua", kieu, e)
sc.render.engine = "CYCLES"
cy = sc.cycles
cy.device = "GPU"
cy.samples = SPP
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.003
cy.use_denoising = True
try:
    cy.denoiser = "OPTIX"
except Exception:
    pass
cy.max_bounces = 16
cy.glossy_bounces = 8
cy.transmission_bounces = 12
cy.diffuse_bounces = 6
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.blur_glossy = 0.5
cy.sample_clamp_indirect = 2.5      # chan dom sang (firefly) tren inox / xi bong
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "16"
# 06/12 Thanh "render 3d phai cho ra mau y nhu that": AgX lam nhat mau dam (do #a51e22 ra hong cam) ->
# Khronos PBR Neutral = chuan anh san pham giu dung mau goc; web (three NeutralToneMapping) cung chuan nay
try:
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.look = "None"
except Exception:
    sc.view_settings.view_transform = "Standard"
print("MAU:", sc.view_settings.view_transform, flush=True)

# ------------------------------------------------------------------ hop bao may
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in sc.objects:
    if o.type == "MESH":
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
C = (mn + mx) / 2
RAD = (mx - mn).length / 2
print("hop", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx), "R", round(RAD, 3))

# ------------------------------------------------------------------ the gioi + den studio
w = bpy.data.worlds.new("Studio") if not sc.world else sc.world
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs["Strength"].default_value = 0.4
# HDRI studio di kem Blender: cho inox / son bong co canh phan chieu that (mau xam phang lam inox nhu nhua trang)
hdr = os.path.join(os.path.dirname(bpy.app.binary_path), "%d.%d" % bpy.app.version[:2],
                   "datafiles", "studiolights", "world", "studio.exr")
if os.path.exists(hdr):
    et = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
    et.image = bpy.data.images.load(hdr)
    mp = w.node_tree.nodes.new("ShaderNodeMapping")
    tc = w.node_tree.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(35))
    w.node_tree.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    w.node_tree.links.new(mp.outputs["Vector"], et.inputs["Vector"])
    # HDRI CHI cho tia phan chieu (inox co canh), con tia khuech tan / bong = xam deu -> bong do gon,
    # khong vet loang dai do dom sang thap cua HDRI
    lp = w.node_tree.nodes.new("ShaderNodeLightPath")
    mx_ = w.node_tree.nodes.new("ShaderNodeMix")
    mx_.data_type = "RGBA"
    cin = [s for s in mx_.inputs if s.type == "RGBA"]              # [A, B] mau
    cout = next(s for s in mx_.outputs if s.type == "RGBA")
    fac = next(s for s in mx_.inputs if s.name == "Factor" and s.type == "VALUE")
    cin[0].default_value = (0.55, 0.56, 0.58, 1)                   # A: xam deu
    w.node_tree.links.new(lp.outputs["Is Glossy Ray"], fac)
    w.node_tree.links.new(et.outputs["Color"], cin[1])              # B: HDRI
    w.node_tree.links.new(cout, bg.inputs["Color"])
    print("HDRI", hdr)
else:
    bg.inputs["Color"].default_value = (0.62, 0.63, 0.65, 1)
    bg.inputs["Strength"].default_value = 0.35


def den(ten, vi_tri, nhin, nang_luong, co, mau=(1, 1, 1)):
    ld = bpy.data.lights.new(ten, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = co
    ld.energy = nang_luong
    ld.color = mau
    ob = bpy.data.objects.new(ten, ld)
    sc.collection.objects.link(ob)
    ob.location = vi_tri
    d = (Vector(nhin) - Vector(vi_tri)).normalized()
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


R = RAD
K = 0.45 * (R / 2.3) ** 2        # thu 06/12: x1 lam son den len xam 79/255 -> giam ~55 %
den("Key", C + Vector((2.4, -3.2, 3.2)) * (R / 2.3), C, 2600 * K, (2.6, 1.6), (1.0, 0.97, 0.93))
fill = den("Fill", C + Vector((-3.6, -2.2, 1.4)) * (R / 2.3), C, 700 * K, (3.4, 2.4), (0.92, 0.96, 1.0))
den("Rim", C + Vector((-1.0, 3.6, 3.4)) * (R / 2.3), C, 2000 * K, (3.0, 1.2))
top = den("Top", C + Vector((0.0, 0.0, 4.4)) * (R / 2.3), C, 600 * K, (4.0, 4.0))
for o in (fill, top):      # den phu khong in mang trang len mat tru inox (vo khay ra trang toat)
    o.visible_glossy = False
sc.view_settings.exposure = -0.3       # Neutral: giu den sau, trang khong chay

bpy.ops.mesh.primitive_plane_add(size=60, location=(C.x, C.y, mn.z))
san = bpy.context.active_object
san.name = "San_BongDo"
san.is_shadow_catcher = True
# san bat bong van hien trong phan chieu: de trang mac dinh thi mat tru inox (vo khay) phan chieu ra trang toat
ms = bpy.data.materials.new("San_XamToi")
ms.use_nodes = True
ps = ms.node_tree.nodes["Principled BSDF"]
ps.inputs["Base Color"].default_value = (0.36, 0.365, 0.375, 1)   # san sang vua: inox co thu phan chieu
ps.inputs["Roughness"].default_value = 0.7
san.data.materials.append(ms)

# ------------------------------------------------------------------ camera
cd = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cd.sensor_fit = "VERTICAL"
cd.clip_end = 200


def dat_cam(huong, tam=None, ban_kinh=None, fov_doc=32.0, them=1.04):
    tam = tam or C
    rr = ban_kinh or RAD
    cd.angle_y = math.radians(fov_doc)
    fv = math.radians(fov_doc) / 2
    fh = math.atan(math.tan(fv) * W / H)
    dist = max(rr / math.sin(fv), rr / math.sin(fh)) * them
    d = Vector(huong).normalized()
    cam.location = tam + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


cua = bpy.data.objects.get("BanLeCuaTu")


def gom(ten):
    m1 = Vector((1e9,) * 3); m2 = Vector((-1e9,) * 3)
    col = next(c for c in bpy.data.collections if c.name.startswith("C" + ten))
    for o in col.all_objects:
        if o.type == "MESH":
            for v in o.bound_box:
                ww = o.matrix_world @ Vector(v)
                m1 = Vector(map(min, m1, ww)); m2 = Vector(map(max, m2, ww))
    return (m1 + m2) / 2, (m2 - m1).length / 2


# Huong khung 3D web (three: x, y len, z truoc) (1, .55, 1) = Blender (1, -1, .55)
GOCS = {
    "home": dict(huong=(1, -1, 0.55), them=0.78),
    "truoc": dict(huong=(0.22, -1, 0.14), fov_doc=24.0, them=0.74),
    "sau-trai": dict(huong=(-1, 1, 0.5), them=0.78),
    "chi-tiet": "mat",
    "tu-mo": "tu",
}
for g in GOC:
    if cua:
        cua.rotation_euler = (0, 0, math.radians(0 if g == "tu-mo" else 90))
    cfg = GOCS[g]
    if cfg == "mat":
        t, r = gom("04")
        dat_cam((0.5, -1, 0.3), tam=t, ban_kinh=r * 1.05, fov_doc=30.0, them=0.9)
    elif cfg == "tu":
        t, r = gom("12")
        dat_cam((-1, -0.35, 0.45), tam=t, ban_kinh=r * 1.5, fov_doc=30.0)
    else:
        dat_cam(**cfg)
    sc.render.filepath = os.path.join(RA, f"OTL30_{g}.png")
    bpy.ops.render.render(write_still=True)
    print("XONG", g, sc.render.filepath, flush=True)


