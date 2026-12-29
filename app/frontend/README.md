# KVKK Asistanı arayüzü

Streamlit 1.65 uygulamayı yerel olarak sunar. Python tarafındaki app/interface.py mevcut Pipeline, Ollama ve puanlama havuzu üzerinden ekran verilerini hazırlar. Arama tetikleyicisi metinleri getirir. Yanıt tetikleyicisi aynı soru kimliğine ait sunucu tarafındaki parçaları kullanır. Yeni bir HTTP servisi, bulut hesabı veya veritabanı gerekmez.

## Çalıştırma

Masaüstünde BASLAT.cmd uygulamayı, scripts/windows/ETIKETLE.cmd puanlamayı açar. Ctrl + K yeni arama oluşturur. / tuşu aramaya odaklanır. Enter aramayı başlatır, Shift + Enter yeni satıra geçer. Kaynak numaraları ilgili metni açar. Kaydedilenler ve henüz gönderilmemiş metinler yalnızca sekme belleğindedir.

Derlenmiş dosyalar dist altında sürümlenir. Kaynak kodu değiştirmek için app/frontend içinde aşağıdaki komutları kullanın.

```powershell
npm.cmd ci
npm.cmd test
npm.cmd run build
```

Derlemeden sonra uygulamayı yeniden başlatın. Kaynak ve etiket dosyaları proje kökündeki Python testlerinden bağımsız olarak saklanır.

## Tasarım sistemi

- Inter Variable yazı tipi Latin ve Türkçe karakterlerle yereldir. Gövde 14–16 px, ikincil bilgi 12–13 px, sayfa başlıkları 24–39 px arasındadır.
- design.css dosyasındaki değişkenler metin, zemin, sınır, eylem ve hata renklerini tanımlar. Ana renk #3156D6, gövde #181D2A, yan menü #F8F9FC olarak seçildi.
- Tailwind CSS 4 yardımcı sınıfları ile ortak CSS kuralları kullanılır. ui.tsx içindeki Button bileşeni shadcn/ui kalıbını Radix Slot ve CVA ile uygular. Etkileşimler Motion ve CSS kullanır. Hareket azaltma tercihine uyulur.
- Daraltılabilir sol menü 900 px altında çekmece olur. Yöntem karşılaştırması 720 px altında tek sütuna iner. Geniş veri tabloları kendi kapsayıcılarında kaydırılır.
- index.tsx gezinme ve olay akışını, Search.tsx arama ile kaynakları, Pages.tsx diğer ekranları, Art.tsx özgün vektör çizimini, ui.tsx ortak kontrolleri içerir.
- Lucide ikonları, fontlar, JavaScript ve stiller yerel pakette bulunur. Lisanslar dist/LICENSES.txt içindedir. Kullanıcı girdisi ve model çıktıları HTML olarak çalıştırılmaz.
