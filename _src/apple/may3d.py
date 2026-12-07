# may3d.py — mục "Xem 3D" kiểu Inventor trên trang máy (Claude 06/12/2026). Chạy SAU phong.py, chỉ chèn thêm, không sửa build.py.
# Mô hình: 14 cụm GLB (Blender nguồn màu → meshopt) đã xáo byte ở 3d/otl30/*.bin; lớp ảnh Cycles ghép màu ở 3d/otl30/lop/ (mau3d.js).
# Nguồn dựng: F:\Project\112_Quanly\121_Inventor_3D\19_OTL30_Khung-may-30kg\02_Inventor_R00\web3d_*.py
import json as _json
import html as _html

MAY3D = {
    "otl-30": dict(
        ten="OTL-30", thu_muc="3d/otl30/",
        cum=[
            ("01-khung-duoi", "Khung đế", "Khung chịu lực, chân tăng chỉnh"),
            ("02-khung-tren", "Khung trên và trống rang", "Vỏ trống inox, ống dẫn khí"),
            ("03-bep", "Buồng đốt", "Đầu đốt và buồng lửa dưới trống"),
            ("04-mat-gang", "Mặt gang", "Cửa xả hạt, kính quan sát, cây lấy mẫu"),
            ("05-nia", "Khay làm nguội", "Khay inox, tay đảo, xi-lanh cửa xả"),
            ("06-pheu", "Phễu nạp liệu", "Phễu chứa hạt xanh, cửa nạp khí nén"),
            ("07-quat-nguoi", "Quạt làm nguội", "Quạt hút dưới khay làm nguội"),
            ("08-cyclone", "Cyclone thu vỏ lụa", "Quạt hút khói, van xoay xả vỏ"),
            ("09-motor-trong", "Mô-tơ trống", "Hộp số và tay quay trống"),
            ("10-xilanh", "Xi-lanh cửa xả", "Mở cửa xả hạt tự động"),
            ("11-hop-dieu-khien", "Hộp điều khiển", "Màn hình cảm ứng, nút dừng khẩn"),
            ("12-tu-vo", "Tủ điện · vỏ", "Vỏ tủ sơn nhám, chân đế"),
            ("13-tu-cua", "Tủ điện · cửa", "Cửa tủ có khoá, mở được"),
            ("14-tu-bang-dien", "Tủ điện · tấm lắp", "Tấm lắp thiết bị điện"),
            ("15-ca-phe", "Cà phê đang làm nguội", "15 kg cà phê rang trên khay, tay đảo đang quay"),
        ],
        shots=[("truoc", "Mặt trước"), ("sau-trai", "Phía sau, bên trái"), ("chi-tiet", "Mặt gang và cửa xả")],
        # 07/12 Thành: phối 2 màu, 3 màu sơn + 1 màu xi → vùng sơn theo cụm (khớp VUNG trong web3d_6_render_dep.py):
        # 1 thân máy · 2 mặt trước + phễu · 3 khung đế, quạt nguội, cyclone, hộp điều khiển, tủ điện. 2 màu: vùng 3 theo màu 1.
        vung={"01": 3, "02": 1, "03": 1, "04": 2, "05": 1, "06": 2, "07": 3, "08": 3, "09": 1, "10": 1,
              "11": 3, "12": 3, "13": 3, "14": 3, "15": 1},
        # 07/12 Thành: thêm nhiều chi tiết để khách tự chỉnh → chế độ "Từng chi tiết": 11 chi tiết, mỗi chi tiết một màu
        # (khớp CHI_TIET trong web3d_6_render_dep.py; lớp ảnh __c01..__c11). Mỗi chi tiết nằm trọn trong một vùng ở trên.
        chi_tiet=[("01", "Thân máy và trống", ("02", "03", "09")), ("02", "Mặt gang", ("04",)), ("03", "Phễu nạp liệu", ("06",)),
                  ("04", "Khay làm nguội", ("05",)), ("05", "Xi-lanh cửa xả", ("10",)), ("06", "Khung đế", ("01",)),
                  ("07", "Quạt làm nguội", ("07",)), ("08", "Cyclone", ("08",)), ("09", "Hộp điều khiển", ("11",)),
                  ("10", "Vỏ tủ điện", ("12", "14")), ("11", "Cửa tủ điện", ("13",)), ("12", "Ống thoát khói", ("02",))],
        # 07/12 Thành: "đoạn ống khói airflow ko có chọn màu dc à" → ống nằm trong cụm 02 nên tách theo VẬT LIỆU riêng
        # (web3d_2c_ong_khoi.py gán OTL_SonVo_Ong); cụm 02 vẫn thuộc chi tiết 01, lưới vật liệu này thuộc chi tiết 12.
        vat_lieu_ct={"OTL_SonVo_Ong": "12"},
        # Thành 07/12: chỉ chi tiết ngoại quan → cụm bên trong không ghi vào phiếu sơn (giữ màu tiêu chuẩn xưởng)
        trong=("03", "14"),
        # diện tích nhìn thấy từng chi tiết (tỉ lệ số điểm ảnh lớp __cNN sáng rõ, 3 góc render) → tự phối 60-30-10
        dien_tich={"01": 0.076, "02": 0.138, "03": 0.101, "04": 0.08, "05": 0.013, "06": 0.103, "07": 0.026,
                   "08": 0.307, "09": 0.029, "10": 0.032, "11": 0.04, "12": 0.054},
    ),
}

