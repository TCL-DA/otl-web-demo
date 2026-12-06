"""dich_may.py — dịch máy NLLB-200 3.3B (Meta, CTranslate2, chạy GPU TRÊN MÁY — nội dung web không gửi ra ngoài).
Đọc i18n/chuoi_vi.json (build sinh ra), dịch chuỗi còn thiếu sang en / fr / pt / es / ar, ghi i18n/<lang>.json (bộ nhớ dịch:
chuỗi đã dịch không dịch lại). Thuật ngữ / menu dịch tay ở i18n/sua_tay.json luôn thắng (dich.py áp sau).
Giữ nguyên: mã máy (OTL-30, OD-30, AB-120, M9668A…), OTL, O Tesla, Artisan, đơn vị.
  python dich_may.py            (mọi tiếng)   |   python dich_may.py en fr"""
import json
import re
import sys
from pathlib import Path

import ctranslate2
import sentencepiece as spm
from huggingface_hub import snapshot_download

HERE = Path(__file__).parent
I18N = HERE / "i18n"
MA = {"en": "eng_Latn", "fr": "fra_Latn", "pt": "por_Latn", "es": "spa_Latn", "ar": "arb_Arab"}
# bảng thuật ngữ ngành máy rang: khoá cụm tiếng Việt trước khi dịch, thay đúng thuật ngữ từng tiếng (dài trước, ngắn sau)
THUAT_NGU = [
    ("cyclone rời", {"en": "standalone cyclone", "fr": "cyclone autonome", "pt": "ciclone independente", "es": "ciclón independiente", "ar": "السيكلون المستقل"}),
    ("máy đốt khói", {"en": "afterburner", "fr": "post-combusteur", "pt": "pós-combustor", "es": "postquemador", "ar": "حارق الدخان"}),
    ("lưu lượng gió", {"en": "airflow", "fr": "débit d'air", "pt": "caudal de ar", "es": "caudal de aire", "ar": "تدفق الهواء"}),
    ("băng tải", {"en": "conveyor", "fr": "convoyeur", "pt": "transportador", "es": "transportador", "ar": "الناقل"}),
    ("bộ điều khiển nhiệt", {"en": "temperature controller", "fr": "régulateur de température", "pt": "controlador de temperatura", "es": "controlador de temperatura", "ar": "وحدة التحكم في الحرارة"}),
    ("máy tách đá", {"en": "destoner", "fr": "épierreur", "pt": "despedregador", "es": "despedregadora", "ar": "فاصل الحصى"}),
    ("buồng đốt khói", {"en": "afterburner", "fr": "post-combusteur", "pt": "pós-combustor", "es": "postquemador", "ar": "حارق الدخان"}),
    ("máy rang cà phê", {"en": "coffee roaster", "fr": "torréfacteur de café", "pt": "torrador de café", "es": "tostador de café", "ar": "محمصة القهوة"}),
    ("máy rang", {"en": "roaster", "fr": "torréfacteur", "pt": "torrador", "es": "tostador", "ar": "المحمصة"}),
    ("tuần hoàn khí toàn phần", {"en": "full air recirculation", "fr": "recirculation totale de l'air", "pt": "recirculação total do ar", "es": "recirculación total del aire", "ar": "إعادة التدوير الكاملة للهواء"}),
    ("tuần hoàn khí", {"en": "air recirculation", "fr": "recirculation de l'air", "pt": "recirculação do ar", "es": "recirculación del aire", "ar": "إعادة تدوير الهواء"}),
    ("khay làm nguội", {"en": "cooling tray", "fr": "bac de refroidissement", "pt": "tabuleiro de arrefecimento", "es": "bandeja de enfriamiento", "ar": "صينية التبريد"}),
    ("trống rang", {"en": "roasting drum", "fr": "tambour de torréfaction", "pt": "tambor de torra", "es": "tambor de tueste", "ar": "أسطوانة التحميص"}),
    ("công suất đầu đốt", {"en": "burner output", "fr": "puissance du brûleur", "pt": "potência do queimador", "es": "potencia del quemador", "ar": "قدرة الموقد"}),
    ("đầu đốt", {"en": "burner", "fr": "brûleur", "pt": "queimador", "es": "quemador", "ar": "الموقد"}),
    ("buồng đốt", {"en": "combustion chamber", "fr": "chambre de combustion", "pt": "câmara de combustão", "es": "cámara de combustión", "ar": "غرفة الاحتراق"}),
    ("vỏ lụa", {"en": "chaff", "fr": "pellicules", "pt": "película", "es": "cascarilla", "ar": "القشرة الفضية"}),
    ("cửa xả", {"en": "discharge door", "fr": "porte de vidange", "pt": "porta de descarga", "es": "puerta de descarga", "ar": "باب التفريغ"}),
    ("dây chuyền", {"en": "production line", "fr": "ligne de production", "pt": "linha de produção", "es": "línea de producción", "ar": "خط الإنتاج"}),
    ("phụ tùng", {"en": "spare parts", "fr": "pièces détachées", "pt": "peças sobressalentes", "es": "repuestos", "ar": "قطع الغيار"}),
    ("luồng gió", {"en": "airflow", "fr": "flux d'air", "pt": "fluxo de ar", "es": "flujo de aire", "ar": "تدفق الهواء"}),
    ("hồ sơ rang", {"en": "roast profile", "fr": "profil de torréfaction", "pt": "perfil de torra", "es": "perfil de tueste", "ar": "ملف التحميص"}),
    ("cà phê nhân", {"en": "green coffee", "fr": "café vert", "pt": "café verde", "es": "café verde", "ar": "البن الأخضر"}),
    ("hạt xanh", {"en": "green beans", "fr": "grains verts", "pt": "grãos verdes", "es": "granos verdes", "ar": "الحبوب الخضراء"}),
    ("phễu", {"en": "hopper", "fr": "trémie", "pt": "tremonha", "es": "tolva", "ar": "القادوس"}),
    ("mỗi mẻ", {"en": "per batch", "fr": "par fournée", "pt": "por lote", "es": "por lote", "ar": "لكل دفعة"}),
    ("mẻ rang", {"en": "roast batch", "fr": "fournée", "pt": "lote de torra", "es": "lote de tueste", "ar": "دفعة التحميص"}),
    ("kg/mẻ", {"en": "kg/batch", "fr": "kg/fournée", "pt": "kg/lote", "es": "kg/lote", "ar": "كغ/دفعة"}),
    ("mẻ", {"en": "batch", "fr": "fournée", "pt": "lote", "es": "lote", "ar": "دفعة"}),
    ("rang cà phê", {"en": "coffee roasting", "fr": "torréfaction du café", "pt": "torra de café", "es": "tueste de café", "ar": "تحميص القهوة"}),
    ("cà phê rang", {"en": "roasted coffee", "fr": "café torréfié", "pt": "café torrado", "es": "café tostado", "ar": "القهوة المحمصة"}),
    ("sau rang", {"en": "after roasting", "fr": "après torréfaction", "pt": "após a torra", "es": "después del tueste", "ar": "بعد التحميص"}),
    ("người rang", {"en": "roaster", "fr": "torréfacteur", "pt": "mestre de torra", "es": "tostador", "ar": "المحمص"}),
    ("rang", {"en": "roasting", "fr": "torréfaction", "pt": "torra", "es": "tueste", "ar": "التحميص"}),
]
DAU = ["—", "–", "·", "×", "…", "→"]
GIU = re.compile(r"\bOTL Roaster\b|\bOTL[-\w.]*|\bO ?Tesla\b|\bArtisan\b|\bRoast Lab\b|\bTNP\b|\bHD\b|\b(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*[A-Z])[A-Z0-9][A-Z0-9.-]{1,}\b")


