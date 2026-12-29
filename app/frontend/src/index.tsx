import { useState, useEffect, useRef, type ComponentProps } from "react";
import { createRoot, type Root } from "react-dom/client";
import { motion, MotionConfig } from "motion/react";
import {
  Activity,
  Presentation,
  ArrowRight,
  Bookmark,
  BookOpen,
  ChartNoAxesColumn,
  Columns2,
  ChevronRight,
  CircleHelp,
  FileCheck2,
  FolderOpen,
  Keyboard,
  LockKeyhole,
  Menu,
  PanelLeft,
  Plus,
  Search,
  Settings2,
  ShieldCheck,
  X,
  type LucideIcon,
} from "lucide-react";
import { Button, IconBtn, Modal, Notice } from "./ui";
import { SearchPage, Preferences } from "./Search";
import { Library, Experiments, Compare, Review } from "./Pages";
import { Tour } from "./Evidence";
import { Mark } from "./Art";
import {
  initial,
  modes,
  type Payload,
  type Entry,
  type Saved,
  type Page,
  type Reply,
  type Send,
  type Result,
} from "./types";

type Bridge = {
  parentElement: ShadowRoot;
  data: Payload;
  setTriggerValue: (k: string, v: Record<string, unknown>) => void;
};
const nav: Record<Page, [LucideIcon, string]> = {
  demo: [Presentation, "Canlı sunum"],
  home: [Search, "Arama"],
  compare: [Columns2, "Karşılaştır"],
  experiment: [ChartNoAxesColumn, "Deney sonuçları"],
  library: [BookOpen, "Kaynak dizini"],
  saved: [Bookmark, "Kaydedilenler"],
  review: [FileCheck2, "Kör puanlama"],
};
function App({ bridge }: { bridge: Bridge }) {
  const d = bridge.data;
  const [page, setPage] = useState<Page>(d.review ? "review" : "home");
  const [step, setStep] = useState(0);
  const [collapsed, collapse] = useState(false);
  const [drawer, showDrawer] = useState(false);
  const [modal, open] = useState("");
  const [options, update] = useState(() => initial(d.alpha));
  const [saved, setSaved] = useState<Saved>({});
  const [reset, bump] = useState(0);
  const [q, change] = useState("");
  const [test, setTest] = useState("Patronum maillerimi okuyabilir mi?");
  const [asked, setAsked] = useState("");
  const [result, setResult] = useState<Reply>();
  const [groups, setGroups] = useState<Result[]>();
  const [pending, wait] = useState("");
  const [error, setError] = useState("");
  const [compareError, failCompare] = useState("");
  const [label, setLabel] = useState(d.label);
  const [feedback, toast] = useState("");
  const input = useRef<HTMLTextAreaElement>(null);
  const latest = useRef("");
  const target = useRef({ q: "", source: "", rag: false });
  const content = useRef<HTMLElement>(null);
  const drawerRef = useRef<HTMLDialogElement>(null);
  const list = d.documents || [];
  const saving = {
    saved,
    toggle: (x: Entry) => {
      const url = x.url.split("#")[0];
      const entry = list.find((t) => t.url === url) || x;
      const next = { ...saved };
      if (next[entry.url]) {
        delete next[entry.url];
        toast("Kayıt kaldırıldı");
      } else {
        next[entry.url] = entry;
        toast("Kaynak kaydedildi");
      }
      setSaved(next);
    },
  };
  const send: Send = (action, params = {}, id = crypto.randomUUID()) => {
    latest.current = id;
    wait(action);
    setError("");
    bridge.setTriggerValue("event", { action, ...params, id });
  };
  useEffect(() => {
    if (!d.id || d.id !== latest.current) return;
    if (d.label) setLabel(d.label);
    const res = d.result;
    wait("");
    if (d.error) {
      if (d.action === "compare") failCompare(d.error);
      else if (d.action === "generate")
        setResult((v) => v && { ...v, warning: d.error });
      else setError(d.error);
      return;
    }
    if (!res) return;
    if (d.action === "search") {
      const meta = target.current;
      setResult({ ...res, q: meta.q, source: meta.source });
      if (meta.rag && res.hits.length) send("generate", {}, d.id);
    } else if (d.action === "generate")
      setResult(
        (v) =>
          v && {
            ...v,
            answer: res.answer,
            abstained: res.abstained,
            ms: { ...v.ms, Yanıt: res.elapsed },
          },
      );
    else if (d.action === "compare") setGroups(res.groups);
  }, [d]);
  useEffect(() => {
    if (!feedback) return;
    const t = setTimeout(() => toast(""), 2200);
    return () => clearTimeout(t);
  }, [feedback]);
  useEffect(() => {
    if (!pending) return;
    const t = setTimeout(
      () => {
        wait("");
        latest.current = "";
        const msg =
          "Bağlantı zaman aşımına uğradı. Yerel sunucuyu kontrol edin.";
        if (pending === "compare") failCompare(msg);
        else setError(msg);
      },
      pending === "generate" ? 435000 : 120000,
    );
    return () => clearTimeout(t);
  }, [pending]);
  const [demoActive, setDemoActive] = useState(false);
  function go(p: Page) {
    setDemoActive(false);
    showDrawer(false);
    setPage(p);
    content.current?.scrollTo(0, 0);
    if (p === "compare" && q && !groups) setTest(q);
  }
  function fresh() {
    bump((v) => v + 1);
    go("home");
    change("");
    setResult(undefined);
    setError("");
    requestAnimationFrame(() => input.current?.focus());
  }
  function search(value = q, settings = options) {
    if (pending) {
      setError("Karşılaştırmanın tamamlanmasını bekleyin.");
      return;
    }
    const text = value.trim();
    setResult(undefined);
    target.current = {
      q: text,
      source:
        (settings.law ? "6698 sayılı Kanun" : "Tüm kaynaklar") +
        "   /   " +
        modes[settings.mode] +
        (settings.rerank ? "   /   Yeniden sıralandı" : "") +
        (settings.rag ? "   /   Qwen 3.5" : ""),
      rag: settings.rag,
    };
    send("search", { q: text, options: settings });
    content.current?.scrollTo(0, 0);
  }
  function startDemo(stage: number) {
    if (pending) {
      toast("Önce geçerli işlemin tamamlanmasını bekleyin.");
      return;
    }
    if (stage === 4) {
      go("experiment");
      setDemoActive(true);
      return;
    }
    if (stage === 1) {
      const sample = "Patronum maillerimi okuyabilir mi?";
      go("compare");
      setDemoActive(true);
      setTest(sample);
      compare(sample);
      return;
    }
    const question =
      stage === 2
        ? "İlgili kişinin hakları nelerdir?"
        : stage === 3
          ? "İşverenim kurumsal e-postalarımı okuyabilir mi?"
          : "Kira artış oranı ne kadar?";
    const prefs = {
      ...initial(d.alpha),
      mode: stage === 2 ? "balanced" : "rrf",
      rag: stage !== 2,
      hints: stage !== 2,
    };
    go("home");
    setDemoActive(true);
    change(question);
    update(prefs);
    setError("");
    search(question, prefs);
  }
  function compare(value = test) {
    if (pending) {
      failCompare("Süren aramanın tamamlanmasını bekleyin.");
      return;
    }
    failCompare("");
    if (!value.trim()) {
      failCompare("Karşılaştırmak için bir soru yazın.");
      return;
    }
    setAsked(value.trim());
    setGroups(undefined);
    send("compare", { q: value.trim() });
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (modal || drawer || d.review) return;
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (!pending) fresh();
      }
      if (
        e.key === "/" &&
        !["TEXTAREA", "INPUT", "SELECT"].includes(
          (e.composedPath()[0] as HTMLElement)?.tagName,
        )
      ) {
        e.preventDefault();
        go("home");
        requestAnimationFrame(() => input.current?.focus());
      }
    }
    document.addEventListener("keydown", key);
    return () => document.removeEventListener("keydown", key);
  });
  useEffect(() => {
    if (drawer) drawerRef.current?.showModal();
    else drawerRef.current?.close();
  }, [drawer]);
  const item = (key: Page) => {
    const [Icon, label] = nav[key];
    return (
      <button
        key={key}
        className="nav-link"
        onClick={() => go(key)}
        aria-label={label}
        aria-current={page === key ? "page" : undefined}
        title={label}
      >
        <Icon size={18} />
        <span>{label}</span>
        {(key === "library" ||
          (key === "saved" && Object.keys(saved).length > 0)) && (
          <small>
            {key === "library" ? list.length : Object.keys(saved).length}
          </small>
        )}
      </button>
    );
  };
  const sidebar = (
    <>
      <div className="brand">
        <Mark />
        <span>KVKK Asistanı</span>
        <IconBtn
          className="close-drawer"
          label="Menüyü kapat"
          onClick={() => showDrawer(false)}
        >
          <X />
        </IconBtn>
      </div>
      {!d.review ? (
        <>
          <Button
            className="new"
            variant="outline"
            onClick={fresh}
            disabled={!!pending}
            title="Yeni arama"
          >
            <Plus />
            <span>Yeni arama</span>
            <kbd>Ctrl K</kbd>
          </Button>
          <nav aria-label="Uygulama">
            <div className="nav-title">Çalışma alanı</div>
            {item("home")}
            {item("compare")}
            {item("experiment")}
            {item("demo")}
            <div className="nav-title">Kütüphane</div>
            {item("library")}
            {item("saved")}
          </nav>
        </>
      ) : (
        <nav>{item("review")}</nav>
      )}
      <div className="aside-bottom">
        {!d.review && (
          <button
            className="nav-link"
            aria-label="Arama ayarları"
            title="Arama ayarları"
            onClick={() => {
              showDrawer(false);
              open("prefs");
            }}
          >
            <Settings2 />
            <span>Arama ayarları</span>
          </button>
        )}
        <button
          className="nav-link"
          aria-label="Yardım"
          title="Yardım"
          onClick={() => {
            showDrawer(false);
            open("help");
          }}
        >
          <CircleHelp />
          <span>Yardım</span>
        </button>
        <div className="local">
          <span className="led" />
          <span>Yerel çalışma modu</span>
        </div>
      </div>
    </>
  );
  const pendingSearch = ["search", "generate"].includes(pending) ? pending : "";
  return (
    <MotionConfig reducedMotion="user">
      <div className={"workspace " + (collapsed ? "collapsed" : "")}>
        <aside>{sidebar}</aside>
        <dialog
          className="mobile-nav"
          aria-label="Ana menü"
          ref={drawerRef}
          onCancel={() => showDrawer(false)}
          onClick={(e) => {
            if (e.target === drawerRef.current) showDrawer(false);
          }}
        >
          <div>{sidebar}</div>
        </dialog>
        <div className="stage">
          <header className="top">
            <IconBtn
              label={
                collapsed ? "Kenar çubuğunu genişlet" : "Kenar çubuğunu daralt"
              }
              className="panel-control"
              onClick={() => collapse(!collapsed)}
            >
              <PanelLeft />
            </IconBtn>
            <IconBtn
              label="Menüyü aç"
              className="menu-control"
              onClick={() => showDrawer(true)}
            >
              <Menu />
            </IconBtn>
            <span className="divider" />
            <span className="crumb">
              {page === "home" ? (
                <>
                  <span className="screen-title">Arama</span>
                  <span className="phone-title">KVKK Asistanı</span>
                </>
              ) : (
                nav[page][1]
              )}
            </span>
            <div className="flex-1" />
            {demoActive ? (
              <Button variant="outline" size="sm" onClick={() => go("demo")}>
                Sunuma dön
              </Button>
            ) : (
              <button className="privacy" onClick={() => open("privacy")}>
                <LockKeyhole size={14} />
                Gizlilik
              </button>
            )}
            {!d.review && (
              <IconBtn
                label="Klavye kısayolları"
                className="keys"
                onClick={() => open("keys")}
              >
                <Keyboard />
              </IconBtn>
            )}
          </header>
          <main ref={content}>
            <motion.div
              className="main-view"
              key={page}
              initial={{ opacity: 0, y: 4 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.2 }}
            >
              {d.error && !d.id && !d.review && (
                <Notice text={d.error} retry={() => location.reload()} />
              )}
              {page === "home" && (
                <SearchPage
                  key={reset}
                  {...saving}
                  q={q}
                  change={change}
                  count={d.count || 0}
                  n={list.length}
                  options={options}
                  update={update}
                  run={() => search()}
                  result={result}
                  pending={pendingSearch}
                  error={error}
                  input={input}
                  settings={() => open("prefs")}
                />
              )}
              {page === "compare" && (
                <Compare
                  query={test}
                  setQuery={setTest}
                  run={() => compare()}
                  submitted={asked}
                  busy={pending === "compare"}
                  groups={groups}
                  error={compareError}
                />
              )}
              {page === "demo" && (
                <Tour
                  count={d.count || 0}
                  n={list.length}
                  step={step}
                  setStep={(n) => {
                    setStep(n);
                    content.current?.scrollTo(0, 0);
                  }}
                  start={startDemo}
                  report={d.experiments?.target}
                />
              )}
              {page === "experiment" && (
                <Experiments experiments={d.experiments || {}} />
              )}
              {(page === "library" || page === "saved") && (
                <Library
                  {...saving}
                  list={page === "library" ? list : Object.values(saved)}
                  onlySaved={page === "saved"}
                  browse={() => go("library")}
                />
              )}
              {page === "review" && (
                <Review
                  data={label}
                  send={send}
                  pending={pending}
                  error={error || d.error}
                />
              )}
            </motion.div>
          </main>
        </div>
        {modal === "prefs" && (
          <Preferences
            options={options}
            update={update}
            alpha={d.alpha}
            close={() => open("")}
          />
        )}
        {modal === "privacy" && (
          <Modal title="Gizlilik" close={() => open("")}>
            <div className="help">
              <h3>Bu cihazda çalışır</h3>
              <p>
                Aramalar ve Qwen yanıtları yerel olarak işlenir. Kişisel veya
                hassas bilgilerinizi sorulara eklemeyin.
              </p>
              <p>
                Kaydedilen kaynaklar sekmedeki oturum boyunca tutulur. Puanlama
                sonuçları proje klasörüne yazılır. Resmî bağlantılar harici
                sitelere gider.
              </p>
            </div>
          </Modal>
        )}
        {modal === "keys" && (
          <Modal title="Klavye kısayolları" close={() => open("")}>
            <div className="help">
              {[
                ["Yeni arama", "Ctrl K"],
                ["Aramaya odaklan", "/"],
                ["Soruyu ara", "Enter"],
                ["Yeni satır", "Shift Enter"],
                ["Pencereyi kapat", "Esc"],
              ].map(([s, k]) => (
                <div className="key-row" key={s}>
                  {s}
                  <kbd>{k}</kbd>
                </div>
              ))}
            </div>
          </Modal>
        )}
        {modal === "help" && (
          <Modal
            title={d.review ? "Puanlama yardımı" : "Arama yardımı"}
            close={() => open("")}
          >
            <div className="help">
              {d.review ? (
                <>
                  <p>
                    Metin soruyla ilgisizse 0, kısmen ilgiliyse 1, soruyu
                    doğrudan yanıtlıyorsa 2 seçin.
                  </p>
                  <p>
                    Bir puanı düzenlemek için soru ve kaynak seçin. Kaydettikten
                    sonra sıradaki adaya geçilir.
                  </p>
                </>
              ) : (
                <>
                  <h3>Arama kapsamı</h3>
                  <p>
                    Tüm kaynakları veya yalnızca 6698 sayılı Kanun’u seçin.
                    Hibrit arama, kelime ve anlam eşleşmelerini birlikte
                    değerlendirir.
                  </p>
                  <h3>Kaynakları kontrol edin</h3>
                  <p>
                    Yanıttaki numaraya basarak ilgili metni açın. Kaynağın
                    tarihini ve olayın koşullarını kontrol edin. Yanıtlar hukuki
                    danışmanlık değildir.
                  </p>
                  <h3>Yerel model</h3>
                  <p>
                    İlk yükleme birkaç dakika sürebilir. Yalnızca metinleri
                    incelemek için ayarlardan yanıt üretimini kapatabilirsiniz.
                  </p>
                </>
              )}
            </div>
          </Modal>
        )}
        {feedback && (
          <div className="toast" role="status">
            {feedback}
          </div>
        )}
      </div>
    </MotionConfig>
  );
}
type Host = HTMLElement & { kvRoot?: Root };
export default function render(bridge: Bridge) {
  const host = bridge.parentElement.host as Host;
  if (!host.kvRoot) {
    const mount = document.createElement("div");
    mount.className = "kv-app";
    mount.lang = "tr";
    bridge.parentElement.appendChild(mount);
    host.kvRoot = createRoot(mount);
  }
  host.kvRoot.render(<App bridge={bridge} />);
}
