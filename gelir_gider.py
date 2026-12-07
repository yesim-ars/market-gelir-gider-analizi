"""Market gelir-gider programı: veriler.csv'yi okur, doğrular, özet çıkarır ve yeni işlem ekler."""

import csv
import os
from collections import defaultdict
from datetime import datetime

DOSYA_ADI = "veriler.csv"
BASLIKLAR = ["tarih", "tur", "kategori", "aciklama", "tutar"]
GECERLI_TURLER = ("gelir", "gider")


def turkce_kucuk(metin):
    """Türkçe kurallarına göre küçük harfe çevirir (I -> ı, İ -> i)."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def turkce_buyuk_harf(harf):
    """Tek bir harfi Türkçe kurallarına göre büyütür (i -> İ, ı -> I)."""
    return {"i": "İ", "ı": "I"}.get(harf, harf.upper())


def kategori_normallestir(kategori):
    """Kategori adını standart biçime getirir: fazla boşluklar silinir,
    her kelimenin yalnızca ilk harfi büyük olur. ('SATIŞ', 'satış' -> 'Satış')"""
    kelimeler = kategori.split()
    return " ".join(turkce_buyuk_harf(k[0]) + turkce_kucuk(k[1:]) for k in kelimeler)


def satiri_dogrula(satir):
    """Tek bir satırı kontrol eder. Hata varsa ValueError fırlatır."""
    tarih = datetime.strptime(satir["tarih"], "%Y-%m-%d")  # format yanlışsa ValueError

    tur = satir["tur"].strip().lower()
    if tur not in GECERLI_TURLER:
        raise ValueError(f"Geçersiz tür: '{satir['tur']}' (gelir veya gider olmalı)")

    tutar = float(satir["tutar"])  # boş veya sayı olmayan değerde ValueError
    if tutar < 0:
        raise ValueError(f"Negatif tutar: {tutar}")

    return tarih, tur, kategori_normallestir(satir["kategori"]), tutar


def verileri_oku(dosya_adi):
    """CSV'yi okur; geçerli kayıtları ve hata mesajlarını ayrı ayrı döndürür."""
    kayitlar = []
    hatalar = []

    try:
        with open(dosya_adi, newline="", encoding="utf-8") as f:
            okuyucu = csv.DictReader(f)
            # satır 1 başlık olduğu için veri 2. satırdan başlar
            for satir_no, satir in enumerate(okuyucu, start=2):
                try:
                    kayitlar.append(satiri_dogrula(satir))
                except (ValueError, KeyError, TypeError) as hata:
                    hatalar.append(f"Satır {satir_no}: {hata}")
    except FileNotFoundError:
        print(f"Hata: '{dosya_adi}' dosyası bulunamadı.")
        return None, None
    except PermissionError:
        print(f"Hata: '{dosya_adi}' dosyasına erişim izni yok.")
        return None, None

    return kayitlar, hatalar


def analiz_et(kayitlar):
    """Toplam gelir, gider, net kâr ve kategori bazlı toplamları hesaplar."""
    toplam = {"gelir": 0.0, "gider": 0.0}
    kategoriler = defaultdict(float)

    for _, tur, kategori, tutar in kayitlar:
        toplam[tur] += tutar
        kategoriler[(tur, kategori)] += tutar

    return toplam, kategoriler


def en_yuksek_gider(kategoriler, toplam_gider):
    """En yüksek gider kategorisini (ad, tutar, gider içindeki pay %) döndürür; gider yoksa None."""
    giderler = {kat: tutar for (tur, kat), tutar in kategoriler.items() if tur == "gider"}
    if not giderler or toplam_gider <= 0:
        return None
    kategori = max(giderler, key=giderler.get)
    tutar = giderler[kategori]
    return kategori, tutar, tutar / toplam_gider * 100