# 06/12 Thành: "chọn được màu sơn cho các bộ phận ngoại quan, và chọn được màu xi cho các bộ phận inox",
# "chọn màu sơn là ở dưới có hình render luôn", "màu y như thật" → bảng màu DÙNG CHUNG với Blender (web3d_5):
# may3d/mau_otl30.json — sơn hex sRGB; xi = hệ số phản xạ kim loại thật (tuyến tính) + độ nhám.
MAU = _json.loads((HERE / "may3d" / "mau_otl30.json").read_text(encoding="utf-8"))

# 07/12: chữ do bộ chọn màu (mau3d.js) ghi ra lúc chạy — trước đây luôn tiếng Việt kể cả trang en/ar
# → bảng chữ theo thứ tiếng của trang; JS chọn theo <html lang>. Tên màu = tên MÔ TẢ theo màu đo được (OKLCH).
_W = ["den", "xamthan", "xamdam", "xam", "xamnhat", "trang", "kem", "be", "kaki", "do", "cam", "vang", "nau",
      "xanhla", "xanhngoc", "xanhduong", "tim", "hong"]
_TU_MAU = {
    "vi": dict(kim="ánh kim", w="Đen|Xám than|Xám đậm|Xám|Xám nhạt|Trắng|Kem|Be|Kaki|Đỏ|Cam|Vàng|Nâu|Xanh lá|Xanh ngọc|Xanh dương|Tím|Hồng",
               dam="đậm", nhat="nhạt", truoc=False, tron="sơn trơn", san="sơn sần", tuy="Tự chọn",
               anh="Ảnh render Blender Cycles", mota="sơn {s} · {x}", otl="đen nhám OTL (màu máy thật)",
               mautuy="màu tự chọn", nhan="Màu sơn"),
    "en": dict(kim="metallic", w="Black|Charcoal|Dark grey|Grey|Light grey|White|Cream|Beige|Khaki|Red|Orange|Yellow|Brown|Green|Teal|Blue|Purple|Pink",
               dam="Dark", nhat="Light", truoc=True, tron="smooth finish", san="textured finish", tuy="Custom",
               anh="Blender Cycles render", mota="paint {s} · {x}", otl="OTL matte black (factory colour)",
               mautuy="custom colour", nhan="Paint colour"),
    "fr": dict(kim="métallisé", w="Noir|Anthracite|Gris foncé|Gris|Gris clair|Blanc|Crème|Beige|Kaki|Rouge|Orange|Jaune|Marron|Vert|Bleu canard|Bleu|Violet|Rose",
               dam="foncé", nhat="clair", truoc=False, tron="finition lisse", san="finition texturée", tuy="Sur mesure",
               anh="Rendu Blender Cycles", mota="peinture {s} · {x}", otl="noir mat OTL (couleur d'origine)",
               mautuy="couleur personnalisée", nhan="Couleur de peinture"),
    "pt": dict(kim="metalizado", w="Preto|Antracite|Cinzento escuro|Cinzento|Cinzento claro|Branco|Creme|Bege|Caqui|Vermelho|Laranja|Amarelo|Castanho|Verde|Azul-petróleo|Azul|Roxo|Rosa",
               dam="escuro", nhat="claro", truoc=False, tron="acabamento liso", san="acabamento texturizado", tuy="Personalizado",
               anh="Render Blender Cycles", mota="pintura {s} · {x}", otl="preto mate OTL (cor original)",
               mautuy="cor personalizada", nhan="Cor da pintura"),
    "es": dict(kim="metalizado", w="Negro|Antracita|Gris oscuro|Gris|Gris claro|Blanco|Crema|Beige|Caqui|Rojo|Naranja|Amarillo|Marrón|Verde|Verde azulado|Azul|Morado|Rosa",
               dam="oscuro", nhat="claro", truoc=False, tron="acabado liso", san="acabado texturizado", tuy="Personalizado",
               anh="Render de Blender Cycles", mota="pintura {s} · {x}", otl="negro mate OTL (color original)",
               mautuy="color personalizado", nhan="Color de pintura"),
    "ar": dict(kim="معدني", w="أسود|فحمي|رمادي داكن|رمادي|رمادي فاتح|أبيض|كريمي|بيج|كاكي|أحمر|برتقالي|أصفر|بني|أخضر|أزرق مخضر|أزرق|بنفسجي|وردي",
               dam="داكن", nhat="فاتح", truoc=False, tron="طلاء أملس", san="طلاء محبب", tuy="مخصص",
               anh="صورة Blender Cycles", mota="الطلاء {s} · {x}", otl="أسود مطفأ OTL (لون الآلة الأصلي)",
               mautuy="لون مخصص", nhan="لون الطلاء"),
}


