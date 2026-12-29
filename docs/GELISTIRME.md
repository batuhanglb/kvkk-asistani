# KVKK Asistanı geliştirme kılavuzu

## Yerel servisler

BASLAT.cmd ana uygulamayı 8514, scripts/windows/ETIKETLE.cmd kör puanlamayı 8515 portunda çalıştırır. İkisi de 127.0.0.1 ile sınırlıdır. Yerel Ollama portu 11439'dur. Kaynak metni, özel sorguları veya gerçek puanları sürüm kontrolüne eklemeyin. Kod değişikliğinden sonra Streamlit sürecini yeniden başlatın.

## Arama API’si

```python
from hybridrag.pipeline import Pipeline

engine = Pipeline()
hits, timings = engine.retrieve(
    "İlgili kişinin hakları nelerdir?", k=10, mode="balanced", rerank=True, hints=False
)
for hit in hits:
    chunk = engine.docs[hit.chunk_id]
    print(hit.rank, chunk.doc_type, chunk.ref_no, chunk.source_url)
print(timings)
```

Aynı işlem içinde Pipeline örneğini tekrar kullanın. search(query, k, **options) yalnızca sıralı SearchResult listesini döndürür. retrieve ayrıca milisaniye ölçümlerini verir. Sorgu 1–600 karakter olmalı ve en az bir harf veya rakam içermelidir. k üst sınırı normal aramada 50, yeniden sıralamada ve dengeli aramada 20’dir.

- bm25 Türkçe kökleri BM25Okapi ile eşleştirir. k1 ve b config.yaml içindedir.
- dense FAISS IndexFlatIP üzerinde normalize E5 vektörlerini karşılaştırır.
- rrf ve weighted iki aday listesini paralel üretir. weighted için alpha yoğun arama payıdır. Her listede min–maks dönüşümü yapılır. Eşit puanlı liste 1, listede bulunmayan aday 0 katkı verir.
- balanced kanun alt dizinini ve tüm dizini ayrı arar. İki aramada da balanced_alpha kullanılır. Kanun dışındaki adaylar tüm dizin sıralamasından gelir. İsteğe bağlı Cross-Encoder sonrasında grup içi sıralama korunur. Sonuçlar kanundan başlayarak dönüşümlü verilir. Bir grup biterse diğeri devam eder. Görünen puan 1/sıradır. Bu yöntem yalnızca tüm kaynaklar görünümünde seçilebilir.
- hints sözlük genişletmesini açar. Deneylerde kapalıdır. Yanıt üretimi için hybridrag.generate.answer özgün soruyu ve seçilen Chunk listesini alır. Atıf numaralarının varlığı metnin doğruluğunu garanti etmez.

## Kaynak ve model yönetimi

Komutları proje kökünden, etkin Python ortamıyla çalıştırın. Kurulumu adım adım izlemek için aşağıdaki modülleri sırayla çalıştırabilirsiniz.

```powershell
python -m scripts.restore
python -m scripts.models_setup
python -m hybridrag.index
```

İndirme için kaynak liste `data/manifest.json` dosyasıdır. İndeksleyici her çalıştırmada kullandığı belge listesini yerel `data/indexed.json` dosyasına yazar. Yeni bir dizin oluşturmak paylaşılan listeyi değiştirmez.

Resmî Kurum bağlantıları içeren bir CSV dosyasından en fazla 15 ek karar almak için `python -m scripts.restore kararlar.csv 15` komutunu kullanın. Bu komut yerel `data/other.json` listesini günceller. Ardından yeniden indeksleyin ve deneyleri tekrarlayın. `scripts.sources`, `scripts.catalog` ve `scripts.extra` kaynak listelerini hazırlamak içindir. Bunlar ilk kurulumda çağrılmaz.

Yeniden indeksleme öncesinde açık uygulamayı kapatın ve varsa insan puanlarını yedekleyin. Ham metinlerin içeriği değiştiyse eski puanları yeni parça kimlikleriyle eşleştirmeden kullanmayın. Yapılandırma dosyası `config.yaml`, model sürümleri ve doğrulama değerleri `scripts/models.lock.json` içindedir.

## Deneylerin yeniden çalıştırılması

```powershell
$p = ".\.venv\Scripts\python.exe"
& $p -m eval.check
& $p -m eval.run_eval
& $p -m eval.run_eval --law
& $p -m eval.run_eval --reuse
& $p -m eval.run_eval --human
```

Temel adaylar eval.pool, dengeli adaylar eval.balanced içinde hesaplanır. Tam çalıştırma ikisini de çağırır. --reuse kayıtlı sıralamalardan ölçüleri yeniden üretir. Model, dizin, sorgu veya ayarlar değiştiyse tam çalıştırmayı kullanın. Ayrı kanun deneyini de güncelleyin. Kör puanlama sürerken havuzu değiştirmeyin.

eval.scoring içinde P@10 paydası 10, AP@10 paydası tüm ilgili adayların sayısıdır. AP için ilk 10 içindeki her isabet sırasındaki kesinlik toplanır. Tek hedefin sadece ilk isabeti geçerlidir. İnsan puanlarında 1 ve 2 ilgili kabul edilir. NDCG 0, 1, 2 puanlarını dereceli kullanır. Macro-F1 her sorunun F1 ortalamasıdır. Micro-F1 bütün sorgulardaki isabetler üzerinden hesaplanır. Bunlar ilk on konum için erişim ölçüleridir. Eşleştirilmiş bootstrap aynı sorgudaki iki puanın farklarını yeniden örnekler. p50 ve p95 arama gecikmesi yüzdelikleridir. LLM üretim süresi bu ölçülerin dışındadır.

data/qrels.tsv her satırda soru kimliği, parça kimliği ve tek bir puanı sekmeyle ayırır. Yeniden puanlama aynı çifti günceller. Dosyayı tek bir puanlama sunucusuyla kullanın. Havuz eksikse, aynı kayıt iki kez bulunuyorsa veya bir soru için olumlu kaynak yoksa insan deneyi başlamaz. Gerektiğinde değerlendiren kişi havuz dışından bir kaynağı elle inceleyebilir. Uygun kaynak yoksa puan uydurmayın. Soruyu ve veri kapsamını ayrıca inceleyin.

## Yanıt denetimi

Ana uygulama ve yerel model çalışırken `python -m eval.rag` örnek yanıtlar üretir. Ardından `python -m eval.audit` atıf numaralarını kontrol eder. Çıktılar `results/` altında yerel kalır. Atıf biçimi kontrolü, içeriğin uzman tarafından doğrulandığı anlamına gelmez.

## Geliştirme kontrolleri

```powershell
$p = ".\.venv\Scripts\python.exe"
& $p -m pip install ruff
& $p -m ruff check .
& $p -m ruff format --check .
& $p -m pytest -q
Push-Location app/frontend
npm.cmd ci
npm.cmd run build
Pop-Location
```

React bileşenleri app/frontend/src altındadır. Evidence.tsx, canlı sunumu ve güven aralıklarını içerir. app/interface.py sunucu doğrulaması, deney verileri ve puanlama işlemlerini yönetir. Sahte puanlar yalnızca testlere ait geçici dizinlerde kullanılabilir. Otomatik testte gerçek qrels.tsv dosyasına yazmayın.
