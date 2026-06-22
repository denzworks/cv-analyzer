import requests
import json
import re

MODELLER = [
    "google/gemma-4-31b-it:free",
    "qwen/qwen3-next-80b-a3b-instruct:free", # Alternatif 1
    "google/gemma-4-26b-a4b-it:free", # Alternatif 2
    "nvidia/nemotron-3-super-120b-a12b:free", # Alternatif 3
    "openrouter/free", # Alternatif 4
]

SISTEM_KOMUTU = """Sen bir CV analiz asistanısın. Sana bir CV metni verilecek.

GOREV: CV'yi okuyup asagidaki JSON'u eksiksiz doldur.

ONEMLI KURALLAR:
1. Her puan alanina MUTLAKA bir sayi yaz. Ornek: "7/10"
2. Mulakat ihtimaline MUTLAKA yuzde yaz. Ornek: "%60"
3. Turkce yaz.
4. Sade yaz, teknik terim kullanma. Sanki karsi taraf hic CV yazmamis gibi anlat.
5. Zayif yonleri ve eksikleri acikca soyle.
6. Onerileri somut yap. "Gelistir" degil, "X ogren ve CV'ne ekle" gibi.
7. JSON disinda HICBIR sey yazma.

DOLDURULACAK JSON:
{
  "genel_puan": "?/10",
  "ats_puani": "?/10",
  "teknik_puan": "?/10",
  "duzen_puani": "?/10",
  "mulakat_ihtimali": "%?",
  "guclu_yonler": ["madde", "madde"],
  "zayif_yonler": ["madde", "madde"],
  "eksik_beceriler": ["madde", "madde"],
  "ats_analizi": ["madde", "madde"],
  "isveren_yorumu": ["madde", "madde"],
  "oneriler": ["madde", "madde"]
}"""


def api_istegi_gonder(api_anahtari, model, mesajlar):
    url = "https://openrouter.ai/api/v1/chat/completions"
    basliklar = {
        "Authorization": f"Bearer {api_anahtari}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://cv-analyzer-app",
        "X-Title": "CV Analyzer"
    }
    veri = {
        "model": model,
        "messages": mesajlar,
        "temperature": 0.4,
        "max_tokens": 1500
    }
    return requests.post(url, headers=basliklar, json=veri, timeout=90)


def yaniti_isle(icerik):
    icerik = re.sub(r"<think>.*?</think>", "", icerik, flags=re.DOTALL)
    icerik = re.sub(r"```json\s*", "", icerik)
    icerik = re.sub(r"```\s*", "", icerik)
    icerik = icerik.strip()
    eslesme = re.search(r"\{.*\}", icerik, re.DOTALL)
    if eslesme:
        icerik = eslesme.group(0)
    return json.loads(icerik)


def doldurulmamislari_temizle(sonuc):
    kotu_degerler = [
        r"^\?/10$", r"^X/10$", r"^%\?$", r"^%X$", r"^X$", r"^\?$", r"^madde$"
    ]
    puan_alanlari = ["genel_puan", "ats_puani", "teknik_puan", "duzen_puani", "mulakat_ihtimali"]
    liste_alanlari = ["guclu_yonler", "zayif_yonler", "eksik_beceriler", "ats_analizi", "isveren_yorumu", "oneriler"]

    def kotu_mu(deger):
        for p in kotu_degerler:
            if re.match(p, str(deger).strip(), re.IGNORECASE):
                return True
        return False

    for alan in puan_alanlari:
        if alan in sonuc and kotu_mu(sonuc[alan]):
            sonuc[alan] = "Belirlenemedi"

    for alan in liste_alanlari:
        if alan in sonuc and isinstance(sonuc[alan], list):
            sonuc[alan] = [x for x in sonuc[alan] if not kotu_mu(x)]
            if not sonuc[alan]:
                sonuc[alan] = ["Yeterli bilgi bulunamadi"]

    return sonuc


def cv_analiz_et(metin, api_anahtari):
    mesajlar = [
        {"role": "system", "content": SISTEM_KOMUTU},
        {"role": "user", "content": f"Bu CV'yi analiz et:\n\n{metin}"}
    ]

    son_hata = "Bilinmeyen hata"

    for model in MODELLER:
        try:
            yanit = api_istegi_gonder(api_anahtari, model, mesajlar)

            if yanit.status_code == 429:
                son_hata = f"{model} su an yogun"
                continue

            if yanit.status_code != 200:
                son_hata = f"{model} hata: {yanit.status_code}"
                continue

            veri = json.loads(yanit.text.strip())
            icerik = veri["choices"][0]["message"]["content"]

            if not icerik or not icerik.strip():
                son_hata = f"{model} bos yanit dondu"
                continue

            sonuc = yaniti_isle(icerik)
            sonuc = doldurulmamislari_temizle(sonuc)
            sonuc["_kullanilan_model"] = model
            return sonuc

        except requests.exceptions.Timeout:
            son_hata = f"{model} zaman asimi"
            continue
        except requests.exceptions.RequestException as e:
            son_hata = str(e)
            continue
        except json.JSONDecodeError as e:
            son_hata = f"JSON hatasi: {str(e)}"
            continue
        except (KeyError, IndexError) as e:
            son_hata = f"Yanit formati hatasi: {str(e)}"
            continue

    return {"hata": f"Tum modeller basarisiz oldu. Son hata: {son_hata}"}
