# KVKK Asistanı | Teslim notları

Bu klasördeki PDF, iki ayrı arama deneyini, web uygulamasını ve kontrol sonuçlarını anlatır. Gerçek bir kişi hakkında karar vermeden önce güncel resmî metne başvurun.

| Aşama | Çıktı | Kontrol |
|---|---|---|
| 0. Kurulum | Yerel Python ortamı, parametreler, model yükleyici | pip check |
| 1. Veri | 137 kaynak, 1.978 parça, 111 ayrı Kurul karar özeti | 33 madde ve üç geçici madde kontrol edildi |
| 2. BM25 | Türkçe Snowball ve isteğe bağlı beş karakterlik ön ek | Açık rıza rehberi ilk üçte |
| 3. Dense | E5 ve FAISS IndexFlatIP | Yeniden yüklemede aynı ilk beş kimlik |
| 4. Hibrit | RRF, ağırlıklı birleştirme, Cross-Encoder | Paralel erişim ve elle hesaplanan RRF |
| 5. Yanıt | Yerel Qwen ve numaralı kaynaklar | Dokuz atıflı yanıt, bir kapsam dışı soru |
| 6. Arayüz | Streamlit arama, karşılaştırma ve deney sekmeleri | Gerçek tarayıcıda arama ve yanıt testi |
| 7. Deney | 36 soru, 926 aday çifti | 12 ayar ve 24 test sorusu, 5.000 bootstrap tekrarı |

Ana tabloda ağırlıklı birleştirme ve yeniden sıralama ortalama 0,284 NDCG@10 üretti. Hedef maddenin ilk on sonuçta olduğu soru sayısı 8/24 oldu. Sadece kanunun tarandığı ek deneyde aynı yöntem ailesi 20/24 isabet ve 0,735 NDCG@10 elde etti. İki deneyde arama alanı ve ayar kümesinden seçilen ağırlık farklıdır.

İnsan değerlendirmesi yapılmadı. Hedef madde ölçümünde ilgili rehber veya diğer düzenlemeler kredi kazanmaz. Karşılaştırmalar başka sorulara genellenemez. PDF’deki testler bu bilgisayardaki kurulumda yürütüldü. Ayrıntılı kurulum ve kullanım bilgileri ana klasördeki README.md dosyasındadır.
