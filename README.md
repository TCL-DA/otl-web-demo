# OTL Roaster — phương án giao diện mới cho otlpro.com

**Xem trực tiếp:** https://tcl-da.github.io/otl-web-demo/

## 6 · Bản nhiều trang kiểu Apple (mới, 23/10/2026)

**Mở:** https://tcl-da.github.io/otl-web-demo/apple/ · Phong cách gốc: [Apple trên Refero](https://styles.refero.design/style/aecac5da-f397-4ddf-b71f-de1efc434cb8)

Làm lại theo góp ý: bỏ kiểu một trang kéo dài, dựng khung nhiều trang như apple.com/ipad và web các hãng máy rang
(Giesen, Loring, Probat). Bản đang phát triển ưu tiên tiếng Việt, gồm 20 trang:

- Trang chủ, trang dòng máy (dải biểu tượng từng model + băng chuyền), trang thiết bị.
- Mỗi model một trang riêng: OTL-1.2, 03, 06, 12, 15, 30, 60, 120. Mỗi trang có thanh phụ dính, số nổi bật,
  tính năng, ảnh và thông số.
- Thiết bị: máy tách đá OD, buồng đốt khói AB, silo OTL và cyclone rời.
- Các trang chung: So sánh 3 model cạnh nhau, Giải pháp, Hỗ trợ, Về OTL, Hỏi giá (điền sẵn model khi bấm từ trang máy).

Bản gallery theo tham chiếu Apple mới người dùng gửi ngày 23/10/2026: mặc định tối, giữ lựa chọn sáng/tối
đã lưu và có nút đổi tay. Logo giữ màu OTL; nút chính dùng xanh, ảnh máy lớn trên nền đen, media 28 px,
thanh điều hướng sản phẩm nằm trong khung bo 20 px. Các sân khấu sản phẩm vẫn tối khi xem bản sáng.
Ảnh nguồn giữ nguyên hình dáng và màu máy, không dựng thêm ánh sáng hay chi tiết phần cứng giả.
Trang chủ có mục chọn máy theo khối lượng mẻ, ba câu chuyện chi tiết bằng ảnh thật, mục “Trò chuyện với OTL”,
5 video Shorts; mọi trang có bảng chat WhatsApp / Zalo / Messenger,
liên kết mạng xã hội và nút sao chép thông tin liên hệ. Trên máy tính, Zalo hiện mã QR của số hotline;
chưa có đường dẫn Zalo OA được xác nhận.

Nội dung lấy từ bản tiếng Việt của otlpro.com và bộ hồ sơ sản phẩm máy chủ. Dải máy 1,2–500 kg và các khu vực
xuất khẩu theo cập nhật của người dùng ngày 23/10/2026. Tám mẫu máy tiêu chuẩn có trang riêng; hệ thống trên
120 kg được giới thiệu theo yêu cầu, chưa gán tên mẫu hay thông số. OTL-60/120 dùng ảnh máy thật theo ngoại lệ
đã được duyệt; sơ đồ tuần hoàn khí nằm trong mục Hệ thống. Máy tách đá OD-30 có trình xem 3D, bấm mới tải.

Trang Về OTL có câu chuyện thương hiệu, mốc 2018/2025, hiện tại và định hướng; ba cơ chế truyền nhiệt,
quy trình sáu bước và liên kết kiến thức rang. Chỉ gán năm cho mốc có nguồn, không thêm tỷ lệ ghi hồ sơ hay
khẳng định toàn bộ máy dùng chung một nền tảng điều khiển.

Thông số cần chốt trước phát hành chính thức: kích thước OTL-06/15/120 đang khác nhau giữa web, brochure
và bản vẽ; nguồn điện OTL-12/15 cần kỹ thuật xác nhận. Số liệu tiết kiệm tới 30% là công bố của OTL cho
OTL-60/120, chưa phải phép đo độc lập của bản demo.

