import { ArrowLeft, ArrowRight, Download, Play } from "lucide-react";
import { Button } from "./ui";
import { format, type Report } from "./types";
import { Portico } from "./Art";

export function Intervals({
  rows,
  save,
}: {
  rows: Record<string, string>[];
  save: () => void;
}) {
  const max = Math.max(
    0.05,
    ...rows.flatMap((r) => [Math.abs(+r.lower), Math.abs(+r.upper)]),
  );
  const pct = (n: number) => (50 * n) / max + "%";
  const signed = (n: number) => (n > 0 ? "+" : "") + format(n, 3);
  return (
    <section className="intervals">
      <div className="title-line">
        <h3>NDCG@10 farkları</h3>
        <Button variant="outline" size="sm" onClick={save}>
          <Download />
          Farkları indir
        </Button>
      </div>
      <p className="muted">
        Nokta ortalama farkı, çizgi %95 güven aralığını gösterir. Dikey çizginin
        sağındaki değerler ilk yöntem lehinedir. Her karşılaştırma aynı 24 soru
        üzerinde 5.000 eşleştirilmiş bootstrap örneğine dayanır.
      </p>
      {rows.map((r) => (
        <div className="interval" key={r.A + r.B}>
          <span>{(r.A + " − " + r.B).replaceAll("0.", "0,")}</span>
          <div aria-hidden="true">
            <i
              style={{
                left: pct(max + +r.lower),
                width: pct(+r.upper - +r.lower),
              }}
            />
            <b style={{ left: pct(max + +r.delta) }} />
          </div>
          <strong>
            {signed(+r.delta)}{" "}
            <small>
              [{format(+r.lower, 3)}, {format(+r.upper, 3)}]
            </small>
          </strong>
        </div>
      ))}
    </section>
  );
}

const steps = [
  [
    "KVKK Asistanı",
    "Günlük dilde sorulan bir soruyla ilgili kanun maddesini, rehberi veya Kurul kararını nasıl bulabiliriz?",
  ],
  [
    "Aynı soru, üç arama yöntemi",
    "“Patronum maillerimi okuyabilir mi?” sorusunu deneyin. BM25 ortak kelime köklerini, E5 ise anlam benzerliğini kullanır. RRF iki sonuç listesini sıralarına göre birleştirir.",
  ],
  [
    "Kanun maddesi ve uygulama örnekleri",
    "“İlgili kişinin hakları nelerdir?” sorusuyla dengeli aramayı çalıştırın. İlk sonucu açın. Ardından gelen rehber veya kararla kanun maddesinin hangi açıdan birbirini tamamladığını inceleyin.",
  ],
  [
    "Yanıtın dayanağı",
    "“İşverenim kurumsal e-postalarımı okuyabilir mi?” sorusunu sorun. Yerel Qwen modeli ilk beş metinden yanıt üretir. Numaralı atıflardan birine tıklayın ve iddiayı kaynak metinle karşılaştırın.",
  ],
  [
    "Sıralama kalitesi ve bekleme süresi",
    "12 soruyla ağırlık seçtik. Kalan 24 soruda önceden belirlenen maddeyi ilk 10 sonuçta aradık. Ortak kökü olmayan soruları filtreleyin ve yeniden sıralamanın etkisini inceleyin.",
  ],
  [
    "Deneyin sınırları",
    "Dengeli yöntem kanuna beş sıra ayırıyor. Tek hedefli ölçüm, aynı soruyu yanıtlayan başka belgeleri ödüllendirmiyor. Genel yararlılık için bağımsız insan puanlarına ihtiyaç var.",
  ],
] as const;
export function Tour({
  step,
  setStep,
  start,
  report,
  count,
  n,
}: {
  step: number;
  setStep: (n: number) => void;
  start: (step: number) => void;
  report?: Report;
  count: number;
  n: number;
}) {
  const [title, body] = steps[step];
  const rows = report?.rows.filter((r) =>
    ["Ağırlıklı + CE", "Dengeli", "Dengeli + CE"].includes(r["Yöntem"]),
  );
  return (
    <section className="tour wide">
      <div className="tour-head">
        Proje 4.1{" "}
        <span>
          {step + 1} / {steps.length}
        </span>
      </div>
      <div className="tour-body" key={step}>
        <div className={step === 0 ? "tour-cover" : ""}>
          <div>
            <h1>{title}</h1>
            <p>{body}</p>
          </div>
          {step === 0 && <Portico />}
        </div>
        {step === 0 && (
          <p className="muted">
            {format(n)} resmî belge ve {format(count)} metin parçası üzerinde
            hibrit arama ve kaynaklı yanıt üretimi
          </p>
        )}
        {step === 1 && (
          <div className="equation">
            RRF(d) = ∑ 1 / (60 + sıraᵢ(d))
            <small>
              Her liste yalnızca içerdiği metinlere puan verir. FAISS, birim
              uzunluktaki E5 vektörlerini iç çarpımla karşılaştırır.
            </small>
          </div>
        )}
        {step === 2 && (
          <div className="equation">
            Puan = 0,30 × BM25 + 0,70 × E5
            <small>
              Her puanı kendi aday listesinde 0 ile 1 arasına ölçekliyoruz.
              Cross-Encoder iki gruptan en fazla 20’şer adayı yeniden sıralıyor.
              Sonuçlar kanun maddesiyle başlayarak dönüşümlü geliyor.
            </small>
          </div>
        )}
        {step === 3 && (
          <p className="muted">
            Bir atıf numarasının geçerli olması, kaynağın iddiayı desteklediğini
            tek başına göstermez.
          </p>
        )}
        {step === 4 && rows?.length ? (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Yöntem</th>
                  <th>NDCG@10</th>
                  <th>İsabet</th>
                  <th>Süre</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r["Yöntem"]}>
                    <th>{r["Yöntem"]}</th>
                    <td>{format(+r["NDCG@10"], 3)}</td>
                    <td>{Math.round(+r["Recall@10"] * 24)}/24</td>
                    <td>{format(+r.ms)} ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
        {step === 5 && (
          <p className="muted">
            Kapanış denemesi için “Kira artış oranı ne kadar?” sorusunu
            kullanın. Bu örnekte uygulama “kira artış” ifadesini bir kuralla
            tanıyıp model çağrısını atlar.
          </p>
        )}
        {step > 0 && (
          <Button onClick={() => start(step)}>
            <Play />
            {
              [
                "",
                "Yöntemleri karşılaştır",
                "Dengeli aramayı çalıştır",
                "Kaynaklı yanıtı göster",
                "Deneyi aç",
                "Kapsam dışı soruyu dene",
              ][step]
            }
          </Button>
        )}
      </div>
      <div className="tour-nav">
        <Button
          variant="ghost"
          disabled={!step}
          onClick={() => setStep(step - 1)}
        >
          <ArrowLeft />
          Önceki
        </Button>
        <Button
          variant={step ? "outline" : "primary"}
          onClick={() => setStep((step + 1) % steps.length)}
        >
          {step === 0 ? "Sunuma başla" : step === 5 ? "Başa dön" : "Sonraki"}
          <ArrowRight />
        </Button>
      </div>
    </section>
  );
}
