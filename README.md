# KVKK Asistanı

**Proje 4.1 · Hibrit arama ve RAG entegrasyonu**

Görev Dağılımı

KVKK Asistanı, Türkçe bir soruyla ilgili kanun maddelerini, Kurul kararlarını ve rehberleri bulur. BM25 ile kelime eşleşmesini, E5 ve FAISS ile anlam benzerliğini birlikte kullanır. Yerel Qwen modeli, bulunan metinlere numaralı atıflar veren bir yanıt hazırlar.

## Ön koşullar

| Bileşen | Gereksinim |
| --- | --- |
| İşletim sistemi | Tam kurulum için Windows 10/11 x64 ve Visual C++ 2015–2022 x64 çalışma zamanı |
| Python | 64 bit Python 3.10 veya 3.11. Test edilen sürüm 3.10.11. Windows Python Launcher (`py`) önerilir. |
| Araçlar | Git, PowerShell ve `curl.exe` 7.71 veya üzeri |
| Depolama ve ağ | Kurulum için yaklaşık 15 GB boş alan ve internet. İndirme ve indeksleme zaman alabilir. |

GPU isteğe bağlıdır. Python paketleri CPU sürümlü PyTorch kullanır. React arayüzünün derlenmiş dosyaları depodadır. Normal çalıştırma için Node.js, ayrı bir Ollama kurulumu veya API anahtarı gerekmez.

## Kurulum

### 1. Depoyu klonlayın

Komutların tamamını PowerShell ile çalıştırın.

```powershell
git clone https://github.com/batuhanglb/kvkk-asistani.git kvkk-asistani
cd kvkk-asistani
```

**Tek tıkla kurulum için** `.\KUR.cmd` dosyasını çalıştırabilirsiniz. Bu komut sanal ortamı oluşturur, bağımlılıkları yükler, verileri ve modelleri hazırlar, indeksleri kurar ve testleri çalıştırır. Tamamlandığında `.\BASLAT.cmd` ile uygulamayı açın. Elle kurulum için aşağıdaki adımları izleyin.

### 2. Sanal ortamı oluşturun

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

Python 3.11 kullanıyorsanız ilk komutta `-3.11` yazın. PowerShell etkinleştirme betiğine izin vermiyorsa sistem politikasını değiştirmeden sonraki komutlarda `python` yerine `.\.venv\Scripts\python.exe` kullanabilirsiniz.

### 3. Bağımlılıkları yükleyin

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

PyTorch CPU paket adresi `requirements.txt` içindedir. Son komutun `No broken requirements found.` yazması beklenir.

### 4. İsteğe bağlı ortam ayarları

Varsayılan ayarlarla bu adımı atlayabilirsiniz. Portları, model cihazını veya tarayıcının otomatik açılmasını değiştirecekseniz örnek dosyayı bir kez kopyalayın.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

| Değişken | Varsayılan | İşlev |
| --- | --- | --- |
| `KVKK_WEB_PORT` | `8514` | Uygulama portu |
| `KVKK_OLLAMA_PORT` | `11439` | Yerel model portu |
| `KVKK_OPEN_BROWSER` | `1` | Otomatik tarayıcı açılışını kapatmak için `0` |
| `KVKK_LLM_DEVICE` | `auto` | Yanıt üretimini işlemciyle sınırlamak için `cpu` |

Kabuk değişkenleri `.env` değerlerine göre önceliklidir. Portlar birbirinden ve puanlama portu 8515'ten farklı olmalıdır. Kişisel ayarlar Git'e eklenmez.

## Veri ve model hazırlığı

```powershell
python -m scripts.prepare
python -m pytest -q
```

Hazırlık komutu sırayla şu işlemleri yapar.