# 07/12 kịch bản phối màu + phiếu PDF (chữ JS ghi ra lúc chạy; phiếu PDF luôn tiếng Việt cho đội kỹ thuật)
_TU_KB = {
    "vi": dict(kb="Kịch bản", ap="Bấm để xem đủ các góc", dung="Đang xem", can2="Chọn ít nhất 2 màu sơn khác nhau ở mục Phối màu (2 màu hoặc 3 màu) rồi bấm tạo lại.",
               dangpdf="Đang dựng phiếu PDF (ảnh render cỡ lớn)…", xongpdf="Đã tải phiếu PDF — gửi file này cho OTL.", loipdf="Không dựng được phiếu PDF, kiểm tra kết nối mạng rồi thử lại."),
    "en": dict(kb="Scheme", ap="Click to view every angle", dung="Viewing", can2="Pick at least 2 different paint colours under Colour scheme (2 or 3 colours), then generate again.",
               dangpdf="Building the PDF request (full-size renders)…", xongpdf="PDF downloaded — send this file to OTL.", loipdf="Could not build the PDF; check your connection and try again."),
    "fr": dict(kb="Variante", ap="Cliquez pour voir tous les angles", dung="Affichée", can2="Choisissez au moins 2 couleurs différentes dans Combinaison (2 ou 3 couleurs), puis relancez.",
               dangpdf="Création du PDF (rendus pleine taille)…", xongpdf="PDF téléchargé — envoyez ce fichier à OTL.", loipdf="Impossible de créer le PDF ; vérifiez la connexion et réessayez."),
    "pt": dict(kb="Esquema", ap="Clique para ver todos os ângulos", dung="Em visualização", can2="Escolha pelo menos 2 cores diferentes em Combinação (2 ou 3 cores) e gere de novo.",
               dangpdf="A criar o PDF (renders em tamanho grande)…", xongpdf="PDF transferido — envie este ficheiro à OTL.", loipdf="Não foi possível criar o PDF; verifique a ligação e tente de novo."),
    "es": dict(kb="Esquema", ap="Pulse para ver todos los ángulos", dung="Viendo", can2="Elija al menos 2 colores distintos en Combinación (2 o 3 colores) y vuelva a generar.",
               dangpdf="Creando el PDF (renders a tamaño completo)…", xongpdf="PDF descargado: envíe este archivo a OTL.", loipdf="No se pudo crear el PDF; compruebe la conexión e inténtelo de nuevo."),
    "ar": dict(kb="مخطط", ap="انقر لرؤية كل الزوايا", dung="معروض الآن", can2="اختر لونين مختلفين على الأقل في تنسيق الألوان (لونان أو 3 ألوان) ثم أعد الإنشاء.",
               dangpdf="جارٍ إنشاء ملف PDF (صور بالحجم الكامل)…", xongpdf="تم تنزيل ملف PDF — أرسله إلى OTL.", loipdf="تعذر إنشاء ملف PDF؛ تحقق من الاتصال وحاول مرة أخرى."),
}