def nap():
    p = snapshot_download("JustFrederik/nllb-200-3.3B-ct2-float16")
    tr = ctranslate2.Translator(p, device="cuda", compute_type="float16")
    sp = spm.SentencePieceProcessor(model_file=str(Path(p) / "sentencepiece.bpe.model"))
    return tr, sp


def cat_cau(s):
    if len(s) < 220:
        return [s]
    return [x for x in re.split(r"(?<=[.!?;:])\s+", s) if x]


def dich(tr, sp, chuoi, ngu, lo=24):
    kq = {}
    viec = []
    for s in chuoi:
        giu = []

        def thay(m):
            giu.append(m.group(0))
            return f"ZXQ{len(giu) - 1}"
        an = GIU.sub(thay, s)
        for vi, dt in THUAT_NGU:                       # thuật ngữ ngành -> giữ chỗ, thay bằng từ đúng của tiếng đích
            def tg(m, dt=dt):
                t = dt[ngu]
                giu.append(t[:1].upper() + t[1:] if m.group(0)[:1].isupper() else t)
                return f"ZXQ{len(giu) - 1}"
            an = re.sub(re.escape(vi), tg, an, flags=re.I)
        def gd(m):                                     # dấu NLLB không có trong từ vựng (ra "⁇"): mỗi dấu 1 chỗ giữ
            giu.append(m.group(0))
            return f" ZXQ{len(giu) - 1} "
        an = re.sub("[" + "".join(DAU) + "]", gd, an)
        while True:                                    # chỗ giữ đứng liền nhau -> gộp 1 (không để máy chèn "and")
            m2 = re.search(r"ZXQ(\d+)(\s+)ZXQ(\d+)", an)
            if not m2:
                break
            giu.append(giu[int(m2.group(1))] + m2.group(2) + giu[int(m2.group(3))])
            an = an[:m2.start()] + f"ZXQ{len(giu) - 1}" + an[m2.end():]
        viec.append((s, cat_cau(an), giu))
    phang = [(i, c) for i, (_, cs, _) in enumerate(viec) for c in cs]
    ra = {}
    for k in range(0, len(phang), lo):
        lo_ = phang[k:k + lo]
        src = [["vie_Latn"] + sp.encode(c, out_type=str) + ["</s>"] for _, c in lo_]
        res = tr.translate_batch(src, target_prefix=[[MA[ngu]]] * len(src), beam_size=4, max_decoding_length=400, repetition_penalty=1.1)
        for (i, _), r in zip(lo_, res):
            toks = r.hypotheses[0][1:] if r.hypotheses[0] and r.hypotheses[0][0] == MA[ngu] else r.hypotheses[0]
            ra.setdefault(i, []).append(sp.decode(toks))
        print(f"  {ngu}: {min(k + lo, len(phang))}/{len(phang)}", end="\r", flush=True)
    for i, (s, cs, giu) in enumerate(viec):
        t = " ".join(ra.get(i, []))
        for j, g in enumerate(giu):
            if re.search(rf"ZXQ\s?{j}\b", t):
                t = re.sub(rf"ZXQ\s?{j}\b", g, t, count=1)
            else:
                t = t + "" if g in t else t
        t = re.sub(r"ZXQ\s?\d+", "", t).replace(" ⁇ ", " — ").replace("⁇", "").strip()
        t = re.sub(r"\s+([,.;:!?)])", r"\1", re.sub(r"\s{2,}", " ", t))
        if s[:1].isupper() and t[:1].islower():
            t = t[:1].upper() + t[1:]
        kq[s] = t
    print()
    return kq


if __name__ == "__main__":
    ds = sys.argv[1:] or list(MA)
    chuoi = json.loads((I18N / "chuoi_vi.json").read_text(encoding="utf-8"))
    st = json.loads((I18N / "sua_tay.json").read_text(encoding="utf-8"))
    chuoi = [s for s in chuoi if s not in st and not any(re.fullmatch(m, s) for m, _ in st.get("__mau__", []))]
    print("can dich may:", len(chuoi), flush=True)
    tr, sp = nap()
    for ngu in ds:
        p = I18N / f"{ngu}.json"
        cu = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        thieu = [s for s in chuoi if s not in cu]
        print(f"{ngu}: {len(cu)} co san, dich them {len(thieu)}", flush=True)
        if thieu:
            cu.update(dich(tr, sp, thieu, ngu))
            p.write_text(json.dumps(cu, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    print("XONG")
