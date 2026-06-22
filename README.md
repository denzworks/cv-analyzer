# CV Analiz Uygulaması

PDF formatındaki CV'leri yapay zeka ile analiz eden, güçlü/zayıf yönleri ortaya çıkaran ve sonuçları PDF rapor olarak kaydedebilen bir masaüstü uygulaması.

---

## Ne Yapar?

- PDF olarak yüklenen CV'den metni otomatik çıkarır
- OpenRouter API üzerinden ücretsiz yapay zeka modelleriyle CV'yi analiz eder
- Genel puan, ATS uyumu, teknik yeterlilik ve düzen gibi kriterlere göre değerlendirme yapar
- Güçlü yönler, zayıf yönler, eksik beceriler ve somut öneriler sunar
- Tüm sonuçları PDF rapor olarak dışa aktarabilir

---

## Proje Yapısı

```
root/
├── main.py              → Uygulamayı başlatan giriş noktası
├── gui.py               → Arayüz (pencere, butonlar, sonuç kutusu)
├── analiz.py            → OpenRouter API ile CV analizi
├── pdf_islemleri.py     → PDF okuma ve metin temizleme
├── rapor.py             → Analiz sonucunu PDF'e dönüştürme
├── requirements.txt     → Gerekli Python kütüphaneleri
└── config/
    └── config.json      → API anahtarı (buraya kendi anahtarını yaz)
```

---

## Dosyalar Ne İş Yapar?

### `main.py`
Uygulamanın başladığı yer. `gui.py` içindeki `CVAnalizUygulamasi` sınıfını çalıştırır. Çalışma dizinini otomatik olarak script klasörüne ayarlar, böylece import sorunları çıkmaz.

### `gui.py`
Tüm arayüzü yöneten dosya. `customtkinter` kütüphanesi ile dark tema destekli bir pencere oluşturur. Kullanıcı dosya seçtiğinde yolu kaydeder, "Analiz Et" butonuna basıldığında analizi ayrı bir thread'de başlatır (böylece arayüz donmaz). Analiz tamamlandığında sonuçları düzenli şekilde ekrana yazar.

### `analiz.py`
CV metnini OpenRouter API'ye gönderip yapay zekadan JSON formatında analiz sonucu alan dosya. Birden fazla ücretsiz model listesi tutar; bir model rate limit yediğinde ya da hata verdiğinde otomatik olarak listedeki sonraki modeli dener. Gelen yanıttan JSON'u ayıklar, doldurulmamış alanları temizler.

**Kullanılan modeller (sırayla denenir):**
- `google/gemma-4-31b-it:free`
- `qwen/qwen3-next-80b-a3b-instruct:free`
- `google/gemma-4-26b-a4b-it:free`
- `nvidia/nemotron-3-super-120b-a12b:free`
- `openrouter/free`

### `pdf_islemleri.py`
İki fonksiyon içerir. `pdf_oku` verilen PDF dosyasını açıp her sayfadan metni çıkarır. `metni_temizle` ise çıkarılan metindeki fazladan boşlukları, gereksiz satır sonlarını temizleyerek yapay zekaya gönderilmeden önce düzenli hale getirir.

### `rapor.py`
`reportlab` kütüphanesiyle analiz sonucunu A4 formatında bir PDF'e dönüştürür. Puanlar, güçlü yönler, zayıf yönler ve öneriler ayrı başlıklar altında düzenli biçimde raporda yer alır.

### `config/config.json`
OpenRouter API anahtarının tutulduğu dosya. Uygulama başlangıçta bu dosyayı okur.

```json
{
  "openrouter_api_key": "buraya-kendi-api-anahtarini-yaz"
}
```

---

## Kurulum

**1. Repoyu klonla:**
```bash
git clone https://github.com/kullanici-adi/cv-analyzer.git
cd cv-analyzer
```

**2. Kütüphaneleri yükle:**
```bash
pip install -r requirements.txt
```

**3. API anahtarını ayarla:**

[openrouter.ai](https://openrouter.ai) adresine ücretsiz kayıt ol, API anahtarını kopyala ve `config/config.json` dosyasına yapıştır:

```json
{
  "openrouter_api_key": "sk-or-v1-..."
}
```

**4. Uygulamayı başlat:**
```bash
python main.py
```

---

## Kullanım

1. "Dosya Seç" butonuna tıkla, PDF formatındaki CV'ni seç
2. "Analiz Et" butonuna bas
3. 30-90 saniye bekle (ücretsiz modeller zaman zaman yavaş olabilir)
4. Sonuçlar ekranda görünecek
5. İstersen "PDF Olarak Kaydet" ile raporu bilgisayarına indirebilirsin

---

## Analiz Çıktısı

| Alan | Açıklama |
|------|----------|
| Genel Puan | CV'nin genel kalitesi (X/10) |
| ATS Puanı | Otomatik eleme sistemlerine uyumluluk (X/10) |
| Teknik Puan | Teknik becerilerin yeterliliği (X/10) |
| Düzen Puanı | CV'nin görsel düzeni ve okunabilirliği (X/10) |
| Mülakat İhtimali | İşveren tarafından mülakate çağrılma olasılığı (%X) |
| Güçlü Yönler | CV'nin öne çıkan olumlu tarafları |
| Zayıf Yönler | Dikkat çekecek eksik veya hatalı noktalar |
| Eksik Beceriler | Sektörde beklenen ama CV'de bulunmayan beceriler |
| ATS Analizi | Otomatik sistemlerin bu CV'yi nasıl okuyacağı |
| İşveren Yorumu | Bir işverenin CV'ye bakışı |
| Öneriler | Uygulanabilir, somut iyileştirme adımları |

---

## Gereksinimler

- Python 3.8+
- İnternet bağlantısı (API çağrısı için)
- OpenRouter hesabı (ücretsiz)

---

## Notlar

- Uygulama yalnızca metin tabanlı PDF'leri okuyabilir. Tarayıcıyla oluşturulmuş görüntü tabanlı PDF'lerde metin çıkarılamaz.
- OpenRouter ücretsiz modelleri yoğun saatlerde rate limit verebilir. Böyle bir durumda uygulama diğer modeli otomatik dener; tüm modeller başarısız olursa birkaç dakika bekleyip tekrar deneyebilirsin.
- API anahtarını `config.json`'a yazarken başına veya sonuna boşluk bırakma.