Nguồn dựng: `_src/apple/` (`build.py` dựng trang và xử lý ảnh từ kho `F:\Kho-anh`; `kiem.py` kiểm từng trang:
lỗi, ảnh hỏng, liên kết hỏng, tràn ngang, chữ sát mép, tương tác).

Chạy `python -X utf8 _src/apple/build.py` rồi `python -u -X utf8 _src/apple/kiem.py` tại gốc repository.
Bộ kiểm chạy trên máy tính sáng/tối và điện thoại, kiểm ngôn ngữ, biểu mẫu (gồm email sai định dạng), chat,
sao chép, so sánh và điền sẵn mẫu máy. Lượt kiểm video chặn tải YouTube và chỉ xác nhận tạo iframe đúng mã;
không thay thế kiểm phát video thực tế. Bản tiếng Anh trước khi chuyển được giữ ở `_src/apple/build_en_20261023.py`.

Hồi quy tương tác: `python -u -X utf8 _src/apple/kiem_tuong_tac.py`. Kiểm menu mở/đóng nhanh, giữ và trả focus
bàn phím, khóa nền, gallery đổi nhanh đúng ảnh/mô tả/trạng thái chọn, giảm chuyển động và phục hồi sau lỗi CDN 3D.
Lượt thử lại 3D tải thư viện và mô hình thật qua máy chủ localhost. Biểu mẫu có thông báo lỗi tiếng Việt
theo từng trường, tạo bản yêu cầu để khách kiểm tra rồi mở ứng dụng email hoặc sao chép sang kênh nhắn tin.
Không tự gửi dữ liệu, không có API tiếp nhận phía máy chủ. Bản xem trước bị xóa khi khách sửa thông tin để
tránh gửi nhầm nội dung cũ. Cần cấu hình dịch vụ tiếp nhận nếu muốn gửi trực tiếp hoàn toàn trên website.

Bộ gợi ý chọn mẫu nhỏ nhất có dải khối lượng mẻ bao phủ yêu cầu; trên 120 đến 500 kg chuyển sang cấu hình
riêng. Loại hình sử dụng chỉ giúp diễn giải, không được dùng để tự suy ra thông số máy. Gợi ý không thay thế
tư vấn cấu hình, năng suất còn phụ thuộc hạt và hồ sơ rang. Hồi quy bao phủ các mốc khối lượng, giá trị sai,
email mã hóa đúng nội dung, văn bản nhập an toàn và sao chép yêu cầu.
Rà tương phản riêng: `python -u -X utf8 _src/apple/kiem.py --contrast` (20 trang × hai giao diện;
chữ thường 4,5:1, chữ lớn 3:1). Đây là kiểm tra tự động theo màu nền gần nhất, không thay thế
kiểm tra thủ công chữ trên ảnh hoặc đánh giá khả năng tiếp cận đầy đủ.

### Cập nhật 06–07/12/2026: xem 3D OTL-30, 6 thứ tiếng, bảo vệ nội dung, chấm điểm

**Chuỗi dựng** (mỗi bước `exec` ở cuối bước trước; không sửa `build.py`/`site.css`):
`build.py` → `goc.py` (+18 trang nội dung gốc) → `phong.py` (8 phong cách) → `may3d.py` (khung xem 3D) →
`chuan.py` (bảo vệ, SEO, WebP, tải ảnh) → `dich.py` (5 bản dịch). Dựng lại: `cd _src/apple; python -X utf8 build.py`.

