# -*- coding: utf-8 -*-
"""Web 3D OTL-30 - buoc 4: dua mo hinh + anh render vao nguon web demo.

  python -I web3d_4_dua_len_web.py <thu-muc-glb-meshopt> <anh-home.png> <_src/apple/3d/otl30> [<thu-muc-phoi-mau>]

- GLB -> .bin xao byte (khoa doc tu xem3d.js de chi co 1 noi giu khoa) - file tai trom khong mo thang duoc
- anh home (Cycles 4K, nen trong) -> ghep nen #e4e5e8 -> home_1920.webp (anh cho truoc khi khung 3D nap xong)
- thu muc phoi mau (web3d_5: <goc>__<son>__<xi>.png) -> bt/<ten>_800.webp + bt/<ten>_1920.webp (dai anh duoi khung 3D)
- don anh cu khong con dung (<goc>_800/_2560.webp cua ban truoc)
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

GLB, HOME, RA = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
BT = Path(sys.argv[4]) if len(sys.argv) > 4 else None
RA.mkdir(parents=True, exist_ok=True)
JS = RA.parents[1] / "may3d" / "xem3d.js"
m = re.search(r"const KHOA = \[([^\]]+)\]", JS.read_text(encoding="utf-8"))
KHOA = [int(x, 16) for x in re.findall(r"0x[0-9a-f]{2}", m.group(1))]
assert len(KHOA) == 32, KHOA

tong = 0
for f in sorted(GLB.glob("*.glb")):
    b = bytearray(f.read_bytes())
    assert b[:4] == b"glTF", f
    for i in range(len(b)):
        b[i] ^= KHOA[i & 31] ^ ((i >> 8) & 255)
    (RA / (f.stem + ".bin")).write_bytes(bytes(b))
    tong += len(b)
print(f"bin: {len(list(GLB.glob('*.glb')))} file, {tong / 1e6:.2f} MB")

NEN = (228, 229, 232, 255)


def ghep(p):
    im = Image.open(p).convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", im.size, NEN), im).convert("RGB")


ghep(HOME).resize((1920, 1080), Image.LANCZOS).save(RA / "home_1920.webp", quality=88, method=6)
print("anh cho: home_1920.webp")
for cu in list(RA.glob("*_800.webp")) + list(RA.glob("*_2560.webp")):
    cu.unlink()
    print("  don", cu.name)

if BT:
    ra_bt = RA / "bt"
    ra_bt.mkdir(exist_ok=True)

    def mot(p):
        im = ghep(p)
        im.resize((1920, 1080), Image.LANCZOS).save(ra_bt / f"{p.stem}_1920.webp", quality=86, method=6)
        im.resize((800, 450), Image.LANCZOS).save(ra_bt / f"{p.stem}_800.webp", quality=84, method=6)
        return p.stem

    ds = sorted(BT.glob("*__*__*.png"))
    with ThreadPoolExecutor(8) as ex:
        n = len(list(ex.map(mot, ds)))
    kb = sum(f.stat().st_size for f in ra_bt.iterdir()) / 1e3
    print(f"phoi mau: {n} anh -> {len(list(ra_bt.iterdir()))} webp, {kb / 1e3:.1f} MB")