# 07/12 bảng phối 1–4 màu → 10 kịch bản: chữ bảng phối + tên 12 mẫu bố cục (thứ tự khớp MAU_BO trong phoi3d.js)
_TU_PHOI = {
    "vi": dict(bo="Bỏ", trong="Chưa có màu — bấm một màu ở bảng Màu sơn rồi bấm Thêm vào bảng phối.", co="Màu này đã có trong bảng phối.",
               du4="Bảng phối đã đủ 4 màu.", mot="Chỉ 1 màu: các kịch bản khác nhau ở màu xi chi tiết inox.",
               mb="Thân nổi, khung tối|Mặt trước nhấn màu|Thân đồng bộ cyclone|Khay làm nguội nhấn|Một khối, chi tiết nhấn|Hai tầng trên dưới|"
                  "Phễu và khay nhấn|Tủ điện nổi bật|Khung nổi bật|Mặt trước riêng màu|Bốn màu cân bằng|Cyclone nổi bật"),
    "en": dict(bo="Remove", trong="No colours yet — pick a colour under Paint colour, then click Add to palette.", co="This colour is already in the palette.",
               du4="The palette already has 4 colours.", mot="Only 1 colour: the schemes differ in the finish of the stainless parts.",
               mb="Bold body, dark frame|Accented front|Body matches cyclone|Accented cooling tray|Monochrome with accents|Two-tone upper and lower|"
                  "Accented hopper and tray|Featured control cabinet|Featured frame|Separate front colour|Balanced four colours|Featured cyclone"),
    "fr": dict(bo="Retirer", trong="Aucune couleur — choisissez une couleur dans Couleur de peinture, puis cliquez sur Ajouter à la palette.",
               co="Cette couleur est déjà dans la palette.", du4="La palette contient déjà 4 couleurs.",
               mot="Une seule couleur : les variantes diffèrent par la finition des pièces inox.",
               mb="Corps affirmé, châssis sombre|Façade accentuée|Corps assorti au cyclone|Bac de refroidissement accentué|Monochrome avec accents|Deux tons haut et bas|"
                  "Trémie et bac accentués|Armoire électrique en vedette|Châssis en vedette|Façade d'une autre couleur|Quatre couleurs équilibrées|Cyclone en vedette"),
    "pt": dict(bo="Remover", trong="Ainda sem cores — escolha uma cor em Cor da pintura e clique em Adicionar à paleta.",
               co="Esta cor já está na paleta.", du4="A paleta já tem 4 cores.",
               mot="Só 1 cor: os esquemas diferem no acabamento das peças inox.",
               mb="Corpo em destaque, estrutura escura|Frente em destaque|Corpo igual ao ciclone|Bandeja de arrefecimento em destaque|Monocromático com detalhes|Dois tons em cima e em baixo|"
                  "Funil e bandeja em destaque|Quadro elétrico em destaque|Estrutura em destaque|Frente com cor própria|Quatro cores equilibradas|Ciclone em destaque"),
    "es": dict(bo="Quitar", trong="Aún no hay colores: elija un color en Color de pintura y pulse Añadir a la paleta.",
               co="Este color ya está en la paleta.", du4="La paleta ya tiene 4 colores.",
               mot="Solo 1 color: los esquemas cambian el acabado de las piezas de inox.",
               mb="Cuerpo destacado, bastidor oscuro|Frente destacado|Cuerpo a juego con el ciclón|Bandeja de enfriamiento destacada|Monocromo con detalles|Dos tonos arriba y abajo|"
                  "Tolva y bandeja destacadas|Armario eléctrico destacado|Bastidor destacado|Frente de otro color|Cuatro colores equilibrados|Ciclón destacado"),
    "ar": dict(bo="إزالة", trong="لا توجد ألوان بعد — اختر لونًا من لون الطلاء ثم انقر إضافة إلى اللوحة.",
               co="هذا اللون موجود في اللوحة.", du4="اللوحة تضم 4 ألوان بالفعل.",
               mot="لون واحد فقط: تختلف المخططات في تشطيب القطع الفولاذية.",
               mb="جسم بارز وهيكل داكن|واجهة مميزة|الجسم بلون السيكلون|صينية تبريد مميزة|لون واحد مع لمسات|لونان علوي وسفلي|"
                  "قمع وصينية مميزان|خزانة كهرباء بارزة|هيكل بارز|واجهة بلون مستقل|أربعة ألوان متوازنة|سيكلون بارز"),
}