**Xem 3D OTL-30** (`#xem-3d` trên trang `otl-30.html`): three.js 0.170 + meshopt, 15 cụm `apple/3d/otl30/*.bin`
(GLB xáo byte, giải trong bộ nhớ). Có 591 ốc, nắp, thiết bị cửa tủ và 15 kg cà phê rang trên khay (nút **Cà phê** bật/tắt).
Chọn 168 màu sơn tĩnh điện + xi inox; dải ảnh render Cycles ghép theo lớp nên đổi màu nào cũng có ảnh.
Phối **1, 2 hoặc 3 màu sơn** + 1 màu xi: vùng 1 thân máy, vùng 2 mặt trước + phễu, vùng 3 khung đế + cyclone +
tủ điện (2 màu: vùng 3 theo màu 1). Xi "Sơn toàn bộ, chừa ốc inox" sơn cả chi tiết inox theo màu thân, ốc vẫn inox.
Tên màu hiện cạnh mã là tên mô tả tính từ màu đo được, không phải tên chính thức của hãng sơn.
Chế độ **Từng chi tiết**: 12 chi tiết ngoại quan (thân + trống, mặt gang, phễu, khay nguội, xi-lanh cửa xả, khung đế,
quạt nguội, cyclone, hộp điều khiển, vỏ tủ, cửa tủ, ống thoát khói) mỗi chi tiết một màu. Ống thoát khói nằm trong cụm 02
nên tách theo vật liệu riêng `OTL_SonVo_Ong` (`dung3d/web3d_2c_ong_khoi.py`; dữ liệu cụm có `m` = vật liệu → chi tiết,
phiếu PDF liệt kê ở khoá `02o`). Lớp ảnh riêng `__c01..__c12` (c01 + c12 render lại ở R12 sau khi tách ống; render
`dung3d/web3d_6_cau_hinh_tung_chi_tiet.py`, bộ xi xước, chi tiết 01 thêm bộ sơn toàn bộ). Cụm bên trong (buồng đốt,
tấm lắp tủ điện) không ghi vào phiếu sơn.
**Kịch bản phối màu + phiếu PDF** (`may3d/phoi3d.js`): khách thêm 1–4 màu vào **Bảng phối**, bấm "Tạo 10 kịch bản" →
máy tự gán màu lên 12 chi tiết theo 12 mẫu bố cục (ống thoát khói cùng vai trò cyclone), chấm điểm (diện tích gần 60-30-10, màu trầm cho khung, màu nhiều sắc
cho thân, màu nhấn tương phản, màu khách chọn đầu tiên chiếm nhiều nhất) và lấy 10 cách tốt nhất; 1 màu thì các kịch bản
khác nhau ở màu xi. Mỗi kịch bản có ảnh render; bấm để xem đủ góc và chỉnh tiếp từng chi tiết. "Chốt và xuất phiếu PDF" dựng ngay
trên trình duyệt (jsPDF từ CDN + font Tinos Apache 2.0 trong `may3d/font/`) phiếu yêu cầu sơn tiếng Việt cho đội kỹ thuật:
thể thức văn bản VN, chữ đen, bảng màu theo vùng / chi tiết, ảnh render 3 góc, danh sách chi tiết theo màu (tên chi tiết lấy từ mô
hình 3D bằng `dung3d/web3d_8_chi_tiet_son.py` → `may3d/chi_tiet_otl30.json`). Mã cấu hình `#phoi=…` mở lại đúng cấu hình.
Mô hình và ảnh render dựng ngoài repo bằng các script `web3d_*.py` trong thư mục 3D OTL-30 của `112_Quanly\121_Inventor_3D`.
Đổi mô hình (vd 07/12: tách ống thoát khói, cơ cấu tay gạt mặt gang đổi sang inox) thì render lại trọn bộ lớp ảnh
bằng `dung3d/web3d_6_cau_hinh_tron_bo.py` vào thư mục R mới rồi mã hoá bằng `web3d_7_lop_web.py`.

Điều khiển chuột (giống Inventor/EPLAN):

| Thao tác | Tác dụng |
|---|---|
| Kéo chuột trái | xoay |
| Giữ chuột giữa kéo / kéo chuột phải | dời |
| Shift + chuột giữa | xoay |
| Lăn chuột | phóng to quanh con trỏ |
| Nhấp đúp trái | lấy điểm làm tâm xoay |
| Nhấp đúp chuột giữa / phím F | vừa khung |
| Phím H | góc nhìn ban đầu |
| Bấm mặt / cạnh / góc ViewCube (góc phải trên) | nhìn theo 26 hướng; nhãn mặt theo thứ tiếng của trang |

