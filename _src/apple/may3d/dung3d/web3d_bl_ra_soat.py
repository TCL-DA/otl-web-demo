# Blender (nen): nhap 14 GLB tho, in bang vat lieu -> mau CAD, so khoi, ten chi tiet mau (de dat luat gan vat lieu).
#   blender -b --factory-startup -P web3d_bl_ra_soat.py -- <thu-muc-glb-tho>
import bpy, sys, glob, os, collections
d = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
tk = collections.defaultdict(lambda: {"n": 0, "cum": collections.Counter(), "ten": collections.Counter()})
for f in sorted(glob.glob(os.path.join(d, "*.glb"))):
    cum = os.path.basename(f)[:2]
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    for o in set(bpy.data.objects) - old:
        if o.type != "MESH":
            continue
        ten = cum + ":" + o.name.split(".")[0]
        for s in o.material_slots:
            m = s.material
            if not m:
                continue
            bc = m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value
            k = "%.3f,%.3f,%.3f" % (bc[0], bc[1], bc[2])
            tk[k]["n"] += 1
            tk[k]["cum"][cum] += 1
            tk[k]["ten"][ten] += 1
for k, v in sorted(tk.items(), key=lambda x: -x[1]["n"]):
    print("MAU", k, "n=%d" % v["n"], dict(v["cum"]), "|", "; ".join(t for t, _ in v["ten"].most_common(400)))