def _tu_mau():
    """Bảng chữ cho JS: từ màu theo khoá _W + tên xi / tên màu OTL lấy từ bản dịch (sua_tay thắng dịch máy)."""
    i18n = HERE / "i18n"
    st = _json.loads((i18n / "sua_tay.json").read_text(encoding="utf-8"))
    ra = {}
    for ma, d in _TU_MAU.items():
        bo = {} if ma == "vi" else _json.loads((i18n / f"{ma}.json").read_text(encoding="utf-8")) if (i18n / f"{ma}.json").exists() else {}
        dich = (lambda s: s) if ma == "vi" else (lambda s, bo=bo, ma=ma: (st.get(s) or {}).get(ma) or bo.get(s) or s)
        tu = {k: v for k, v in d.items() if k != "w"} | _TU_KB[ma] | {k: v for k, v in _TU_PHOI[ma].items() if k != "mb"}
        tu["mb"] = _TU_PHOI[ma]["mb"].split("|")
        tu["w"] = dict(zip(_W, d["w"].split("|")))
        tu["xi"] = {x["k"]: dich(x["ten"]) for x in MAU["xi"]}
        tu["otlTen"] = dich(MAU["son"][0]["ten"])
        ra[ma] = tu
    return ra

_IC = {
    "home": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
    "fit": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/><rect x="8" y="8" width="8" height="8" rx="1"/>',
    "spin": '<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/>',
    "shot": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    "full": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    "cafe": '<ellipse cx="12" cy="12" rx="6" ry="9" transform="rotate(35 12 12)"/><path d="M8 17.5c3.5-2 3.2-7.5 8-11"/>',
}