def rapor_yazdir(kayitlar, hatalar):
    toplam, kategoriler = analiz_et(kayitlar)
    net = toplam["gelir"] - toplam["gider"]

    print("=" * 40)
    print("MARKET GELİR-GİDER RAPORU")
    print("=" * 40)
    print(f"Geçerli kayıt : {len(kayitlar)}")
    print(f"Hatalı kayıt  : {len(hatalar)}")
    print("-" * 40)
    print(f"Toplam gelir  : {toplam['gelir']:>12,.2f} TL")
    print(f"Toplam gider  : {toplam['gider']:>12,.2f} TL")
    print(f"Net durum     : {net:>12,.2f} TL ({'KÂR' if net >= 0 else 'ZARAR'})")

    en_yuksek = en_yuksek_gider(kategoriler, toplam["gider"])
    if en_yuksek:
        kategori, tutar, pay = en_yuksek
        print("-" * 40)
        print("En yüksek gider kategorisi:")
        print(f"  {kategori}: {tutar:,.2f} TL (giderlerin %{pay:.1f}'i)")

    print("-" * 40)
    print("Kategori bazlı:")
    for (tur, kategori), tutar in sorted(kategoriler.items()):
        print(f"  [{tur:<5}] {kategori:<12} {tutar:>10,.2f} TL")

    if hatalar:
        print("-" * 40)
        print("Atlanan hatalı satırlar:")
        for hata in hatalar:
            print(f"  - {hata}")


def tutari_normallestir(metin):
    """'11.250,50' ve '12,50' gibi Türkçe yazımları '11250.50' / '12.50' biçimine çevirir."""
    metin = metin.strip()
    if "," in metin:
        metin = metin.replace(".", "").replace(",", ".")  # nokta binlik, virgül ondalık
    return metin


def islem_ekle(dosya_adi=DOSYA_ADI, satir=None):
    """Yeni işlemi doğrular ve yalnızca geçerliyse CSV'ye ekler."""
    if satir is None:
        print("\n--- Yeni İşlem Ekle ---")
        satir = {
            "tarih": input("Tarih (YYYY-AA-GG): ").strip(),
            "tur": input("Tür (gelir/gider): ").strip().lower(),
            "kategori": kategori_normallestir(input("Kategori: ")),
            "aciklama": input("Açıklama: ").strip(),
            "tutar": tutari_normallestir(input("Tutar (TL): ")),
        }

    # Doğrulama: hata varsa dosyaya hiçbir şey yazılmadan menüye dönülür
    try:
        if not satir["kategori"]:
            raise ValueError("Kategori boş bırakılamaz")
        satiri_dogrula(satir)
    except (ValueError, KeyError, TypeError) as hata:
        print(f"UYARI: İşlem eklenmedi. {hata}")
        return False

    # Yazma: dosya yoksa başlıkla oluştur, son satırda satır sonu yoksa ekle
    try:
        yeni_dosya = not os.path.exists(dosya_adi) or os.path.getsize(dosya_adi) == 0
        satir_sonu_eksik = False
        if not yeni_dosya:
            with open(dosya_adi, "rb") as f:
                f.seek(-1, os.SEEK_END)
                satir_sonu_eksik = f.read(1) not in (b"\n", b"\r")

        with open(dosya_adi, "a", newline="", encoding="utf-8") as f:
            if satir_sonu_eksik:
                f.write("\n")
            yazici = csv.DictWriter(f, fieldnames=BASLIKLAR, lineterminator="\n")
            if yeni_dosya:
                yazici.writeheader()
            yazici.writerow(satir)
    except PermissionError:
        print(f"Hata: '{dosya_adi}' dosyasına yazma izni yok.")
        return False
    except OSError as hata:
        print(f"Hata: Dosyaya yazılamadı ({hata}).")
        return False

    print("İşlem başarıyla eklendi.")
    return True


def raporu_goster():
    kayitlar, hatalar = verileri_oku(DOSYA_ADI)
    if kayitlar is None:
        return  # dosya okunamadı, mesaj zaten verildi
    rapor_yazdir(kayitlar, hatalar)


def menu():
    while True:
        print("\n===== MARKET GELİR-GİDER MENÜSÜ =====")
        print("1) Rapor göster")
        print("2) Yeni işlem ekle")
        print("3) Çıkış")
        secim = input("Seçiminiz (1-3): ").strip()

        if secim == "1":
            raporu_goster()
        elif secim == "2":
            islem_ekle()
        elif secim == "3":
            print("Görüşmek üzere!")
            break
        else:
            print("UYARI: Lütfen 1, 2 veya 3 girin.")


def main():
    from tkinter_app import run_app

    run_app()


if __name__ == "__main__":
    main()
