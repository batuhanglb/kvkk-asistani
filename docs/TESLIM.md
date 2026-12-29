# GitHub teslim kontrolü

## Yayımdan önce

- Proje kökünde `git status --short` ile değişiklikleri inceleyin. Sadece kaynak kodunu, bağımlılık listelerini, örnek ayarları ve paylaşılabilir verileri ekleyin. Yerel `.env` ve makineye özgü yolları eklemeyin.
- `python -m scripts.check_repo` ile Git dizinindeki zorunlu dosyaları, dışlama kurallarını, boyut sınırını ve bilinen anahtar biçimlerini kontrol edin. Bu denetim tüm sırları tespit edemez. Geçmişi de ayrıca inceleyin.
- `python -m pip check` ve `python -m pytest -q` çalıştırın. Tam entegrasyon testi için önce `python -m scripts.prepare` tamamlanmalıdır.
- `app/frontend/src` değiştiyse [arayüz kılavuzuna](../app/frontend/README.md) göre derleyin. `dist/` dosyalarını da değişikliklerle birlikte kaydedin.
- `report/archive/` eski deney notlarını içerir. Güncel sayısal çıktılar [benchmarks](../benchmarks/) altındadır. Nihai rapor ayrı teslim aşamasıdır.

## Yayımlama sırasında

1. GitHub'da boş bir **Public** depo oluşturun. GitHub'ın sunduğu HTTPS klon adresini alın. README'deki `<REPO_URL>` alanını bu adresle değiştirin.
2. `git remote -v` ile hedefi doğrulayın. Yerel değişiklikleri kaydedip doğrulanmış depoya gönderin. Depo bağlantısı içinde parola veya erişim anahtarı kullanmayın.
3. GitHub oturumu olmayan bir ortamda aşağıdaki komutu **gerçek adresle** çalıştırın. Klonun izin istemeden bitmesi gerekir.

```powershell
git -c credential.helper= clone <REPO_URL> kvkk-kontrol
cd kvkk-kontrol
```

## Son kontrol

[README](../README.md) adımlarını yeni klasörde, önceden hazırlanmış bir indeks olmadan uygulayın. Uygulamayı açın, örnek sorguyu deneyin ve numaralı atıfları kontrol edin. `git status --short` çıktısı boş olmalıdır. Değerlendiriciye herkese açık depo adresini verin.
