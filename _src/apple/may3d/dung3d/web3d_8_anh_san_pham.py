"""Web 3D OTL-30 - buoc 8 (06/12/2026): anh DAI DIEN san pham w30 cho web (the may, trang chu, so sanh...).
Thanh: "anh cho nay, lay mau den nham + inox xi di" -> thay anh Inventor cu (vo xam) bang render Blender Cycles
(web3d_6, goc truoc-trai "tt", son den nham OTL #1d1e20, inox xuoc HL).
  python web3d_8_anh_san_pham.py <render.png> <ra.png> [rong=1149] [cao=1400]
- bo bong san (shadow catcher): chi giu diem dac (alpha > 0,95) + vien khu rang cua 2 px quanh no
- cat sat may, dat vao khung dung ti le anh cu (1149 x 1400) de the tren web khong xo lech, can giua, chan may sat day."""
import sys
import numpy as np
import cv2

vao, ra = sys.argv[1], sys.argv[2]
RONG = int(sys.argv[3]) if len(sys.argv) > 3 else 1149
CAO = int(sys.argv[4]) if len(sys.argv) > 4 else 1400
LE = 0.03

im = cv2.imread(vao, cv2.IMREAD_UNCHANGED)              # PNG 16 bit RGBA (BGRA)
assert im is not None and im.shape[2] == 4, vao
im = (im / 257.0).round().astype(np.uint8) if im.dtype == np.uint16 else im
a = im[:, :, 3]
dac = (a > 242).astype(np.uint8)
gan = cv2.dilate(dac, np.ones((5, 5), np.uint8))
im[:, :, 3] = np.where(gan > 0, a, 0)
ys, xs = np.nonzero(im[:, :, 3] > 8)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
cat = im[y0:y1, x0:x1]
h, w = cat.shape[:2]
k = min(RONG * (1 - 2 * LE) / w, CAO * (1 - 2 * LE) / h)
nho = cv2.resize(cat, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
nen = np.zeros((CAO, RONG, 4), np.uint8)
ox = (RONG - nho.shape[1]) // 2
oy = CAO - round(CAO * LE) - nho.shape[0]
nen[oy:oy + nho.shape[0], ox:ox + nho.shape[1]] = nho
cv2.imwrite(ra, nen)
print("ra", ra, nen.shape[1], "x", nen.shape[0], "| may", nho.shape[1], "x", nho.shape[0])
