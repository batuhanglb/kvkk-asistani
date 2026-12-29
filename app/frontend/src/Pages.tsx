import { useEffect, useState } from "react";
import {
  ArrowRight,
  Bookmark,
  BookOpen,
  ChartNoAxesColumn,
  ChartColumn,
  Check,
  ChevronDown,
  Download,
  ExternalLink,
  FileSearch,
  FolderSearch,
  Info,
  LibraryBig,
  ListFilter,
  Scale,
  Search,
  SlidersHorizontal,
  SquareArrowOutUpRight,
  Table2,
} from "lucide-react";
import { motion } from "motion/react";
import { Button, IconBtn, Busy, Notice, Empty } from "./ui";
import {
  type Result,
  type Report,
  type Entry,
  type Saving,
  type LabelData,
  type Send,
  format,
  kinds,
  docTitle,
  duration,
  tr,
  safe,
} from "./types";

export function Heading({ title, sub }: { title: string; sub: string }) {
  return (
    <div className="heading">
      <h1>{title}</h1>
      <p>{sub}</p>
    </div>
  );
}
export function Compare({
  query,
  setQuery,
  run,
  busy,
  groups,
  error,
  submitted,
}: {
  query: string;
  setQuery: (v: string) => void;
  run: () => void;
  busy: boolean;
  groups?: Result[];
  error?: string;
  submitted: string;
}) {
  return (
    <section className="wide">
      <Heading
        title="Yöntemleri karşılaştır"
        sub="Aynı sorunun kelime, anlam ve hibrit aramada hangi kaynakları getirdiğini inceleyin."
      />
      <form
        className="search-bar"
        onSubmit={(e) => {
          e.preventDefault();
          run();
        }}
      >
        <Search />
        <input
          aria-label="Karşılaştırma sorusu"
          maxLength={600}
          placeholder="Karşılaştırmak istediğiniz soruyu yazın"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <Button disabled={busy} type="submit">
          Karşılaştır
          <ArrowRight />
        </Button>
      </form>
      <p className="footnote">
        <Info />
        Terim ekleme ve yeniden sıralama kapalıdır. Skorlar her yöntemin kendi
        ölçeğindedir.
      </p>
      {busy ? (
        <Busy>Üç arama yöntemi çalışıyor…</Busy>
      ) : error ? (
        <Notice text={error} retry={run} />
      ) : groups ? (
        <>
          <h3 className="comparison-query">{submitted}</h3>
          <div className="columns">
            {groups.map(({ hits, ms }, i) => (
              <div className="comparison" key={i}>
                <div className="comparison-label">
                  <div>
                    <h3>{["BM25", "Dense", "Hibrit · RRF"][i]}</h3>
                    <span>
                      {
                        [
                          "Kelime eşleşmesi",
                          "Anlamsal benzerlik",
                          "Birleştirilmiş sıralama",
                        ][i]
                      }
                    </span>
                  </div>
                  <small>{duration(ms.Arama)}</small>
                </div>
                {!hits.length && (
                  <p className="muted py-6">Eşleşme bulunamadı.</p>
                )}
                {hits.map((h) => (
                  <details key={h.chunk_id}>
                    <summary>
                      <div className="flex items-center gap-2">
                        <b className="rank">{h.rank}</b>
                        <small>{format(h.score, 4)}</small>
                        <ChevronDown size={15} className="ml-auto" />
                      </div>
                      <h4>
                        {docTitle(h)} · {h.ref_no}
                      </h4>
                      <p>
                        {hits.some(
                          (other) =>
                            h.rank !== other.rank &&
                            h.heading === other.heading,
                        )
                          ? h.text
                          : h.heading || h.doc_title}
                      </p>
                    </summary>
                    <div className="excerpt">
                      <small>{h.date}</small>
                      <p>{h.text}</p>
                      <a
                        href={safe(h.source_url)}
                        target="_blank"
                        rel="noreferrer"
                        className="text-link"
                      >
                        Kaynağı aç
                        <ExternalLink />
                      </a>
                    </div>
                  </details>
                ))}
              </div>
            ))}
          </div>
        </>
      ) : (
        <Empty
          icon={Scale}
          title="Üç sıralamayı yan yana inceleyin"
          body="Bir soru girip Karşılaştır’a basın. Her yöntemin ilk beş sonucu, skoru ve süresi burada görünür."
        />
      )}
    </section>
  );
}
import { Intervals } from "./Evidence";
const metricNames: Record<string, string> = {
  "NDCG@10": "İlk 10’daki sıralama kalitesi",
  "Recall@10": "İlgili metinlerin ilk 10’da bulunan oranı",
  "MRR@10": "İlk ilgili sonucun ters sıra ortalaması",
  "MAP@10": "Ortalama kesinlik değerlerinin ortalaması",
  "Precision@10": "İlk 10 sonuçta ilgili metin oranı",
  "Macro-F1@10": "Sorgu başına F1 puanlarının ortalaması",
  "Micro-F1@10": "Tüm sorgular için birleşik F1",
  ms: "Ortalama arama süresi",
  p50: "Medyan arama süresi",
  p95: "Arama süresinin 95. yüzdeliği",
};
const cats = ["synonym", "no_overlap", "direct"];
const labels = ["Eş anlamlı", "Ortak kök yok", "Doğrudan"];
export function Experiments({
  experiments,
}: {
  experiments: Record<string, Report>;
}) {
  const [kind, setKind] = useState(experiments.human ? "human" : "target");
  const [metric, setMetric] = useState("NDCG@10");
  const [scope, setScope] = useState("all");
  const [view, setView] = useState("chart");
  const report = experiments[kind];
  const metrics = Object.keys(metricNames).filter((m) =>
    report?.rows.every((r) => Number.isFinite(+r[m])),
  );
  const [panel, setPanel] = useState(0);
  const columns = [
    [...cats, ...metrics.slice(0, 3)],
    metrics.slice(3, 7),
    metrics.slice(7),
  ][panel];
  const descriptions: Record<string, string> = {
    ms: "Ort. (ms)",
    p50: "Medyan (ms)",
    p95: "P95 (ms)",
  };
  const isTime = ["ms", "p50", "p95"].includes(metric);
  const key = metric === "NDCG@10" && scope !== "all" ? scope : metric;
  function download(ci = false) {
    if (!report) return;
    const url = URL.createObjectURL(
      new Blob(["\ufeff", ci ? report.intervalCsv : report.csv], {
        type: "text/csv;charset=utf-8;",
      }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = "kvkk-" + kind + (ci ? "-farklar" : "") + ".csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }
  const vs = report?.rows.map((r) => +r[key]) || [];
  const top = isTime ? Math.min(...vs) : Math.max(...vs);
  return (
    <section className="wide">
      <div className="title-line">
        <Heading
          title="Deney sonuçları"
          sub={
            report
              ? "24 test sorusu, " +
                report.rows.length +
                " arama yapılandırması. Ölçümler yanıt üretimini kapsamıyor."
              : "Arama deneylerini inceleyin."
          }
        />
        <Button variant="outline" onClick={() => download()} disabled={!report}>
          <Download />
          CSV indir
        </Button>
      </div>
      <div className="tabs">
        {Object.entries({
          target: "Tüm kaynaklar",
          law: "Yalnızca kanun",
          human: "İnsan değerlendirmesi",
        }).map(
          ([k, v]) =>
            experiments[k] && (
              <button
                aria-pressed={k === kind}
                key={k}
                onClick={() => {
                  setKind(k);
                  setMetric("NDCG@10");
                  setScope("all");
                }}
              >
                {v}
              </button>
            ),
        )}
      </div>
      {!report ? (
        <Empty
          icon={ChartNoAxesColumn}
          title="Henüz sonuç yok"
          body="Deney dosyalarını oluşturmak için scripts/windows/DENEY.cmd çalıştırın."
        />
      ) : (
        <>
          <div className="report-controls">
            {view === "table" ? (
              <div className="segmented table-groups">
                {["Sıralama", "Kesinlik ve F1", "Süreler"].map((name, i) => (
                  <button
                    key={i}
                    aria-pressed={panel === i}
                    onClick={() => setPanel(i)}
                  >
                    {name}
                  </button>
                ))}
              </div>
            ) : (
              <>
                <select
                  className="mobile-metric"
                  value={metric}
                  aria-label="Ölçü"
                  onChange={(e) => {
                    setMetric(e.target.value);
                    setView("chart");
                  }}
                >
                  {metrics.map((m) => (
                    <option value={m} key={m}>
                      {m === "ms"
                        ? "Ortalama süre"
                        : m === "p50"
                          ? "Medyan süre"
                          : m === "p95"
                            ? "P95 süre"
                            : m}
                    </option>
                  ))}
                </select>
                <div className="segmented desktop-metric">
                  {metrics.slice(0, 5).map((m) => (
                    <button
                      key={m}
                      aria-pressed={m === metric}
                      onClick={() => {
                        setMetric(m);
                        setView("chart");
                      }}
                    >
                      {m === "ms" ? "Süre" : m}
                    </button>
                  ))}
                </div>
              </>
            )}
            <div className="flex items-center gap-2 extra">
              {view === "chart" && (
                <select
                  className="desktop-metric"
                  aria-label="Diğer metrikler"
                  value={metrics.slice(5).includes(metric) ? metric : ""}
                  onChange={(e) => {
                    setMetric(e.target.value);
                    setView("chart");
                  }}
                >
                  <option disabled value="">
                    Diğer ölçüler
                  </option>
                  {metrics.slice(5).map((m) => (
                    <option key={m} value={m}>
                      {m === "ms"
                        ? "Süre"
                        : m === "p50"
                          ? "Medyan süre"
                          : m === "p95"
                            ? "P95 süre"
                            : m}
                    </option>
                  ))}
                </select>
              )}
              {metric === "NDCG@10" && view === "chart" && (
                <select
                  aria-label="Sorgu grubu"
                  value={scope}
                  onChange={(e) => setScope(e.target.value)}
                >
                  <option value="all">Tüm sorular</option>
                  {cats.map((cat, i) => (
                    <option value={cat} key={cat}>
                      {labels[i]}
                    </option>
                  ))}
                </select>
              )}
              <div className="segmented">
                <IconBtn
                  label="Grafik"
                  aria-pressed={view === "chart"}
                  onClick={() => setView("chart")}
                >
                  <ChartColumn />
                </IconBtn>
                <IconBtn
                  label="Tablo"
                  aria-pressed={view === "table"}
                  onClick={() => {
                    setPanel(isTime ? 2 : metrics.indexOf(metric) > 2 ? 1 : 0);
                    setView("table");
                  }}
                >
                  <Table2 />
                </IconBtn>
              </div>
            </div>
          </div>
          {view === "chart" ? (
            <div className="chart" aria-label="Yöntem sonuçları">
              <h3>{metricNames[metric]}</h3>
              <p className="muted">
                {isTime
                  ? "Milisaniye cinsinden, yanıt üretimi hariç. Daha düşük süre daha iyi."
                  : "Puanlar 0 ile 1 arasındadır. Daha yüksek puan daha iyi."}
              </p>
              {report.rows.map((r, i) => (
                <div
                  className={
                    "bar " + (vs[i] === top && top !== 0 ? "best" : "")
                  }
                  key={r["Yöntem"].replace("0.", "0,")}
                >
                  <span>{r["Yöntem"].replace("0.", "0,")}</span>
                  <div>
                    <motion.i
                      initial={{ width: 0 }}
                      animate={{
                        width:
                          (100 * vs[i]) / (isTime ? Math.max(...vs, 1) : 1) +
                          "%",
                      }}
                      transition={{ duration: 0.32, ease: "easeOut" }}
                    />
                  </div>
                  <b>{format(vs[i], isTime ? 1 : 3)}</b>
                </div>
              ))}
            </div>
          ) : (
            <div key={panel} className="table-scroll wide-results" tabIndex={0}>
              <table>
                <thead>
                  <tr>
                    {[
                      "Yöntem",
                      ...columns.map(
                        (c) => labels[cats.indexOf(c)] || descriptions[c] || c,
                      ),
                    ].map((x) => (
                      <th key={x}>{x}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {report.rows.map((row) => (
                    <tr key={row["Yöntem"].replace("0.", "0,")}>
                      <th>{row["Yöntem"].replace("0.", "0,")}</th>
                      {columns.map((k) => (
                        <td key={k}>
                          {format(
                            +row[k],
                            ["ms", "p50", "p95"].includes(k) ? 1 : 3,
                          )}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {kind !== "law" && (
            <p className="muted mb-4">
              Dengeli arama ilk 10’da beş sırayı kanuna ayırır. Hedefi kanun
              maddesi olan sorularda bu seçim avantaj sağlar. Süreler ayrı
              çalıştırmalarda ölçüldü.
            </p>
          )}
          {kind !== "human" && (
            <p className="muted mb-4">
              Her sorunun tek hedefi olduğu için MAP ve MRR eşittir.
              Precision@10 en fazla 0,10 olabilir. İki F1 ölçüsü de ilk 10
              sonuçtaki erişimi değerlendirir.
            </p>
          )}
          {report.intervals.length > 0 && (
            <Intervals rows={report.intervals} save={() => download(true)} />
          )}
          <p className="footnote">
            <Info />
            {kind === "human"
              ? "Değerlendiricinin verdiği ilgililik puanları kullanıldı."
              : "Hedef madde deneyi, önceden seçilen kanun maddesinin sırasını ölçer. İnsan ilgililik puanı içermez."}{" "}
            CE, Cross-Encoder ile yeniden sıralamayı belirtir.
          </p>
        </>
      )}
    </section>
  );
}
export function Library({
  list,
  saved,
  toggle,
  onlySaved,
  browse,
}: { list: Entry[]; onlySaved: boolean; browse: () => void } & Saving) {
  const [filter, setFilter] = useState("");
  const [kind, setKind] = useState("");
  const [limit, setLimit] = useState(15);
  const rows = list.filter(
    (x) =>
      (!kind || x.kind === kind) &&
      tr(x.title + " " + x.ref).includes(tr(filter.trim())),
  );
  return (
    <section className="wide">
      <Heading
        title={onlySaved ? "Kaydedilenler" : "Kaynak dizini"}
        sub={
          onlySaved
            ? "Bu oturumda kaydettiğiniz kaynaklar. Sayfayı yenilediğinizde liste temizlenir."
            : "Arama dizinindeki resmî belgeleri bulun ve özgün metinleri inceleyin."
        }
      />
      {!list.length && onlySaved ? (
        <Empty
          title="Kaydedilmiş kaynak yok"
          body="Arama sonuçlarında veya kaynak dizininde yer imi simgesine basarak belgeleri buraya ekleyin."
          icon={Bookmark}
        >
          <Button variant="outline" onClick={browse}>
            Kaynakları incele
            <ArrowRight />
          </Button>
        </Empty>
      ) : (
        <>
          <div className="filters">
            <label className="search-bar">
              <Search />
              <input
                type="search"
                value={filter}
                onChange={(e) => {
                  setFilter(e.target.value);
                  setLimit(15);
                }}
                placeholder="Belge adı veya karar numarası"
                aria-label="Kaynaklarda filtrele"
              />
            </label>
            <select
              aria-label="Belge türü"
              value={kind}
              onChange={(e) => {
                setKind(e.target.value);
                setLimit(15);
              }}
            >
              <option value="">Tüm belge türleri</option>
              {Object.entries(kinds).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
          </div>
          <p className="muted mt-6 mb-2" role="status">
            {rows.length} belge
          </p>
          {!rows.length && (
            <Empty
              title="Belge bulunamadı"
              body="Farklı bir ifade deneyin veya tür filtresini kaldırın."
              icon={FolderSearch}
            >
              <Button
                variant="outline"
                onClick={() => {
                  setFilter("");
                  setKind("");
                }}
              >
                Filtreleri temizle
              </Button>
            </Empty>
          )}
          {rows.slice(0, limit).map((x) => (
            <div className="library-row" key={x.url}>
              <BookOpen />
              <div className="flex-1 min-w-0">
                <small>
                  {kinds[x.kind]}
                  {x.ref && " · " + x.ref} · {x.date}
                </small>
                <a href={safe(x.url)} target="_blank" rel="noreferrer">
                  {x.title.split(" • ")[0]}
                  <ExternalLink size={14} />
                </a>
              </div>
              <IconBtn
                label={saved[x.url] ? "Kaydı kaldır" : "Kaydet"}
                aria-pressed={!!saved[x.url]}
                onClick={() => toggle(x)}
              >
                <Bookmark fill={saved[x.url] ? "currentColor" : "none"} />
              </IconBtn>
            </div>
          ))}
          {limit < rows.length && (
            <Button
              variant="outline"
              className="my-6"
              onClick={() => setLimit((n) => n + 15)}
            >
              Daha fazla göster
              <ChevronDown />
            </Button>
          )}
        </>
      )}
    </section>
  );
}
export function Review({
  data,
  send,
  pending,
  error,
}: {
  data?: LabelData;
  send: Send;
  pending: string;
  error?: string;
}) {
  const [manual, setManual] = useState(false);
  const [filter, setFilter] = useState("");
  const row = data?.current;
  const [q, setQ] = useState(
    row?.q || Object.keys(data?.questions || {})[0] || "",
  );
  const [c, setC] = useState(row?.doc.chunk_id || "");
  function grade(i: number) {
    if (!row || pending) return;
    setManual(false);
    send("grade", {
      grade: i,
      q: row.q,
      c: row.doc.chunk_id,
      previous: row.grade ?? null,
    });
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      const el = e.composedPath()[0] as HTMLElement;
      if (
        e.repeat ||
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        pending ||
        manual ||
        !row ||
        ["INPUT", "TEXTAREA", "SELECT"].includes(el.tagName) ||
        el.closest("dialog")
      )
        return;
      if (/^[012]$/.test(e.key)) {
        e.preventDefault();
        grade(+e.key);
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  if (!data || data.error)
    return <Notice text={error || data?.error || "Veri yüklenemedi."} />;
  const choices = data.choices.filter(([id, name]) =>
    tr(id + " " + name).includes(tr(filter)),
  );
  const selected = choices.some(([id]) => id === c) ? c : choices[0]?.[0];
  return (
    <section className="research review">
      <Heading
        title="İlgililik puanlama"
        sub="Metnin soruyu ne ölçüde yanıtladığını değerlendirin. Adayların hangi yöntemden geldiği gizlidir."
      />
      <div className="status-line">
        <span>
          {data.done} / {data.total} puanlandı
        </span>
        <Button
          variant="ghost"
          size="sm"
          disabled={!!pending}
          onClick={() => {
            setManual(!manual);
            setFilter("");
            if (manual) send("next");
            else if (row) {
              setQ(row.q);
              setC(row.doc.chunk_id);
            }
          }}
        >
          <ListFilter />
          {manual ? "Sıraya dön" : "Elle seç veya düzenle"}
        </Button>
      </div>
      <progress value={data.done} max={data.total || 1} />
      {!manual && (
        <div className="review-tools">
          <select
            aria-label="Soruya geç"
            value={row?.q || ""}
            disabled={!!pending}
            onChange={(e) => send("resume", { q: e.target.value })}
          >
            {!row && <option value="">Tamamlandı</option>}
            {Object.entries(data.progress).map(([id, [a, b]]) => (
              <option key={id} value={id} disabled={a === b}>
                {id} · {a}/{b} · {data.questions[id]}
              </option>
            ))}
          </select>
          {row && (
            <Button
              variant="outline"
              disabled={!!pending || data.total - data.done < 2}
              onClick={() => send("skip", { q: row.q, c: row.doc.chunk_id })}
            >
              Sonra değerlendir
            </Button>
          )}
        </div>
      )}
      <p className="muted my-4">
        0 ilgisiz, 1 kısmen ilgili, 2 doğrudan yanıt. Sayı tuşlarıyla da puan
        verebilirsiniz. Her puan bu bilgisayarda kaydedilir.
      </p>
      {manual && (
        <div className="manual">
          <label>
            Soru
            <select value={q} onChange={(e) => setQ(e.target.value)}>
              {Object.entries(data.questions).map(([id, text]) => (
                <option key={id} value={id}>
                  {id} · {text}
                </option>
              ))}
            </select>
          </label>
          <label>
            Kaynakta filtrele
            <input
              type="search"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
            />
          </label>
          <label>
            Kaynak
            <select
              value={selected || ""}
              onChange={(e) => setC(e.target.value)}
            >
              {choices.map(([id, name]) => (
                <option value={id} key={id}>
                  {id} · {name}
                </option>
              ))}
            </select>
          </label>
          <Button
            disabled={!q || !selected || !!pending}
            onClick={() => send("select", { q, c: selected })}
          >
            Seçileni göster
          </Button>
        </div>
      )}
      {error && <Notice text={error} />}
      {row ? (
        <article>
          <h2>{data.questions[row.q]}</h2>
          <p className="muted">
            {docTitle(row.doc)} · {row.doc.ref_no} · {row.doc.date}
          </p>
          <h4>{row.doc.heading}</h4>
          <p className="prose">{row.doc.text}</p>
          {row.grade != null && <p>Önceki puan · {row.grade}</p>}
          <div className="grades">
            {["İlgisiz", "Kısmen ilgili", "Doğrudan yanıt"].map((s, i) => (
              <Button
                variant="outline"
                key={i}
                disabled={
                  !!pending ||
                  (manual && (row.q !== q || row.doc.chunk_id !== selected))
                }
                onClick={() => grade(i)}
              >
                <b>{i}</b>
                {s}
              </Button>
            ))}
          </div>
        </article>
      ) : (
        <Empty
          icon={Check}
          title="Puanlama tamamlandı"
          body={
            data.missingPositive.length
              ? "İlgili metni olmayan soruları inceleyin. " +
                data.missingPositive.join(", ")
              : data.computed
                ? "Ana uygulamayı yenileyip Deney sonuçları sayfasından insan değerlendirmesini açabilirsiniz."
                : "Puanlar kaydedildi. Deney sonuçlarını şimdi hesaplayabilirsiniz."
          }
        >
          {!data.missingPositive.length && !data.computed && (
            <Button disabled={!!pending} onClick={() => send("evaluate")}>
              {pending ? "Hesaplanıyor…" : "Sonuçları hesapla"}
            </Button>
          )}
        </Empty>
      )}
    </section>
  );
}
