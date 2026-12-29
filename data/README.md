# Veri dizini

| Yol | İçerik | Git |
| --- | --- | --- |
| `manifest.json` | Kurulumun kullandığı 137 kaynak. Her satır grubu dosya adı, tür, başlık, tarih ve URL içerir. | Dahil |
| `queries.jsonl` | 12 ayar, 24 test sorusu ve hedef madde kimlikleri | Dahil |
| `catalog/` | Kaynak seçiminde kullanılan daha geniş tarama listeleri | Dahil |
| `raw/` | İndirilen HTML ve PDF dosyaları | Yerel |
| `chunks.jsonl`, `index/` | Ayrıştırılan parçalar, BM25, FAISS ve vektör önbelleği | Yerel |
| `other.json`, `indexed.json` | Ek kaynaklar ve son dizine giren belgeler | Yerel |
| `pool.json`, `qrels.tsv` | Kör puanlama havuzu ve değerlendiricinin puanları | Yerel |

Kurulum yalnızca `manifest.json` bağlantılarını indirir. Kaynaklar resmî sitelerdedir. Bir URL taşınırsa ilgili dosyayı doğrulayarak `raw/` içine listedeki adıyla koyun ve hazırlığı tekrarlayın. Yeni indeks oluşturmadan önce yerel puanları yedekleyin. Belge içeriği değiştiğinde parça kimlikleri yeniden kontrol edilmelidir.

Deney soruları yapay zekâ desteğiyle hazırlanmıştır. Hedef madde alanları otomatik deneye aittir. İnsan puanları ayrıca kaydedilir. Ham belgeleri veya kişisel verileri Git'e eklemeyin.
