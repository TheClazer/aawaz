export type Lang = "en" | "hi" | "kn";

export interface Heard { step: string; label: string; label_en: string; evidence: string; start: number; end: number }
export interface ScriptStep {
  type: string; state: "heard" | "here" | "next" | "later" | "skipped";
  evidence: string | null; source: string; reports: number; is_new: boolean; added_at?: number;
}
export interface Match {
  id: string; name: string; summary: string; source: string; origin: string; score: number;
  position: number; total: number; steps: ScriptStep[]; extra: { type: string; evidence: string }[];
  reports_today: number; reports_total: number; languages: string[];
  first_report: { language: string; created_at: number } | null;
}
export interface Analysis {
  language: Lang; risk: "high" | "caution" | "low"; heard: Heard[]; match: Match | null;
  facts: { agency: string | null; apps: string[]; amounts: number[]; phones: string[]; already_paid: boolean };
  advice: { lines: string[]; speech: string; prediction: { type: string; text: string } | null; say: { type: string; text: string } | null };
}
export interface ScriptSummary {
  id: string; name: string; summary: string; origin: string; source: string;
  steps: { type: string; label: string; source: string }[]; reports_today: number; languages: string[];
  recent: { language: string; created_at: number; sequence: string[]; agency: string | null }[]; agencies: string[];
}

async function post<T>(url: string, body: unknown): Promise<T> {
  const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export const api = {
  health: () => fetch("/api/health").then((r) => r.json()) as Promise<{ whisper: boolean; scripts: number; reports_today: number }>,
  scripts: () => fetch("/api/scripts").then((r) => r.json()) as Promise<{ scripts: ScriptSummary[]; reports_today: number }>,
  analyze: (text: string, lang?: Lang) => post<Analysis>("/api/analyze", { text, lang }),
  share: (text: string, lang?: Lang) =>
    post<{ script_id: string | null; added_steps: string[]; added_labels: string[]; created: boolean; analysis: Analysis }>("/api/share", { text, lang }),
  reportStart: (text: string, lang?: Lang) => post<ReportState>("/api/report/start", { text, lang }),
  reportAnswer: (s: ReportState, answer: string, lang: Lang) =>
    post<ReportState>("/api/report/answer", { slots: s.slots, context: s.context, field: s.field, answer, lang }),
  transcribe: async (blob: Blob, lang?: Lang) => {
    const fd = new FormData();
    fd.append("audio", blob, "speech.webm");
    fd.append("lang", lang || "");
    const r = await fetch("/api/transcribe", { method: "POST", body: fd });
    if (!r.ok) throw new Error(await r.text());
    return (await r.json()) as { text: string; language: string };
  },
  reset: () => post("/api/demo/reset", {}),
  drill: (id: string, lang: string) => fetch(`/api/drill/${id}?lang=${lang}`).then((r) => r.json()) as Promise<DrillScript>,
  judge: (step: string, reply: string, lang: string) => post<Judgement>("/api/drill/judge", { step, reply, lang }),
};

export interface ReportState {
  slots: Record<string, string>; context: Record<string, unknown>; field: string | null; question: string | null;
  retry?: boolean; done?: string; report?: string; money_lost?: boolean; language?: Lang;
}

export interface DrillScript { id: string; name: string; lang: "en" | "hi"; turns: { step: string; label: string; line: string; learned: boolean }[] }
export interface Judgement { verdict: "safe" | "comply" | "unsure"; feedback: string; cost: string | null; end: boolean }
