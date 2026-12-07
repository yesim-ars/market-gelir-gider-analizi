# Market Gelir-Gider Takip Sistemi

Bu proje, marketin günlük gelir ve gider kayıtlarını `veriler.csv` dosyasından okur, hatalı kayıtları ayıklar ve Tkinter masaüstü arayüzünden yeni kayıt eklemeye olanak tanır.

## Özellikler
- **Hata Ayıklama ve Veri Doğrulama (`try/except`):** CSV dosyasındaki tarih formatını, işlem türünü (`gelir`/`gider`) ve sayısal tutarları kontrol eder; bozuk veya negatif değerli satırları atlayarak nedenini kullanıcıya bildirir.
- **Kategori Birleştirme:** Büyük/küçük harf farkından kaynaklanan yazım farklılıklarını (`satış` / `Satış` gibi) tek bir standartta birleştirir.
- **Gelir-Gider ve En Yüksek Gider Analizi:** Toplam geliri, toplam gideri, net kâr/zarar durumunu, kategori bazlı toplamları ve en yüksek gider kalemini (toplam gider içindeki yüzdesiyle birlikte) hesaplar.
- **Yeni Kayıt Ekleme:** Menü üzerinden girilen yeni işlemleri doğrulayarak `veriler.csv` dosyasına kalıcı olarak ekler.

## Nasıl Çalıştırılır?
1. Bilgisayarınızda Python'ın yüklü olduğundan emin olun.
2. `gelir_gider.py`, `tkinter_app.py` ve `veriler.csv` dosyalarının aynı klasörde bulunduğunu kontrol edin.
3. Proje klasöründe şu komutu çalıştırın:
   ```bash
   python gelir_gider.py
   ```

Uygulama; ana sayfa, finansal rapor, işlem ekleme ve işlemler ekranlarını Tkinter ile açar. İşlem girişinde tarih, tür, kategori ve tutar alanları mevcut doğrulama kurallarını kullanır. Rapor, var olan kayıt okuma ve kategori/toplam analizlerini kullanır.
## Yapay Zeka Kullanımı
Projenin fikir ve modüler yapı planlamasından kodun yazımına,hata yakalama kurgularının oluşturulmasına ve kategori normalizasyonu gibi iyileştirmelere kadar tüm geliştirme sürecinde Claude yapay zeka aracından destek aldım.
