import PyPDF2
import re


def pdf_oku(dosya_yolu):
    metin = ""
    with open(dosya_yolu, "rb") as f:
        okuyucu = PyPDF2.PdfReader(f)
        for sayfa in okuyucu.pages:
            sayfa_metni = sayfa.extract_text()
            if sayfa_metni:
                metin += sayfa_metni + "\n"
    return metin


def metni_temizle(metin):
    metin = re.sub(r"[ \t]+", " ", metin)
    metin = re.sub(r"\n{3,}", "\n\n", metin)
    metin = "\n".join(satir.strip() for satir in metin.splitlines())
    return metin.strip()
