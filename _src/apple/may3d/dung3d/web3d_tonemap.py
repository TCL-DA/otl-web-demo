# -*- coding: utf-8 -*-
"""Khronos PBR Neutral (y nhu view transform Blender + three.NeutralToneMapping) cho anh EXR tuyen tinh.
Dung chung: xem thu do sang (doi exposure khong can render lai) + kiem cong thuc ghep lop tren web.

  python -I web3d_tonemap.py <vao.exr> <ra.jpg> [exposure_ev=0] [nen=#e4e5e8]
"""
import sys
import numpy as np


def doc_exr(p):
    import OpenEXR
    with OpenEXR.File(p) as f:
        ch = f.channels()
        if "RGBA" in ch:
            a = ch["RGBA"].pixels.astype(np.float32)
        else:
            a = np.dstack([ch[k].pixels for k in "RGBA"]).astype(np.float32)
    return a


def neutral(c):
    """Khronos PBR Neutral (ban 2024, khop Blender 4.2+ / three r162+)."""
    start = 0.8 - 0.04
    desat = 0.15
    x = c.min(-1, keepdims=True)
    off = np.where(x < 0.08, x - 6.25 * x * x, 0.04)
    c = c - off
    peak = c.max(-1, keepdims=True)
    d = 1 - start
    newp = 1 - d * d / (peak + d - start)
    nen = np.where(peak < start, c, c * (newp / np.maximum(peak, 1e-6)))
    g = 1 - 1 / (desat * (peak - newp) + 1)
    out = np.where(peak < start, c, nen * (1 - g) + newp * g)
    return out


def srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def ra_anh(rgba, ev=0.0, nen=(228, 229, 232)):
    """rgba: tuyen tinh, PREMULTIPLIED (Cycles film trong suot) -> anh sRGB 8 bit tren nen."""
    a = np.clip(rgba[..., 3:4], 0, 1)
    rgb = rgba[..., :3] / np.maximum(a, 1e-4)
    rgb = srgb(neutral(np.maximum(rgb * 2.0 ** ev, 0)))
    out = rgb * a + (np.array(nen) / 255.0) * (1 - a)
    return (out * 255 + 0.5).clip(0, 255).astype(np.uint8)


if __name__ == "__main__":
    from PIL import Image
    a = doc_exr(sys.argv[1])
    ev = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    nen = sys.argv[4] if len(sys.argv) > 4 else "#e4e5e8"
    nen = tuple(int(nen.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    Image.fromarray(ra_anh(a, ev, nen)).save(sys.argv[2], quality=90)