def _ic(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{_IC[k]}</svg>'


def _nut(a, nhan, goi_y, bat=None):
    pr = f' aria-pressed="{bat}"' if bat is not None else ""
    return f'<button type="button" class="x3d-b" data-a="{a}"{pr} title="{goi_y}" aria-label="{nhan}">{_ic(a)}<span class="t">{nhan}</span></button>'


def _muc_3d(cfg, kich_thuoc):
    E_ = _html.escape
    cum_ct = {}
    for i, (_, _, cs) in enumerate(cfg.get("chi_tiet", [])):
        for c in cs:
            cum_ct.setdefault(c, i)                       # chi tiết tách theo vật liệu không giành cả cụm
    so_ct = {k: (i, cs) for i, (k, _, cs) in enumerate(cfg.get("chi_tiet", []))}
    # vật liệu riêng trong cụm → chỉ số chi tiết (xem3d.js tô lưới vật liệu đó theo chi tiết này)
    vl_cum = {ma: {vl: so_ct[k][0] for vl, k in cfg.get("vat_lieu_ct", {}).items() if ma in so_ct[k][1]}
              for ma in (f[:2] for f, _, _ in cfg["cum"])}
    ds = [dict(f=f, n=n, bytes=kich_thuoc[f], v=cfg.get("vung", {}).get(f[:2], 1), c=cum_ct.get(f[:2], 0),
               **({"m": vl_cum[f[:2]]} if vl_cum[f[:2]] else {}),
               **({"t": 1} if f[:2] in cfg.get("trong", ()) else {})) for f, n, _ in cfg["cum"]]
    tong = sum(kich_thuoc.values()) / 1e6
    # 06/12 Thành: "chỉ đơn giản là render xem màu máy" → bỏ cây mô hình, mở tủ, đo, tách rời, kiểu hiển thị
    p = cfg["thu_muc"]
    s0 = MAU["son"][0]

    def o_son(s, i):
        tit = s.get("ten") or f'{s["ma"]} · sơn {"sần" if s["ht"] == "san" else "trơn"}'
        lop = ' class="san"' if s["ht"] == "san" else ""
        return (f'<button type="button"{lop} data-k="{E_(s["k"])}" aria-pressed="{str(i == 0).lower()}" title="{E_(tit)}" '
                f'aria-label="Màu sơn {E_(tit)}"><i style="background:{s["hex"]}"></i>'
                # mã dạng DP66/4259/CM dài hơn ô → cho xuống dòng sau dấu gạch chéo, không tràn sang ô bên
                f'<span>{E_(s["ma"]).replace("/", "/<wbr>")}</span></button>')

    tabs = "".join(f'<button type="button" role="tab" data-loc="{k}" aria-selected="{str(k == "den").lower()}">{E_(t)}</button>'
                   for k, t in MAU["nhom"])
    son = "".join(o_son(s, i) for i, s in enumerate(MAU["son"]))
    xi = "".join(f'<button type="button" data-k="{x["k"]}" aria-pressed="{str(i == 0).lower()}" title="{E_(x["ten"])}" '
                 f'aria-label="Màu xi {E_(x["ten"])}"><i style="background:{x["hex"]}"></i></button>' for i, x in enumerate(MAU["xi"]))
    so = "".join(f'<button type="button" data-so="{n}" aria-pressed="{str(n == 1).lower()}">{n} màu</button>' for n in (1, 2, 3))
    so += '<button type="button" data-so="4" aria-pressed="false">Từng chi tiết</button>' if cfg.get("chi_tiet") else ""
    vung = ('<button type="button" data-v="0" aria-pressed="true"><i></i><span class="v2">Thân và khung</span><span class="v3">Thân máy</span></button>'
            '<button type="button" data-v="1" aria-pressed="false"><i></i><span>Mặt trước và phễu</span></button>'
            '<button type="button" data-v="2" aria-pressed="false"><i></i><span>Khung, cyclone, tủ điện</span></button>')
    ctiet = "".join(f'<button type="button" data-c="{i}" aria-pressed="{str(i == 0).lower()}"><i></i><span>{E_(t)}</span></button>'
                    for i, (_, t, _) in enumerate(cfg.get("chi_tiet", [])))
    mau = f'''<div class="x3d-mau">
<div class="x3d-khoi x3d-phoi"><div class="x3d-hang"><b>Phối màu</b><div class="x3d-so" role="group" aria-label="Số màu sơn">{so}</div></div>
<div class="x3d-vung" role="group" aria-label="Vùng đang chọn màu" hidden>{vung}</div>
<div class="x3d-ctiet" role="group" aria-label="Chi tiết đang chọn màu" hidden>{ctiet}</div></div>
<div class="x3d-khoi"><div class="x3d-hang"><b>Màu sơn</b><span class="x3d-ten" data-ten="son" aria-live="polite">{E_(s0["ten"])}</span></div>
<div class="x3d-loc"><div class="x3d-tabs" role="tablist" aria-label="Nhóm màu sơn">{tabs}</div>
<label class="x3d-tim"><span class="sr">Tìm mã màu</span><input type="search" inputmode="search" autocomplete="off" placeholder="Tìm mã, vd M9668A"></label></div>
<div class="x3d-sw x3d-sw-son" role="group" aria-label="Bảng màu sơn tĩnh điện">{son}
<label class="x3d-tuy" title="Tự chọn màu sơn bất kỳ"><input type="color" value="#1d1e20" aria-label="Tự chọn màu sơn"><span>Tự chọn</span></label></div>
<p class="x3d-rong" hidden>Không có mã màu này trong bảng.</p></div>
<div class="x3d-khoi"><div class="x3d-hang"><b>Màu xi</b><span class="x3d-ten" data-ten="xi" aria-live="polite">{E_(MAU["xi"][0]["ten"])}</span></div>
<div class="x3d-sw x3d-sw-xi" role="group" aria-label="Màu xi các chi tiết inox">{xi}</div></div>
</div>'''
    shots = "".join(
        f'<figure data-goc="{k}"><button type="button" aria-label="Xem lớn: {E_(c)}">'
        f'<img src="{p}lop/{k}__mac-dinh_800.webp" alt="{E_(cfg["ten"])}, {E_(c).lower()} — ảnh render Blender" width="800" height="450" loading="lazy" decoding="async">'
        f'<canvas width="800" height="450" hidden></canvas></button><figcaption>{E_(c)}</figcaption></figure>' for k, c in MAU["goc_anh"])
    mau_js = {"son": MAU["son"], "xi": [{k: x[k] for k in ("k", "ten", "c", "r", "lop")} for x in MAU["xi"]], "tu": _tu_mau(),
              # tên chi tiết tiếng Việt cho phiếu PDF (đội kỹ thuật); nút trên trang lấy chữ đã dịch
              # a = diện tích nhìn thấy (tỉ lệ, đo từ lớp ảnh render 3 góc) để tự phối theo 60-30-10
              "ct": [dict(k=k, ten=t, v=cfg["vung"][cs[0]], a=cfg.get("dien_tich", {}).get(k, 1)) for k, t, cs in cfg.get("chi_tiet", [])]}
    bar = "".join([
        _nut("home", "Trang chủ", "Về góc nhìn ban đầu (H)"),
        _nut("fit", "Vừa khung", "Thu phóng vừa khung (F)"),
        _nut("spin", "Tự xoay", "Xoay tròn tự động", "false"),
        # 06/12 Thành: "không cho tải 3D, không chụp / copy" -> bỏ nút Chụp ảnh (và Tải ảnh ở ảnh lớn)
        _nut("cafe", "Cà phê", "Bật / tắt 15 kg cà phê rang trên khay làm nguội", "true"),
        _nut("full", "Toàn màn hình", "Xem toàn màn hình", "false"),
    ])
    return f'''<section class="sec dk bg-c x3d-sec" id="xem-3d"><div class="wrap">
<div class="x3d-head"><div><p class="eyebrow">Mô hình 3D · phối màu</p><h2 class="h-l">Chọn màu cho {E_(cfg["ten"])} của bạn.</h2></div>
<p class="lead">Xoay mô hình 3D, chọn màu sơn tĩnh điện theo mã và màu xi cho các chi tiết inox — ba ảnh render Blender bên dưới đổi theo ngay.</p></div>
<div class="x3d" tabindex="0" aria-label="Trình xem 3D {E_(cfg["ten"])}" data-name="{E_(cfg["ten"])}" data-base="{p}" data-files='{E_(_json.dumps(ds, ensure_ascii=False))}' data-mau='{E_(_json.dumps(mau_js, ensure_ascii=False, separators=(",", ":")))}'>
<div class="x3d-bar" role="toolbar" aria-label="Công cụ xem 3D">{bar}</div>
{mau}
<div class="x3d-vp"><img class="x3d-poster" src="{p}home_1920.webp" alt="{E_(cfg["ten"])} — ảnh dựng 3D" width="1920" height="1080" decoding="async" loading="lazy">
<div class="x3d-cv"></div>
<div class="x3d-cube" aria-hidden="true"><span data-mat hidden>Phải</span><span data-mat hidden>Trái</span><span data-mat hidden>Trên</span><span data-mat hidden>Dưới</span><span data-mat hidden>Trước</span><span data-mat hidden>Sau</span></div>
<div class="x3d-loadbox"><p class="x3d-msg">Mô hình 3D · {tong:.1f} MB</p><div class="x3d-prog"><i></i></div><button type="button" class="x3d-go">Tải mô hình 3D</button></div>
<button type="button" class="x3d-cham" aria-pressed="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 11V5a1.5 1.5 0 0 1 3 0v5l4.2.8a2 2 0 0 1 1.6 2.3L17 18a3 3 0 0 1-3 2.5h-2.6a3 3 0 0 1-2.4-1.2L5.5 14.6a1.5 1.5 0 0 1 2.3-1.9L9 14"/></svg><span>Chạm để xoay 3D</span></button>
</div>
<div class="x3d-foot"><span class="x3d-status" aria-live="polite"></span><span class="x3d-help">Kéo trái: xoay · giữ chuột giữa / kéo phải: dời · <kbd>Shift</kbd> + chuột giữa: xoay · cuộn: phóng to · nhấp đúp: lấy tâm xoay · nhấp đúp chuột giữa / <kbd>F</kbd> vừa khung · <kbd>H</kbd> trang chủ</span><span class="x3d-help-cu">1 ngón: xoay · 2 ngón: dời, phóng to</span></div>
</div>
<div class="x3d-shots">{shots}</div>
<p class="x3d-shots-ten" aria-live="polite">Ảnh render Blender Cycles · sơn đen nhám OTL (màu máy thật) · inox xước HL (như máy thật)</p>
<div class="x3d-kb"><div class="x3d-kb-dau"><div><h3>Kịch bản phối màu</h3>
<p>Chọn từ 1 đến 4 màu: bấm một màu ở bảng Màu sơn rồi bấm Thêm vào bảng phối. Hệ thống tự phối các màu đó lên 12 chi tiết ngoại quan thành 10 kịch bản đẹp nhất, mỗi kịch bản có ảnh render. Bấm một kịch bản để xem đủ các góc và chỉnh tiếp từng chi tiết; chốt thì xuất phiếu PDF cho đội kỹ thuật.</p></div>
<div class="x3d-kb-nut"><button type="button" class="x3d-kb-tao">Tạo 10 kịch bản</button><button type="button" class="x3d-kb-pdf">Chốt và xuất phiếu PDF</button></div></div>
<div class="x3d-kb-bang"><b>Bảng phối</b><div class="x3d-kb-chip" aria-live="polite"></div><button type="button" class="x3d-kb-them">Thêm vào bảng phối</button></div>
<p class="x3d-kb-tb" aria-live="polite" hidden></p><div class="x3d-kb-luoi" hidden></div></div>
<p class="x3d-note">Màu sơn lấy theo bảng màu sơn tĩnh điện TNP &amp; HD, đo từ ảnh chụp tấm mẫu nên chỉ gần đúng — đối chiếu tấm mẫu thật trước khi chốt. Mô hình và ảnh minh hoạ {E_(cfg["ten"])} bản một tủ điện; cấu hình, màu sơn và kích thước thực tế theo hợp đồng.</p>
<dialog class="x3d-lb" aria-label="Ảnh render cỡ lớn"><div class="x3d-lb-khung"><canvas width="1920" height="1080"></canvas><p class="x3d-lb-cho">Đang dựng ảnh…</p></div>
<div class="x3d-lb-dk"><button type="button" data-lb="truoc" aria-label="Ảnh trước">‹</button><p class="x3d-lb-ten"></p><button type="button" data-lb="sau" aria-label="Ảnh sau">›</button>
<button type="button" data-lb="dong" aria-label="Đóng">✕</button></div></dialog>
</div></section>'''

_IMPORTMAP = ('<script type="importmap">{"imports":{'
              '"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",'
              '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/",'
              '"three-mesh-bvh":"https://cdn.jsdelivr.net/npm/three-mesh-bvh@0.8.3/build/index.module.js"}}</script>')

_main_may3d = main


def main():
    import hashlib
    _main_may3d()
    src = HERE / "may3d"
    v = {}
    for f in ("mau3d.js", "phoi3d.js", "xem3d.js", "xem3d.css", "chi_tiet_otl30.json"):
        shutil.copy(src / f, OUT / f)
        v[f] = hashlib.md5((src / f).read_bytes()).hexdigest()[:8]
    # 07/12 phiếu yêu cầu sơn PDF: font Tinos (Apache 2.0, tương đương Times New Roman) — nạp khi bấm xuất
    (OUT / "font").mkdir(exist_ok=True)
    for f in (src / "font").iterdir():
        shutil.copy(f, OUT / "font" / f.name)
    for slug, cfg in MAY3D.items():
        trang = OUT / f"{slug}.html"
        thu = OUT / cfg["thu_muc"]
        kt = {f: (thu / f"{f}.bin").stat().st_size for f, _, _ in cfg["cum"]}
        h = trang.read_text(encoding="utf-8")
        if 'id="xem-3d"' in h:
            continue
        muc = _muc_3d(cfg, kt)
        i = h.find('id="gallery"')
        i = h.rfind("<section", 0, i) if i > 0 else h.find('<section class="sec bg-c cta-band')
        h = h[:i] + muc + "\n" + h[i:]
        h = h.replace("</head>", f'<link rel="stylesheet" href="xem3d.css?v={v["xem3d.css"]}">{_IMPORTMAP}</head>', 1)
        h = h.replace("</body>", f'<script defer src="mau3d.js?v={v["mau3d.js"]}"></script><script defer src="phoi3d.js?v={v["phoi3d.js"]}"></script>'
                      f'<script defer src="xem3d.js?v={v["xem3d.js"]}"></script></body>', 1)
        trang.write_text(h, encoding="utf-8")
        print(f"[may3d] {slug}: {len(kt)} cum, {sum(kt.values()) / 1e6:.2f} MB")

# Chuẩn hoá cuối (Claude 06/12/2026): bảo vệ nội dung + SEO + WebP + truy cập — xem chuan.py
exec(compile((HERE / "chuan.py").read_text(encoding="utf-8"), str(HERE / "chuan.py"), "exec"))
