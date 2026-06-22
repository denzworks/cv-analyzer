import customtkinter
from tkinter import filedialog
import os
import json
import threading
from pdf_islemleri import pdf_oku, metni_temizle
from analiz import cv_analiz_et
from rapor import rapor_olustur


class CVAnalizUygulamasi(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        self.title("CV Analiz Uygulamasi")
        self.geometry("1000x820")
        customtkinter.set_appearance_mode("dark")
        customtkinter.set_default_color_theme("blue")

        self.secilen_dosya = ""
        self.analiz_sonucu = {}

        self.arayuz_olustur()

    def arayuz_olustur(self):
        ust_kisim = customtkinter.CTkFrame(self, fg_color="transparent")
        ust_kisim.pack(fill="x", padx=20, pady=(15, 5))

        customtkinter.CTkLabel(ust_kisim, text="PDF CV Sec:", text_color="white", font=("Arial", 13)).pack(side="left", padx=(0, 10))

        self.dosya_kutusu = customtkinter.CTkEntry(ust_kisim, width=550, placeholder_text="Dosya yolu...")
        self.dosya_kutusu.pack(side="left", padx=(0, 10))

        customtkinter.CTkButton(ust_kisim, text="Dosya Sec", width=120, command=self.dosya_sec).pack(side="left")

        self.analiz_butonu = customtkinter.CTkButton(
            self, text="Analiz Et", height=40,
            font=("Arial", 14, "bold"), command=self.analizi_baslat
        )
        self.analiz_butonu.pack(pady=10, padx=20, fill="x")

        self.durum_etiketi = customtkinter.CTkLabel(self, text="", text_color="#aaaaaa", font=("Arial", 11))
        self.durum_etiketi.pack(pady=(0, 5))

        customtkinter.CTkLabel(self, text="Sonuclar:", text_color="white", font=("Arial", 13)).pack(anchor="w", padx=20)

        self.sonuc_kutusu = customtkinter.CTkTextbox(self, height=560, font=("Consolas", 12), wrap="word")
        self.sonuc_kutusu.pack(pady=(5, 10), padx=20, fill="both", expand=True)

        customtkinter.CTkButton(
            self, text="PDF Olarak Kaydet", height=36, command=self.pdf_kaydet
        ).pack(pady=(0, 15), padx=20)

    def dosya_sec(self):
        yol = filedialog.askopenfilename(filetypes=[("PDF Dosyalari", "*.pdf")])
        if yol:
            self.secilen_dosya = yol
            self.dosya_kutusu.delete(0, "end")
            self.dosya_kutusu.insert(0, yol)

    def analizi_baslat(self):
        if not self.secilen_dosya:
            self.sonucu_goster("Lutfen once bir PDF dosyasi secin.")
            return

        self.analiz_butonu.configure(state="disabled", text="Analiz yapiliyor...")
        self.durum_etiketi.configure(text="Istek gonderiliyor, lutfen bekleyin...")
        self.sonucu_goster("Analiz baslatildi. Bu islem 30-90 saniye surebilir...")
        self.update()

        t = threading.Thread(target=self.analiz_thread, daemon=True)
        t.start()

    def analiz_thread(self):
        try:
            metin = pdf_oku(self.secilen_dosya)
            if not metin or not metin.strip():
                self.after(0, lambda: self.sonucu_goster("PDF'den metin cikarilamadi. Dosya gorsel tabanli olabilir."))
                return

            temiz_metin = metni_temizle(metin)
            api_anahtari = self.api_anahtarini_oku()

            if not api_anahtari:
                self.after(0, lambda: self.sonucu_goster("API anahtari bulunamadi. config/config.json dosyasini kontrol edin."))
                return

            sonuc = cv_analiz_et(temiz_metin, api_anahtari)
            self.analiz_sonucu = sonuc
            self.after(0, lambda: self.sonucu_isle(sonuc))

        except Exception as e:
            self.after(0, lambda: self.sonucu_goster(f"Hata: {str(e)}"))
        finally:
            self.after(0, lambda: self.analiz_butonu.configure(state="normal", text="Analiz Et"))

    def sonucu_isle(self, sonuc):
        if "hata" in sonuc:
            mesaj = f"Hata: {sonuc['hata']}"
            if sonuc.get("ham_yanit"):
                mesaj += f"\n\nDetay:\n{sonuc['ham_yanit']}"
            mesaj += "\n\nOpenRouter ucretisz modelleri zaman zaman yogun olur. Birkai dakika bekleyip tekrar deneyin."
            self.sonucu_goster(mesaj)
            self.durum_etiketi.configure(text="Analiz basarisiz.")
        else:
            self.sonuclari_goster()
            model = sonuc.get("_kullanilan_model", "")
            self.durum_etiketi.configure(text=f"Tamamlandi | Model: {model}")

    def api_anahtarini_oku(self):
        ana_klasor = os.path.dirname(os.path.abspath(__file__))
        adaylar = [
            os.path.join(ana_klasor, "config", "config.json"),
            os.path.join(ana_klasor, "..", "config", "config.json"),
        ]
        for yol in adaylar:
            yol = os.path.normpath(yol)
            if os.path.exists(yol):
                with open(yol, "r", encoding="utf-8") as f:
                    veri = json.load(f)
                    return veri.get("openrouter_api_key", "")
        return ""

    def sonucu_goster(self, metin):
        self.sonuc_kutusu.delete("1.0", "end")
        self.sonuc_kutusu.insert("1.0", metin)

    def sonuclari_goster(self):
        self.sonuc_kutusu.delete("1.0", "end")
        s = self.analiz_sonucu
        satirlar = []

        satirlar.append("=" * 65)
        satirlar.append("  GENEL DEGERLENDIRME")
        satirlar.append("=" * 65)
        satirlar.append(f"  Genel Puan             : {s.get('genel_puan', 'N/A')}")
        satirlar.append(f"  ATS Puani              : {s.get('ats_puani', 'N/A')}")
        satirlar.append(f"  Teknik Puan            : {s.get('teknik_puan', 'N/A')}")
        satirlar.append(f"  Duzen Puani            : {s.get('duzen_puani', 'N/A')}")
        satirlar.append(f"  Mulakat Cagrilma Iht.  : {s.get('mulakat_ihtimali', 'N/A')}")
        satirlar.append("")

        def bolum_ekle(baslik, anahtar):
            maddeler = s.get(anahtar, [])
            satirlar.append("-" * 65)
            satirlar.append(f"  {baslik}")
            satirlar.append("-" * 65)
            if isinstance(maddeler, list):
                for madde in maddeler:
                    satirlar.append(f"  - {madde}")
            else:
                satirlar.append(f"  {maddeler}")
            satirlar.append("")

        bolum_ekle("GUCLU YONLER", "guclu_yonler")
        bolum_ekle("ZAYIF YONLER", "zayif_yonler")
        bolum_ekle("EKSIK BECERILER", "eksik_beceriler")
        bolum_ekle("ATS ANALIZI", "ats_analizi")
        bolum_ekle("ISVEREN YORUMU", "isveren_yorumu")
        bolum_ekle("GELISTIRME ONERILERI", "oneriler")

        self.sonuc_kutusu.insert("1.0", "\n".join(satirlar))

    def pdf_kaydet(self):
        if not self.analiz_sonucu or "hata" in self.analiz_sonucu:
            self.sonucu_goster("Once basarili bir analiz yapin.")
            return

        yol = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Dosyalari", "*.pdf")],
            initialfile="cv_analiz_raporu.pdf"
        )
        if yol:
            try:
                rapor_olustur(self.analiz_sonucu, yol)
                self.sonucu_goster(f"Rapor kaydedildi:\n{yol}")
            except Exception as e:
                self.sonucu_goster(f"PDF olusturma hatasi: {str(e)}")