Cảm ứng: bấm "Chạm để xoay 3D" rồi 1 ngón xoay, 2 ngón dời + phóng to.

**6 thứ tiếng** (vi, en, fr, pt, es, ar; tiếng Ả Rập viết phải sang trái): `dich.py` gom chuỗi vào `i18n/chuoi_vi.json`
và dựng `apple/<lang>/`. Dịch máy chạy trên máy bằng `dich_may.py` (NLLB-200 3.3B, CTranslate2 GPU, bảng thuật ngữ
máy rang), không gửi nội dung ra ngoài. Kết quả ghi vào `i18n/<lang>.json`. Menu, nút và nhãn dịch tay trong
`i18n/sua_tay.json`, bản dịch tay thắng dịch máy. Chuỗi mới: chạy `python -X utf8 dich_may.py` rồi dựng lại.
Văn phong dịch máy cần người bản xứ đọc lại trước khi dùng chính thức.

**Bảo vệ nội dung** (`chuan.py`): chặn chọn chữ, kéo ảnh, chuột phải, phím chép/lưu/in/xem nguồn; trang mờ khi rời
cửa sổ; màn đen khi in hoặc PrintScreen; `robots.txt` chặn 35 bot AI; file 3D xáo byte. Không có cách nào chặn được
100 % (chụp bằng điện thoại, công cụ chụp ngoài).

**Chấm điểm** (Playwright, chạy trong `_src/apple`):
- `python -X utf8 cham200.py [trang…]`: 208 tiêu chí (nội dung, SEO, hiệu năng, truy cập, chữ…), ghi `cham200_ket_qua.json`.
- `python -X utf8 cham_sangtoi.py [trang…]`: 217 tiêu chí cho giao diện sáng và tối.
- Tên trang: `otl-30`, `en/otl-30`, `ar/index`… Bỏ trống thì chấm cả 38 trang tiếng Việt.

## 1–5 · Bản một trang (22–23/10/2026)

Mỗi bản là một trang chủ demo dựng theo một phong cách thiết kế (thư viện [Refero Styles](https://styles.refero.design/)).

| # | Phong cách | Xem demo | Phong cách gốc |
|---|---|---|---|
| 1 | Superlative | [Mở](https://tcl-da.github.io/otl-web-demo/1-superlative.html) | [Refero](https://styles.refero.design/style/10ab6120-3d03-48ff-aebe-0b4910edc046) |
| 2 | Dyson | [Mở](https://tcl-da.github.io/otl-web-demo/2-dyson.html) | [Refero](https://styles.refero.design/style/96845df2-7ddb-420a-814e-c339f95a6554) |
| 3 | BMW.com | [Mở](https://tcl-da.github.io/otl-web-demo/3-bmw.html) | [Refero](https://styles.refero.design/style/b8899cbd-e2ca-4069-83cf-d8f8b0d71100) |
| 4 | Caldera | [Mở](https://tcl-da.github.io/otl-web-demo/4-caldera.html) | [Refero](https://styles.refero.design/style/fe8cdcf9-c850-4d52-be07-5ad269bf9ebf) |
| 5 | Peak Design | [Mở](https://tcl-da.github.io/otl-web-demo/5-peakdesign.html) | [Refero](https://styles.refero.design/style/6f3fb64d-d4c9-4ec1-86a1-7983e5180985) |

Nguồn dựng: `_src/1trang/`. Mỗi file HTML tự chứa ảnh.

Đây là bản demo để chọn hướng thiết kế, không phải web chính thức. Biểu mẫu của năm bản một trang cũ chỉ kiểm
tra dữ liệu nhập; bản nhiều trang có luồng chuẩn bị nội dung email như mô tả phía trên.