1. `scripts.restore`, [kaynak listesindeki](data/manifest.json) 137 belgeyi KVKK, Resmî Gazete ve listedeki diğer resmî siteden `data/raw/` altına indirir.
2. `scripts.models_setup`, Hugging Face üzerinden [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) ve [mMiniLM](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1) dosyalarını indirir. [Ollama](https://github.com/ollama/ollama/releases/tag/v0.40.26) ve [Qwen 3.5 4B](https://ollama.com/library/qwen3.5:4b) dosyalarını da `models/` altında hazırlar. Sürümler ve doğrulama değerleri [model kilit dosyasındadır](scripts/models.lock.json).
3. `hybridrag.index`, belgeleri parçalar. `data/chunks.jsonl` ve `data/index/` altında arama dosyalarını oluşturur.

Kurulum kesilirse aynı komutu tekrar çalıştırın. Mevcut belgeler ve doğrulamadan geçen model dosyaları yeniden kullanılır. Yalnızca arama için `python -m scripts.prepare --search-only` çalıştırabilir, arayüzde **Kaynaklı yanıt üret** seçimini kapatabilirsiniz. Tam RAG demosu için seçeneksiz kurulum gerekir.

## Çalıştırma

```powershell
python start.py
```

Tarayıcıda [127.0.0.1:8514](http://127.0.0.1:8514) açılır. İlk aramada modellerin yüklenmesini bekleyin. Uygulamayı kapatmak için terminalde **Ctrl+C** kullanın. Sonraki açılışlarda proje kökündeki `BASLAT.cmd` yeterlidir.

**Hızlı doğrulama**

1. **Arama** sayfasında **Tüm kaynaklar** ve **Dengeli** seçeneklerini seçin. “İlgili kişinin hakları nelerdir?” sorusunu arayın.
2. Sonuçlar arasında 6698 sayılı Kanun'un 11. maddesini kontrol edin. Yanıt üretimi açıksa numaralı atıflardan kaynak metni açın.
3. **Karşılaştır** bölümünde BM25, Dense ve RRF sıralamalarını inceleyin. **Canlı sunum** menüsü altı adımlık uygulamalı demoyu başlatır.

Uygulama yerelde çalışır. Yanıtlar eğitim amaçlıdır. Örneklerde gerçek kişisel veri kullanmayın.

## Proje yapısı

```text
kvkk-asistani/
├── README.md                Kurulum ve çalıştırma
├── requirements.txt         Python bağımlılıkları
├── pyproject.toml           Pytest ve Ruff ayarları
├── .gitignore               Yerel ve özel dosya kuralları
├── .env.example             İsteğe bağlı bağlantı ayarları
├── config.yaml              Arama ve model parametreleri
├── start.py                 Ana giriş noktası
├── KUR.cmd / BASLAT.cmd     Windows kısayolları
├── .streamlit/              Yerel web sunucusu ayarları
├── app/                     Streamlit uygulaması ve React arayüzü
│   └── frontend/            src, derlenmiş dist ve Node bağımlılık listesi
├── hybridrag/               BM25, E5, FAISS, birleştirme ve yanıt üretimi
├── scripts/                 Veri indirme, model hazırlığı ve depo denetimi
│   └── windows/             Deney, puanlama ve indeksleme kısayolları
├── data/                    Kaynak listesi, kataloglar ve test soruları
├── eval/                    Deneyler, metrikler ve kör puanlama
├── benchmarks/              Paylaşılan deney tabloları ve grafikler
├── results/                 Yerel deney çıktıları
├── tests/                   Birim ve entegrasyon testleri
├── docs/                    Geliştirme ve teslim kılavuzları
└── report/                  Önceki rapor notları ve arşiv
```

Kurulumda oluşan `.venv/`, `models/`, `data/raw/`, `data/index/` ve yerel çalışma dosyaları depoya girmez. [Veri düzeni](data/README.md) her dosyanın rolünü açıklar.

## Deneyleri çalıştırma

**Deney sonuçları** sayfası ilk çalıştırmada [paylaşılan ölçümleri](benchmarks/) gösterir. Yerelde deney çalıştırıldığında aynı kapsamdaki yeni sonuçları [results/](results/README.md) altından okur.

| Komut | İşlev |
| --- | --- |
| `python -m eval.check` | Ortak kökü olmayan soruların hedef maddelerini kontrol eder. |
| `python -m eval.run_eval` | Tüm kaynaklarda arama deneyini çalıştırır ve puanlama havuzunu hazırlar. |
| `python -m eval.run_eval --law` | Kanun alt kümesinde ek deneyi yürütür. |
| `python -m eval.run_eval --reuse` | Yerelde tamamlanmış deneyi kayıtlı sıralamalardan yeniden hesaplar. |
| `.\scripts\windows\ETIKETLE.cmd` | Ana deneyden sonra [kör puanlamayı](http://127.0.0.1:8515) açar. |
| `python -m eval.run_eval --human` | Bağımsız puanlama tamamlandığında insan değerlendirmesini hesaplar. |

Otomatik deney, her soruda önceden seçilen bir kanun maddesinin sırasını ölçer. Değerlendirici puanları ayrıca tutulur. Grafiklerdeki süreler bilgisayara göre değişebilir.

## Sorun giderme

- **Python bulunamıyor** — `py -0p` ile kurulu sürümleri kontrol edin. 3.10 veya 3.11 x64 kullanın.
- **Belge indirilemedi** — `python -m scripts.restore` ile eksik dosyaları tekrar deneyin. Adres taşınmışsa [kaynak listesini](data/manifest.json) kontrol edin. Eksikler giderildikten sonra `python -m scripts.prepare` komutunu çalıştırın.
- **CUDA başlatılamıyor** — Uygulama model sunucusundan hızlandırıcı hatası alırsa CPU ile bir kez daha dener. Gerekirse `.env` içinde `KVKK_LLM_DEVICE=cpu` seçip uygulamayı yeniden başlatın. İşlemcide yanıt üretimi daha uzun sürebilir.
- **Model yanıt vermiyor** — Tam kurulum yaptığınızı ve model portunun boş olduğunu doğrulayın. Uygulamayı `python start.py` ile başlatın. Yerel günlük `work/ollama.log` içindedir.
- **İndeks eksik veya eski** — Veri ve modeller hazırsa `python -m hybridrag.index` çalıştırın.

[Geliştirme kılavuzu](docs/GELISTIRME.md) · [Arayüz kaynakları](app/frontend/README.md) · [GitHub teslim kontrolü](docs/TESLIM.md)
