# Script dựng mô hình 3D và ảnh render OTL-30 — bản lưu

Bản chép ngày 07/12/2026 để giữ lịch sử thay đổi. Bản chạy thật nằm trong thư mục
`F:\Project\112_Quanly\121_Inventor_3D\19_OTL30_Khung-may-30kg\02_Inventor_R00` (không phải repo git):
sửa ở đó, chạy ở đó, rồi chép lại vào đây. Các đường dẫn trong script là đường dẫn tuyệt đối trên máy xưởng.
File STEP, `.blend`, GLB gốc và ảnh render **không** đưa vào repo (repo công khai; media lớn để ở `F:\Kho-anh`).

| Bước | Script | Việc |
|---|---|---|
| 0 | `web3d_0_do_bang_mau_tnp.py`, `web3d_0b_bang_mau_web.py` | đo 168 màu sơn tĩnh điện từ ảnh bảng màu → `mau_otl30.json` |
| 1 | `web3d_1_step_sang_glb.py` | STEP Inventor → GLB (cascadio) |
| 2 | `web3d_2_blender_dung.py` (+ `web3d_2b_bo_sung.py`) | dựng `.blend`: vật liệu theo tên chi tiết, tay đảo, nắp, thiết bị cửa tủ, 591 ốc tự dò lỗ, 15 kg cà phê; xuất GLB từng cụm |
| — | `npx @gltf-transform/cli@4.1.1` meshopt | nén GLB |
| 4 | `web3d_4_dua_len_web.py` | xáo byte → `apple/3d/otl30/*.bin`, ảnh nền trang chủ |
| 3, 5, 6 | `web3d_3_blender_render.py`, `web3d_5_render_bien_the.py`, `web3d_6_render_dep.py` | render Cycles (6 = 3 lớp tuyến tính mỗi góc, nhận `cam` và `an`) |
| 7 | `web3d_7_lop_web.py` | mã hoá lớp render thành webp cho bộ ghép màu `mau3d.js` |
| 8 | `web3d_8_anh_san_pham.py` | ảnh đại diện sản phẩm (đen nhám + inox xước) |
| — | `web3d_bl_ra_soat.py`, `web3d_tonemap.py` | rà soát cảnh, kiểm tone map Khronos PBR Neutral |

Màu máy thật: toàn thân sơn đen nhám (kể cả cửa hông khay và 2 viền cong hai đầu vỏ trống); inox xước = vỏ trống;
inox bóng = tay đảo, thành khay; đáy khay = lưới đục lỗ.
