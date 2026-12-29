import json

from .catalog import catalog, fetch, listing


def extras():
    rows = [
        [
            "law.pdf",
            "kanun",
            "6698 sayılı Kişisel Verilerin Korunması Kanunu",
            "07.04.2016",
            "https://ceyhansolsahil.gov.tr/wp-content/uploads/2025/08/1.5.6698.pdf",
        ],
        [
            "posta.html",
            "ilke",
            "İşverenler tarafından kurumsal e-posta ve iletişim kanallarının denetlenmesi • 16/09/2026 • 2026/2035",
            "",
            "https://www.kvkk.gov.tr/Icerik/9044/isverenler-tarafindan-calisanlara-tahsis-edilen-kurumsal-e-posta-hesaplari-basta-olmak-uzere-isin-yurutulmesi-amaciyla-kullanilan-iletisim-kanallarinin-denetlenmesinde-uyulmasi-gereken-usul-ve-esaslar-hakkinda-kurulun-16-09-2026-tarihli-ve-2026-2035-sayili-ilke-karari-hk",
        ],
        [
            "mesai.html",
            "ilke",
            "Mesai takibi amacıyla biyometrik veri işlenmesi hakkında görüş talepleri • 29/04/2026 • 2026/921",
            "",
            "https://www.kvkk.gov.tr/Icerik/8912/29-04-2026-tarihli-ve-2026-921-sayili-mesai-takibi-amaciyla-biyometrik-veri-islenmesi-hakkinda-ilke-karari-na-iliskin-gorus-talepleri-hakkinda-kamuoyu-duyurusu",
        ],
        [
            "imha.html",
            "yonetmelik",
            "Kişisel Verilerin Silinmesi, Yok Edilmesi veya Anonim Hale Getirilmesi Hakkında Yönetmelik",
            "28.10.2017",
            "https://www.kvkk.gov.tr/Icerik/5441/KISISEL-VERILERIN-SILINMESI-YOK-EDILMESI-VEYA-ANONIM-HALE-GETIRILMESI-HAKKINDA-YONETMELIK",
        ],
    ]
    rows += (
        list(listing(5257, "yonetmelikler", 1, "yonetmelik"))[2:3]
        + list(listing(5258, "tebligler", 1, "teblig"))[:2]
    )
    fetch(catalog("ek", rows))
    fetch(json.load(open("data/catalog/ilke.json", encoding="utf8"))[8:])
    seen = set()
    new = []
    for row in listing(5406, "kurul-karar-ozetleri", 20, "karar"):
        if row[-1] not in seen:
            seen.add(row[-1])
            if int(row[0][5:8]) >= 110:
                new.append(row)
        if len(seen) >= 114:
            break
    fetch(catalog("ekkarar", new))


if __name__ == "__main__":
    extras()
