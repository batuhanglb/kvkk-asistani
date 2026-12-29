import { useState, useRef, type RefObject } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  ArrowUpLeft,
  BookOpen,
  Layers,
  SlidersHorizontal,
  Search,
  Mail,
  Fingerprint,
  UserRoundCheck,
  Trash2,
  RefreshCw,
  ShieldCheck,
  ExternalLink,
  Clock3,
  ChevronDown,
  Scale,
  ClipboardList,
  Globe2,
  MessageSquareText,
  FileLock2,
  Copy,
  Check,
  LoaderCircle,
  CircleHelp,
  FileSearch,
  LibraryBig,
  Bookmark,
  LockKeyhole,
} from "lucide-react";
import {
  Button,
  IconBtn,
  Toggle,
  Busy,
  Notice,
  Empty,
  SelectMenu,
  Modal,
} from "./ui";
import { Portico } from "./Art";
import {
  format,
  initial,
  docTitle,
  duration,
  safe,
  modes,
  type Options,
  type Reply,
  type Hit,
  type Saving,
} from "./types";
const prompts = [
  [Mail, "İşverenim kurumsal e-postalarımı okuyabilir mi?"],
  [Fingerprint, "Parmak iziyle mesai takibi yasal mı?"],
  [UserRoundCheck, "Açık rıza hangi durumlarda geçerlidir?"],
  [Trash2, "Kişisel verilerimin silinmesini nasıl talep edebilirim?"],
  [ClipboardList, "Veri sorumlusu başvuruma kaç gün içinde yanıt vermeli?"],
  [Globe2, "Kişisel veriler yurt dışına hangi şartlarla aktarılabilir?"],
  [MessageSquareText, "İzinsiz reklam mesajları için nereye başvurabilirim?"],
  [FileLock2, "Veri güvenliğine ilişkin yükümlülükler nelerdir?"],
] as const;
const scopes = [
  {
    label: "Tüm kaynaklar",
    value: "all",
    desc: "Kanun, kararlar, rehberler ve mevzuat",
  },
  {
    label: "Yalnızca kanun",
    value: "law",
    desc: "6698 sayılı Kanun ile sınırla",
  },
];
const scopeChange = (o: Options, law: boolean) => ({
  ...o,
  law,
  mode: law && o.mode === "balanced" ? "weighted" : o.mode,
  alpha: law && o.mode === "balanced" ? 0.7 : o.alpha,
});
const methods = Object.entries(modes).map(([value, label], i) => ({
  value,
  label,
  desc: [
    "İki aramanın sıralarını birleştirir",
    "Kelime ve anlam puanlarını dengeler",
    "Kelime ve kök eşleşmelerini bulur",
    "Benzer anlam taşıyan metinleri bulur",
    "Kanun ve diğer kaynakları sırayla gösterir",
  ][i],
}));
type Settings = { options: Options; update: (o: Options) => void };
export function Preferences({
  options,
  update,
  close,
  alpha,
}: Settings & { close: () => void; alpha: number }) {
  const [v, set] = useState(options);
  return (
    <Modal title="Arama ayarları" close={close}>
      <div className="select-grid">
        <label>
          Kapsam
          <select
            value={v.law ? "law" : "all"}
            onChange={(e) => set(scopeChange(v, e.target.value === "law"))}
          >
            {scopes.map((x) => (
              <option key={x.value} value={x.value}>
                {x.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Arama yöntemi
          <select
            value={v.mode}
            onChange={(e) => set({ ...v, mode: e.target.value })}
          >
            {methods
              .filter((x) => !v.law || x.value !== "balanced")
              .map((x) => (
                <option key={x.value} value={x.value}>
                  {x.label}
                </option>
              ))}
          </select>
        </label>
      </div>
      {v.mode === "balanced" && (
        <p className="muted my-4">
          İlk sırada kanun maddesi yer alır. Sonraki sıralarda diğer kaynaklarla
          dönüşümlü gösterilir. Anlamsal arama ağırlığı %70.
        </p>
      )}
      {v.mode === "weighted" && (
        <label className="range">
          Anlamsal arama ağırlığı <b>%{format(v.alpha * 100)}</b>
          <input
            type="range"
            min={0}
            max={1}
            step={0.1}
            value={v.alpha}
            onChange={(e) => set({ ...v, alpha: Number(e.target.value) })}
          />
        </label>
      )}
      <Toggle
        checked={v.rerank}
        title="Yeniden sırala"
        desc="Cross-Encoder ilk 20 adayı soruyla birlikte değerlendirir."
        onChange={(rerank) => set({ ...v, rerank })}
      />
      <Toggle
        checked={v.hints}
        title="İlgili terimleri ekle"
        desc="Günlük ifadeleri mevzuattaki karşılıklarıyla genişletir."
        onChange={(hints) => set({ ...v, hints })}
      />
      <Toggle
        checked={v.rag}
        title="Kaynaklı yanıt üret"
        desc="Yerel Qwen modeli ilk beş metinden bir yanıt hazırlar."
        onChange={(rag) => set({ ...v, rag })}
      />
      <div className="modal-foot">
        <Button variant="ghost" onClick={() => set(initial(alpha))}>
          Varsayılana dön
        </Button>
        <Button
          onClick={() => {
            update(v);
            close();
          }}
        >
          Ayarları uygula
        </Button>
      </div>
    </Modal>
  );
}

type Props = Settings &
  Saving & {
    input: RefObject<HTMLTextAreaElement | null>;
    q: string;
    change: (s: string) => void;
    run: () => void;
    result?: Reply;
    pending: string;
    error?: string;
    settings: () => void;
    count: number;
    n: number;
  };
export function SearchPage({
  options,
  update,
  input,
  q,
  change,
  run,
  result,
  pending,
  error,
  settings,
  n,
  count,
  ...saving
}: Props) {
  const [group, setGroup] = useState(0);
  const [invalid, setInvalid] = useState("");
  const initialView = !pending && !result;
  function submit() {
    if (!/[\p{L}\p{N}]/u.test(q)) {
      setInvalid("Aramaya başlamak için bir soru veya anahtar kelime yazın.");
      input.current?.focus();
      return;
    }
    setInvalid("");
    run();
  }
  return (
    <section
      className={"research " + (initialView ? "welcome" : "has-results")}
    >
      {initialView && (
        <div className="intro">
          <div>
            <h1>
              <span className="screen-title">KVKK kaynaklarında arayın</span>
              <span className="phone-title">KVKK’da arama yapın</span>
            </h1>
            <p>
              {format(n)} resmî belge ve {format(count)} metin parçası üzerinden
              <br className="break-desktop" /> kaynaklı yanıtlar alın.
            </p>
          </div>
          <Portico />
        </div>
      )}
      <div className={"composer " + (invalid ? "invalid" : "")}>
        <div className="compose-line">
          <Search className="search-icon" size={21} />
          <textarea
            ref={input}
            value={q}
            aria-label="Arama sorusu"
            rows={2}
            maxLength={600}
            aria-invalid={!!invalid}
            placeholder="Sorunuzu veya aradığınız terimi yazın…"
            onChange={(e) => {
              change(e.target.value);
              setInvalid("");
            }}
            onKeyDown={(e) => {
              if (
                e.key === "Enter" &&
                !e.shiftKey &&
                !e.nativeEvent.isComposing
              ) {
                e.preventDefault();
                if (!pending) submit();
              }
            }}
          />
        </div>
        <div className="tool-row">
          <SelectMenu
            label="Kaynak kapsamı"
            options={scopes}
            icon={BookOpen}
            value={options.law ? "law" : "all"}
            choose={(s) => update(scopeChange(options, s === "law"))}
            short={options.law ? "Kanun" : "Tümü"}
          />
          <i className="divide" />
          <SelectMenu
            label="Arama yöntemi"
            options={methods.filter(
              (x) => !options.law || x.value !== "balanced",
            )}
            icon={Layers}
            value={options.mode}
            choose={(mode) => update({ ...options, mode })}
            short={
              options.mode === "rrf"
                ? "Hibrit"
                : options.mode === "weighted"
                  ? "Ağırlıklı"
                  : modes[options.mode]
            }
          />
          <IconBtn
            className="config"
            label="Arama seçenekleri"
            onClick={settings}
          >
            <SlidersHorizontal size={16} />
          </IconBtn>
          <div className="flex-1" />
          {q.length > 520 && <small className="limit">{q.length}/600</small>}
          <Button
            className="go"
            onClick={submit}
            disabled={!!pending}
            aria-label="Ara"
          >
            {pending ? (
              <LoaderCircle className="spin" />
            ) : (
              <>
                <span>Ara</span>
                <ArrowRight size={17} />
              </>
            )}
          </Button>
        </div>
      </div>
      {invalid && (
        <p className="invalid-msg" role="alert">
          {invalid}
        </p>
      )}
      {error && <Notice text={error} retry={submit} />}
      {pending === "search" && (
        <Busy>
          Kaynaklar taranıyor… İlk aramada yerel dizinin yüklenmesi biraz
          sürebilir.
        </Busy>
      )}
      {result && (
        <Answer
          key={result.q + result.source}
          data={result}
          generating={pending === "generate"}
          {...saving}
        />
      )}
      {initialView && (
        <div className="suggestions">
          <div className="flex items-center justify-between">
            <h2>Örnek sorular</h2>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setGroup(1 - group)}
            >
              <RefreshCw size={14} />
              Yenile
            </Button>
          </div>
          <div key={group} className="suggestion-list">
            {prompts.slice(group * 4, group * 4 + 4).map(([Icon, label]) => (
              <button
                key={label}
                onClick={() => {
                  change(label);
                  setInvalid("");
                  input.current?.focus();
                }}
              >
                <span>
                  <Icon size={18} />
                </span>
                {label}
                <ArrowUpLeft className="take" size={17} />
              </button>
            ))}
          </div>
        </div>
      )}
      <p className="disclaimer">
        <ShieldCheck size={15} />
        <span>
          Kişisel bilgilerinizi paylaşmayın. Yanıtlar resmî görüş veya hukuki
          danışmanlık değildir.
        </span>
      </p>
    </section>
  );
}
function Answer({
  data,
  generating,
  saved,
  toggle,
}: Saving & { data: Reply; generating: boolean }) {
  const [copied, setCopied] = useState(false);
  const [copyFailed, setCopyFailed] = useState(false);
  const refs = useRef<(HTMLDetailsElement | null)[]>([]);
  function cite(index: number) {
    const el = refs.current[index];
    if (!el) return;
    el.open = true;
    el.querySelector("summary")?.focus({ preventScroll: true });
    el.scrollIntoView({
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "instant"
        : "smooth",
      block: "nearest",
    });
  }
  async function copy() {
    try {
      await navigator.clipboard.writeText(
        data.answer +
          "\n\n" +
          data.hits.map((h) => "[" + h.rank + "] " + h.source_url).join("\n"),
      );
      setCopied(true);
      setCopyFailed(false);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopyFailed(true);
    }
  }
  return (
    <article className="answer">
      <div className="eyeline">{data.source}</div>
      <h2>{data.q}</h2>
      {generating && (
        <Busy>
          Qwen kaynakları okuyor. Yanıt hazırlanırken metinleri
          inceleyebilirsiniz.
        </Busy>
      )}
      {data.warning && <Notice text={data.warning} />}
      {data.abstained ? (
        <div className="abstain">
          <CircleHelp />
          {data.answer} Aşağıdaki metinleri kontrol edin veya sorunuzu yeniden
          ifade edin.
        </div>
      ) : (
        data.answer && (
          <>
            <p className="prose">
              {data.answer.split(/(\[\d+\])/g).map((s, i) =>
                /^\[\d+\]$/.test(s) ? (
                  <button
                    className="cite"
                    key={i}
                    onClick={() => cite(Number(s.slice(1, -1)) - 1)}
                    aria-label={s + " numaralı kaynağa git"}
                  >
                    {s.slice(1, -1)}
                  </button>
                ) : (
                  s
                ),
              )}
            </p>
            <Button size="sm" variant="ghost" className="copy" onClick={copy}>
              {copied ? <Check /> : <Copy />}
              {copied ? "Kopyalandı" : "Kaynaklarla kopyala"}
            </Button>
            {copyFailed && (
              <small role="alert">Pano izni yok. Metni seçip kopyalayın.</small>
            )}
          </>
        )
      )}
      <details className="timings">
        <summary>
          <Clock3 size={14} />
          Arama {duration(data.ms.Arama)}
          {data.ms.Yanıt != null ? " · Yanıt " + duration(data.ms.Yanıt) : ""}
          <ChevronDown size={14} />
        </summary>
        <div>
          {Object.entries(data.ms).map(([k, v]) => (
            <span key={k}>
              {k} <b>{duration(v)}</b>
            </span>
          ))}
        </div>
        {data.added && <p>Eklenen terimler · {data.added}</p>}
      </details>
      {data.hits.length ? (
        <>
          <div className="results-cap">
            <h3>Kaynaklar</h3>
            <span>{data.hits.length}</span>
          </div>
          {data.hits.map((h, i) => (
            <details
              key={h.chunk_id}
              className="source"
              ref={(el) => {
                refs.current[i] = el;
              }}
            >
              <summary>
                <span className="rank">{h.rank}</span>
                <div>
                  <b>
                    {docTitle(h)} · {h.ref_no}
                  </b>
                  <small>
                    {data.hits.some(
                      (other) =>
                        other.rank !== h.rank &&
                        other.source_url === h.source_url &&
                        other.heading === h.heading,
                    )
                      ? h.text
                      : h.heading || h.doc_title}
                  </small>
                </div>
                <span className="source-date">{h.date}</span>
                <ChevronDown />
              </summary>
              <div className="source-body">
                <strong>{h.doc_title}</strong>
                <div className="meta">
                  {h.date} ·{" "}
                  {h.method === "balanced"
                    ? "Dengeli · Sıra " + h.rank
                    : h.method.toUpperCase() + " " + format(h.score, 4)}
                </div>
                <p>{h.text}</p>
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <a
                    className="text-link"
                    href={safe(h.source_url)}
                    target="_blank"
                    rel="noreferrer"
                  >
                    Resmî belge
                    <ExternalLink size={15} />
                  </a>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() =>
                      toggle({
                        url: h.source_url,
                        title: h.doc_title,
                        kind: h.doc_type,
                        ref: h.ref_no,
                        date: h.date,
                        count: 1,
                      })
                    }
                  >
                    <Bookmark
                      fill={
                        saved[h.source_url.split("#")[0]]
                          ? "currentColor"
                          : "none"
                      }
                    />
                    {saved[h.source_url.split("#")[0]]
                      ? "Kaydedildi"
                      : "Kaydet"}
                  </Button>
                </div>
              </div>
            </details>
          ))}
        </>
      ) : (
        <Empty
          title="Eşleşme bulunamadı"
          body="Daha kısa bir ifade deneyin veya kaynak kapsamını genişletin."
          icon={FileSearch}
        />
      )}
    </article>
  );
}
