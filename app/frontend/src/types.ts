export type Doc = {
  chunk_id: string;
  doc_title: string;
  doc_type: string;
  heading: string;
  ref_no: string;
  text: string;
  date: string;
  source_url: string;
};
export type Hit = Doc & { rank: number; method: string; score: number };
export type Options = {
  mode: string;
  alpha: number;
  law: boolean;
  rag: boolean;
  rerank: boolean;
  hints: boolean;
};
export type Result = {
  hits: Hit[];
  ms: Record<string, number>;
  added?: string;
};
export type Reply = Result & {
  q: string;
  answer?: string;
  warning?: string;
  abstained?: boolean;
  source: string;
};
export type Entry = {
  kind: string;
  title: string;
  ref: string;
  url: string;
  date: string;
  count: number;
};
export type Report = {
  rows: Record<string, string>[];
  csv: string;
  intervals: Record<string, string>[];
  intervalCsv: string;
};
export type LabelData = {
  progress: Record<string, [number, number]>;
  computed?: boolean;
  missingPositive: string[];
  total: number;
  done: number;
  questions: Record<string, string>;
  choices: [string, string][];
  current?: { q: string; doc: Doc; grade?: number };
  error?: string;
};
export type Payload = {
  alpha: number;
  review: boolean;
  count?: number;
  documents?: Entry[];
  experiments?: Record<string, Report>;
  error?: string;
  action?: string;
  id?: string;
  result?: Result & {
    groups: Result[];
    answer: string;
    elapsed: number;
    abstained: boolean;
  };
  label?: LabelData;
};
export type Send = (
  action: string,
  params?: Record<string, unknown>,
  id?: string,
) => void;
export type Page =
  "home" | "compare" | "experiment" | "library" | "saved" | "review" | "demo";
export type Saved = Record<string, Entry>;
export type Saving = { saved: Saved; toggle: (entry: Entry) => void };
export const kinds: Record<string, string> = {
  kanun: "Kanun",
  karar: "Karar özeti",
  ilke: "İlke kararı",
  rehber: "Rehber",
  yonetmelik: "Yönetmelik",
  teblig: "Tebliğ",
};
export const modes: Record<string, string> = {
  rrf: "Hibrit · RRF",
  weighted: "Hibrit · Ağırlıklı",
  bm25: "BM25",
  dense: "Dense",
  balanced: "Dengeli",
};
export const format = (n: number, d = 0) =>
  n.toLocaleString("tr-TR", {
    maximumFractionDigits: d,
    minimumFractionDigits: d,
  });
export const duration = (n: number) =>
  n >= 1000 ? format(n / 1000, 2) + " sn" : format(n, n < 1 ? 2 : 0) + " ms";
export const docTitle = (d: Doc) =>
  d.doc_type === "kanun" ? "6698 sayılı Kanun" : kinds[d.doc_type];
export const tr = (s: string) =>
  s
    .toLocaleLowerCase("tr-TR")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replaceAll("ı", "i");
export const safe = (url: string) =>
  /^https:\/\//i.test(url) ? url : undefined;
export const initial = (alpha: number): Options => ({
  mode: "rrf",
  alpha,
  rag: true,
  law: false,
  hints: true,
  rerank: true,
});
