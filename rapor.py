from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import platform
import os


def _sistem_font_klasoru():
    isletim_sistemi = platform.system()
    if isletim_sistemi == "Windows":
        return os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
    elif isletim_sistemi == "Darwin":
        return "/Library/Fonts"
    else:
        return "/usr/share/fonts/truetype"


def _fontlari_kaydet():
    font_klasoru = _sistem_font_klasoru()

    adaylar = [
        ("Arial",    "arial.ttf",    "arialbd.ttf"),
        ("Calibri",  "calibri.ttf",  "calibrib.ttf"),
        ("Tahoma",   "tahoma.ttf",   "tahomabd.ttf"),
        ("Verdana",  "verdana.ttf",  "verdanab.ttf"),
        ("FreeSans", "FreeSans.ttf", "FreeSansBold.ttf"),
        ("DejaVu",   "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
    ]

    for ad, normal_dosya, kalin_dosya in adaylar:
        normal_yol = os.path.join(font_klasoru, normal_dosya)
        kalin_yol = os.path.join(font_klasoru, kalin_dosya)

        if not os.path.exists(normal_yol):
            continue

        pdfmetrics.registerFont(TTFont(ad, normal_yol))

        if os.path.exists(kalin_yol):
            kalin_ad = ad + "-Bold"
            pdfmetrics.registerFont(TTFont(kalin_ad, kalin_yol))
            return ad, kalin_ad

        return ad, ad

    return "Helvetica", "Helvetica-Bold"


def rapor_olustur(analiz_sonucu, kayit_yolu):
    normal_font, kalin_font = _fontlari_kaydet()

    belge = SimpleDocTemplate(
        kayit_yolu,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    stiller = getSampleStyleSheet()

    baslik_stili = ParagraphStyle(
        "baslik",
        fontName=kalin_font,
        fontSize=18,
        textColor=colors.HexColor("#1a1a2e"),
        spaceAfter=10,
        alignment=1,
    )
    bolum_stili = ParagraphStyle(
        "bolum",
        fontName=kalin_font,
        fontSize=13,
        textColor=colors.HexColor("#16213e"),
        spaceBefore=12,
        spaceAfter=6,
    )
    normal_stil = ParagraphStyle(
        "normal",
        fontName=normal_font,
        fontSize=10,
        textColor=colors.HexColor("#333333"),
        spaceAfter=4,
        leftIndent=10,
    )
    puan_stili = ParagraphStyle(
        "puan",
        fontName=normal_font,
        fontSize=11,
        textColor=colors.HexColor("#0f3460"),
        spaceAfter=4,
        leftIndent=10,
    )

    icerik = []

    icerik.append(Paragraph("CV Analiz Raporu", baslik_stili))
    icerik.append(Spacer(1, 8 * mm))

    icerik.append(Paragraph("Genel Değerlendirme", bolum_stili))
    puanlar = [
        ("Genel Puan", "genel_puan"),
        ("ATS Puanı", "ats_puani"),
        ("Teknik Puan", "teknik_puan"),
        ("Düzen Puanı", "duzen_puani"),
        ("Mülakat Çağrılma İhtimali", "mulakat_ihtimali"),
    ]
    for etiket, anahtar in puanlar:
        deger = analiz_sonucu.get(anahtar, "N/A")
        icerik.append(Paragraph(f"{etiket}: {deger}", puan_stili))
    icerik.append(Spacer(1, 6 * mm))

    bolumler = [
        ("Güçlü Yönler", "guclu_yonler"),
        ("Zayıf Yönler", "zayif_yonler"),
        ("Eksik Beceriler", "eksik_beceriler"),
        ("ATS Analizi", "ats_analizi"),
        ("İşveren Yorumu", "isveren_yorumu"),
        ("Geliştirme Önerileri", "oneriler"),
    ]

    for baslik, anahtar in bolumler:
        maddeler = analiz_sonucu.get(anahtar, [])
        if not maddeler:
            continue
        icerik.append(Paragraph(baslik, bolum_stili))
        if isinstance(maddeler, list):
            for madde in maddeler:
                guvenli = str(madde).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                icerik.append(Paragraph(f"- {guvenli}", normal_stil))
        else:
            guvenli = str(maddeler).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            icerik.append(Paragraph(guvenli, normal_stil))
        icerik.append(Spacer(1, 4 * mm))

    belge.build(icerik)
