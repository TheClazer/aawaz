import { useCallback, useEffect, useRef, useState } from "react";
import { api, type Analysis, type DrillScript, type Heard, type Judgement, type Lang, type ReportState, type ScriptSummary } from "./api";
import ShapeWaves from "./components/ShapeWaves";
import CallChip from "./components/CallChip";
import StarBorder from "./components/StarBorder";
import {
  voiceName, browserRecognitionSupported, hasVoice, levelOnly, speak, startBrowserRecognition, startRecording, stopSpeaking,
} from "./speech";

type Engine = "whisper" | "browser" | "none";
// Signature palette: deep teal (trust), saffron (the voice / alerts that help), paper, brick (danger only)
const C = { teal: "#14504A", tealSoft: "#C9DDD8", saffron: "#E08A2C", paper: "#F7F4EC", brick: "#A6392A", ink: "#1B2422" };
const CHIP = { color: "#1B2422", surfaceColor: "#EDF3F1", progressColor: "#14504A", progressOpacity: 0.14,
  doneColor: "#14504A", errorColor: "#A6392A", washOpacity: 0.16 };
const LANG_LABEL: Record<Lang, string> = { en: "English", hi: "हिंदी", kn: "ಕನ್ನಡ" };
const LANG_NAME: Record<string, string> = { en: "English", hi: "Hindi", kn: "Kannada" };

const EXAMPLES: { lang: Lang; title: string; text: string }[] = [
  {
    lang: "hi",
    title: "Hindi · courier parcel",
    text: "मुझे एक कॉल आया, उसने कहा कि वह FedEx कूरियर से है और मेरे नाम पर एक पार्सल में ड्रग्स मिले हैं। फिर कहा पुलिस आएगी और गिरफ्तार करेंगे। फिर कॉल ट्रांसफर कर दिया किसी सीनियर अधिकारी को। उसने कहा किसी को मत बताना और फोन मत काटना। फिर बोला 10 मिनट में दोबारा कॉल करेंगे।",
  },
  {
    lang: "en",
    title: "English · customs",
    text: "A man called saying he is from customs. He said a parcel in my name had illegal passports and a case is registered. He told me not to tell anyone and to stay on the line. Then he asked me to install AnyDesk.",
  },
  {
    lang: "kn",
    title: "Kannada · police",
    text: "ಒಬ್ಬರು ಕರೆ ಮಾಡಿ ತಾನು ಪೊಲೀಸ್ ಅಧಿಕಾರಿ ಎಂದು ಹೇಳಿದರು. ನಿಮ್ಮ ಹೆಸರಿನಲ್ಲಿ ಮನಿ ಲಾಂಡರಿಂಗ್ ಕೇಸ್ ದಾಖಲಾಗಿದೆ, ಬಂಧನ ಆಗುತ್ತದೆ ಎಂದರು. ಯಾರಿಗೂ ಹೇಳಬೇಡಿ ಎಂದರು.",
  },
  {
    lang: "en",
    title: "English · a normal bank call",
    text: "The bank called to say my new credit card has been dispatched and will arrive by Friday. They said never share your OTP with anyone.",
  },
];

/* ---------------- listening (on-device Whisper or browser recognition) ---------------- */
function useListener(engine: Engine, lang: Lang | "auto") {
  const [level, setLevel] = useState(0);
  const [state, setState] = useState<"idle" | "listening" | "transcribing">("idle");
  const stopRef = useRef<null | (() => Promise<string>)>(null);

  const start = useCallback(
    async (onInterim?: (t: string) => void) => {
      stopSpeaking();
      if (engine === "whisper") {
        const stopRec = await startRecording(setLevel);
        stopRef.current = async () => {
          const blob = await stopRec();
          setState("transcribing");
          const r = await api.transcribe(blob, lang === "auto" ? undefined : lang);
          return r.text;
        };
      } else {
        const stopLevel = await levelOnly(setLevel);
        let resolveFinal: (t: string) => void = () => {};
        const finalP = new Promise<string>((res) => (resolveFinal = res));
        const stopRec = startBrowserRecognition(lang, (t, final) => (final ? resolveFinal(t) : onInterim?.(t)), () => stopLevel());
        stopRef.current = async () => {
          stopRec();
          return finalP;
        };
      }
      setState("listening");
    },
    [engine, lang],
  );

  const stop = useCallback(async () => {
    const f = stopRef.current;
    stopRef.current = null;
    if (!f) return "";
    try {
      return await f();
    } finally {
      setState("idle");
    }
  }, []);

  return { level, state, start, stop };
}

/* ---------------- small pieces ---------------- */
function MicButton({ state, level, onClick, size = "big", disabled }: {
  state: string; level: number; onClick: () => void; size?: "big" | "small"; disabled?: boolean;
}) {
  const listening = state === "listening";
  return (
    <button
      className={`mic mic-${size} ${listening ? "is-on" : ""}`}
      onClick={onClick}
      disabled={disabled || state === "transcribing"}
      aria-label={listening ? "Stop listening" : "Start speaking"}
      style={{ ["--lvl" as string]: String(level) }}
    >
      <span className="mic-ring" />
      {listening ? (
        <svg viewBox="0 0 24 24" width="40%" height="40%"><rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" /></svg>
      ) : (
        <svg viewBox="0 0 24 24" width="44%" height="44%" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round">
          <rect x="9" y="3" width="6" height="11" rx="3" fill="currentColor" stroke="none" />
          <path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7" />
        </svg>
      )}
    </button>
  );
}

function Transcript({ text, heard }: { text: string; heard: Heard[] }) {
  const parts: JSX.Element[] = [];
  let at = 0;
  [...heard].sort((a, b) => a.start - b.start).forEach((h, i) => {
    if (h.start < at || h.end > text.length) return;
    parts.push(<span key={`t${i}`}>{text.slice(at, h.start)}</span>);
    parts.push(
      <mark key={`m${i}`} className={`hl hl-${h.step}`} title={h.label_en}>
        {text.slice(h.start, h.end)}
      </mark>,
    );
    at = h.end;
  });
  parts.push(<span key="end">{text.slice(at)}</span>);
  return <p className="transcript">{parts}</p>;
}

function ago(ts?: number | null) {
  if (!ts) return "";
  const m = Math.round((Date.now() / 1000 - ts) / 60);
  if (m < 1) return "just now";
  if (m < 60) return `${m} min ago`;
  return `${Math.round(m / 60)} h ago`;
}

/* ---------------- the script view ---------------- */
function ScriptView({ a, shared, onShare, sharing, text, engine }: {
  a: Analysis; shared: null | { added_labels: string[]; created: boolean }; onShare: () => void; sharing: boolean;
  text: string; engine: Engine;
}) {
  const m = a.match;
  const [tab, setTab] = useState<"guide" | "script" | "report">("guide");
  const stepLabel: Record<string, string> = Object.fromEntries(STEP_LABELS);
  const next = m?.steps.find((s) => s.state === "next");
  const verdict = m ? `Known scam script · step ${m.position} of ${m.total}`
    : a.risk === "high" ? "Clear warning signs" : a.risk === "caution" ? "Some warning signs" : "No usual scam signs";
  const rows = m ? m.steps : a.heard.map((h) => ({ type: h.step, state: "heard", evidence: h.evidence as string | null, is_new: false, added_at: 0 }));
  return (
    <section className="panel result">
      <div className="result-head">
        <div className={`verdict verdict-${a.risk}`}><span className="verdict-dot" />{verdict}</div>
        {m && <h2 className="script-name">{m.name}</h2>}
      </div>
      <nav className="subtabs">
        <button className={tab === "guide" ? "on" : ""} onClick={() => setTab("guide")}>What to do</button>
        {rows.length > 0 && <button className={tab === "script" ? "on" : ""} onClick={() => setTab("script")}>The script</button>}
        {a.risk !== "low" && <button className={tab === "report" ? "on" : ""} onClick={() => setTab("report")}>Report</button>}
      </nav>

      {tab === "guide" && (
        <div className="tab-body">
          {a.advice.say && a.risk !== "low" && <div className="say"><span>Say this now</span>{a.advice.say.text}</div>}
          {next && a.advice.prediction && (
            <div className="coming"><span>Likely next · {stepLabel[next.type]}</span>{a.advice.prediction.text}</div>
          )}
          <div className="advice" lang={a.language}>
            <div className="advice-head">
              <span>Spoken to you{voiceName(a.language) ? ` · ${voiceName(a.language)}` : ""}</span>
              <button className="link" onClick={() => speak(a.advice.speech, a.language)}>Hear again</button>
            </div>
            {a.advice.lines.filter((l) => l !== a.advice.prediction?.text).map((l, i) => <p key={i}>{l}</p>)}
            {!hasVoice(a.language) && a.language !== "en" && (
              <p className="note">No {LANG_NAME[a.language]} voice on this device, so the advice is shown as text. Microsoft Edge includes natural Hindi and Kannada voices.</p>
            )}
          </div>
          {a.risk !== "low" && (
            shared ? (
              <div className="shared">
                {shared.created ? "Shared. This new pattern now starts a script others will be warned about."
                  : shared.added_labels.length ? <>Shared. The script now includes <strong>{shared.added_labels.join(", ")}</strong>, so the next person is warned.</>
                    : "Shared. Your report is counted for the next person who hears this script."}
              </div>
            ) : (
              <div className="share">
                <StarBorder theme="light" onClick={onShare} disabled={sharing} color={C.saffron} trailColor={C.saffron}
                  backgroundColor={C.teal} textColor="#ffffff" borderColor="rgba(20,80,74,0.35)" radius={10} duration={3.2}
                  glow={0.7} hover="brighten" className="cta">
                  Share the pattern to warn others
                </StarBorder>
                <span className="fine">Only the steps are shared, never your words, number or amount.</span>
              </div>
            )
          )}
        </div>
      )}

      {tab === "script" && (
        <div className="tab-body">
          {m && (
            <>
              <p className="script-summary">{m.summary}</p>
              <p className="script-meta">
                {m.origin === "advisory" ? `From ${m.source}` : m.source}
                {m.reports_today > 0 && <> · <strong>{m.reports_today} {m.reports_today === 1 ? "report" : "reports"} today</strong>
                  {m.first_report && m.first_report.language !== a.language && <>, first in {LANG_NAME[m.first_report.language]} {ago(m.first_report.created_at)}</>}</>}
              </p>
              <div className="dna-compare">
                <div className="dna-row"><span className="dna-label">Script</span><Strip types={m.steps.map((x) => x.type)} newOnes={new Set(m.steps.filter((x) => x.is_new).map((x) => x.type))} /></div>
                <div className="dna-row"><span className="dna-label">Your call</span><Strip types={m.steps.map((x) => x.type)} present={new Set(a.heard.map((h) => h.step))} /></div>
              </div>
            </>
          )}
          <ol className="steps">
            {rows.map((s, i) => (
              <li key={`${s.type}-${i}`} className={`step step-${s.state}`} style={{ animationDelay: `${i * 60}ms` }}>
                <span className="step-num">{i + 1}</span>
                <div className="step-body">
                  <div className="step-title">
                    {stepLabel[s.type] || s.type}
                    {s.state === "here" && <span className="pill pill-here">You are here</span>}
                    {s.state === "next" && <span className="pill pill-next">Likely next</span>}
                    {s.is_new && <span className="pill pill-new">Added from a report {ago(s.added_at)}</span>}
                  </div>
                  {s.evidence && <div className="step-quote">“{s.evidence}”</div>}
                </div>
              </li>
            ))}
          </ol>
          {m && m.extra.length > 0 && !shared && (
            <div className="extra">
              <div className="extra-title">In your call, not yet in this script</div>
              {m.extra.map((e) => <div key={e.type} className="extra-row"><strong>{stepLabel[e.type]}</strong> <span className="step-quote">“{e.evidence}”</span></div>)}
            </div>
          )}
        </div>
      )}

      {tab === "report" && <ReportPanel text={text} lang={a.language} engine={engine} onClose={() => setTab("guide")} />}
    </section>
  );
}

const STEP_LABELS: [string, string][] = [
  ["authority", "Claims to be an official"],
  ["lure", "Offers a prize, refund or reward"],
  ["problem", "Says you're linked to a crime or a problem"],
  ["threat", "Threatens arrest, a case or a cut-off"],
  ["handoff", "Passes you to a 'senior officer'"],
  ["isolation", "Tells you to keep it secret and stay on the line"],
  ["video", "Moves you to a video call and keeps you on camera"],
  ["urgency", "Gives you a very short deadline"],
  ["personal_info", "Asks for Aadhaar, PAN or bank details"],
  ["remote_app", "Asks you to install an app or share your screen"],
  ["otp", "Asks for an OTP or PIN"],
  ["payment", "Demands money to 'verify' you or settle it"],
  ["callback", "Says they'll call back"],
];

/* ---------------- report Q&A ---------------- */
function ReportPanel({ text, lang, engine, onClose }: { text: string; lang: Lang; engine: Engine; onClose: () => void }) {
  const [rs, setRs] = useState<ReportState | null>(null);
  const [log, setLog] = useState<{ q: string; a: string }[]>([]);
  const [typed, setTyped] = useState("");
  const [copied, setCopied] = useState(false);
  const listener = useListener(engine, lang);

  useEffect(() => {
    api.reportStart(text, lang).then((s) => {
      setRs(s);
      if (s.question) speak(s.question, lang);
    });
  }, [text, lang]);

  const submit = async (answer: string) => {
    if (!rs || !rs.field || !answer.trim()) return;
    const q = rs.question || "";
    const next = await api.reportAnswer(rs, answer, lang);
    setLog((l) => [...l, { q, a: answer }]);
    setRs(next);
    setTyped("");
    if (next.question) speak(next.question, lang);
    else if (next.done) speak(next.done, lang);
  };

  const toggleMic = async () => {
    if (listener.state === "listening") submit(await listener.stop());
    else listener.start();
  };

  return (
    <section className="tab-body report" data-close={String(Boolean(onClose))}>
      <p className="fine">AAWAZ asks only what the 1930 helpline and cybercrime.gov.in will ask. It does not file anything for you.</p>
      <ol className="qa">
        {rs && Object.entries(rs.slots).filter(([k]) => !log.length && k).map(([k, v]) => (
          <li key={k} className="qa-row qa-pre"><span className="qa-q">From your description: {k === "number" ? "caller's number" : k}</span><span className="qa-a">{v}</span></li>
        ))}
        {log.map((x, i) => (
          <li key={i} className="qa-row"><span className="qa-q">{x.q}</span><span className="qa-a">{x.a}</span></li>
        ))}
      </ol>
      {rs?.question && (
        <div className="ask" lang={lang}>
          <p className="ask-q">{rs.retry ? "Sorry, I didn't catch that. " : ""}{rs.question}</p>
          <div className="ask-row">
            {engine !== "none" && <MicButton size="small" state={listener.state} level={listener.level} onClick={toggleMic} />}
            <input value={typed} onChange={(e) => setTyped(e.target.value)} onKeyDown={(e) => e.key === "Enter" && submit(typed)}
              placeholder="Or type the answer" />
            <button className="btn" onClick={() => submit(typed)}>Next</button>
          </div>
        </div>
      )}
      {rs?.report && (
        <div className="final">
          <p lang={lang}>{rs.done}</p>
          <pre className="report-text">{rs.report}</pre>
          <div className="actions">
            <a className="btn btn-primary" href="tel:1930">Call 1930</a>
            <button className="btn" onClick={() => { navigator.clipboard.writeText(rs.report || ""); setCopied(true); }}>
              {copied ? "Copied" : "Copy report"}
            </button>
            <a className="btn" href="https://cybercrime.gov.in" target="_blank" rel="noreferrer">cybercrime.gov.in</a>
            {!rs.money_lost && (
              <a className="btn" href="https://sancharsaathi.gov.in" target="_blank" rel="noreferrer">Sanchar Saathi (Chakshu)</a>
            )}
          </div>
        </div>
      )}
    </section>
  );
}

/* ---------------- Scam DNA: scripts as step strips, reports aligned beneath ---------------- */
const STEP_COLOR: Record<string, string> = {
  authority: "#3b6e8f", lure: "#7a6a9c", problem: "#a36a3a", threat: "#b4472f", handoff: "#6f7d3a",
  isolation: "#8c3b5e", video: "#c2410c", urgency: "#b8860b", personal_info: "#4f7f7a", remote_app: "#5b5f9e",
  otp: "#2f6e9e", payment: "#9b2c2c", callback: "#8b948f",
};
const SHORT: Record<string, string> = {
  authority: "Official", lure: "Prize", problem: "Crime", threat: "Threat", handoff: "Senior", isolation: "Secret",
  video: "Video", urgency: "Deadline", personal_info: "Details", remote_app: "App", otp: "OTP", payment: "Money", callback: "Call back",
};

function Strip({ types, present, newOnes }: { types: string[]; present?: Set<string>; newOnes?: Set<string> }) {
  return (
    <div className="dna">
      {types.map((t, i) => {
        const on = !present || present.has(t);
        return (
          <span key={i} className={`gene ${on ? "on" : "off"} ${newOnes?.has(t) ? "fresh" : ""}`}
            title={STEP_LABELS.find(([k]) => k === t)?.[1]}>
            {SHORT[t]}
          </span>
        );
      })}
    </div>
  );
}

function Network({ scripts }: { scripts: ScriptSummary[] }) {
  const reported = scripts.filter((s) => s.recent.length);
  const order = [...reported, ...scripts.filter((s) => !s.recent.length)];
  return (
    <section className="panel network">
      <h2>Scam DNA</h2>
      <p className="fine">
        Each script is a sequence of steps. Every report is lined up under the script it matched, step for step, whatever
        language it was told in. Steps added by reports are outlined in amber.
      </p>
      <ul className="net-list">
        {order.map((s) => {
          const types = s.steps.map((x) => x.type);
          const fresh = new Set(s.steps.filter((x) => x.source === "reported").map((x) => x.type));
          return (
            <li key={s.id}>
              <div className="net-name">
                {s.name}
                {s.reports_today > 0 && <span className="pill pill-count">{s.reports_today} today</span>}
                {s.languages.map((l) => <span key={l} className="pill pill-lang">{LANG_NAME[l]}</span>)}
                {s.origin === "reported" && <span className="pill pill-new">From reports</span>}
              </div>
              <div className="dna-row"><span className="dna-label">Script</span><Strip types={types} newOnes={fresh} /></div>
              {s.recent.map((r, i) => (
                <div className="dna-row report-row" key={i} style={{ animationDelay: `${i * 60}ms` }}>
                  <span className="dna-label">{LANG_NAME[r.language]} · {ago(r.created_at)}</span>
                  <Strip types={types} present={new Set(r.sequence)} />
                </div>
              ))}
            </li>
          );
        })}
      </ul>
    </section>
  );
}

/* ---------------- scam drill: AAWAZ plays the caller ---------------- */
type DrillLog = { step: string; line: string; reply: string; j: Judgement };

function Drill({ scripts, engine }: { scripts: ScriptSummary[]; engine: Engine }) {
  const [scriptId, setScriptId] = useState("digital-arrest");
  const [lang, setLang] = useState<"hi" | "en">("hi");
  const [d, setD] = useState<DrillScript | null>(null);
  const [phase, setPhase] = useState<"pick" | "ringing" | "talking" | "over">("pick");
  const [idx, setIdx] = useState(0);
  const [log, setLog] = useState<DrillLog[]>([]);
  const [typed, setTyped] = useState("");
  const [busy, setBusy] = useState(false);
  const listener = useListener(engine === "whisper" && lang === "hi" ? "whisper" : engine, lang);

  const begin = async () => {
    const s = await api.drill(scriptId, lang);
    setD(s);
    setIdx(0);
    setLog([]);
    setPhase("ringing");
  };
  const say = (i: number, s = d) => s && s.turns[i] && speak(s.turns[i].line, lang);
  const answerCall = () => { setPhase("talking"); say(0); };

  const reply = async (text: string, hangUp = false) => {
    if (!d || busy) return;
    const turn = d.turns[idx];
    setBusy(true);
    const j: Judgement = hangUp
      ? { verdict: "safe", feedback: lang === "hi" ? "फोन काटना सबसे सुरक्षित जवाब है।" : "Hanging up is the safest answer there is.", cost: null, end: true }
      : await api.judge(turn.step, text, lang);
    const entry = { step: turn.step, line: turn.line, reply: hangUp ? "(hung up)" : text, j };
    setLog((l) => [...l, entry]);
    setTyped("");
    setBusy(false);
    if (j.end || idx + 1 >= d.turns.length) {
      setPhase("over");
      stopSpeaking();
      return;
    }
    setIdx(idx + 1);
    speak(j.feedback, lang, () => say(idx + 1));
  };

  const mic = async () => {
    if (listener.state === "listening") reply(await listener.stop());
    else { stopSpeaking(); listener.start(); }
  };

  const last = log[log.length - 1];
  const stoppedAt = last && last.j.verdict === "safe" ? log.length : null;
  const lostAt = last && last.j.cost ? log.length : null;
  const stepName = (t: string) => STEP_LABELS.find(([k]) => k === t)?.[1] || t;

  return (
    <section className="panel drill">
      {phase === "pick" && (
        <>
          <h2>Practise a scam call</h2>
          <p className="script-summary">
            AAWAZ calls you as the scammer, following a real script, including steps people reported today. Answer out
            loud as you would on a real call. Families can run this with their parents before a real call ever comes.
          </p>
          <div className="drill-pick">
            <label className="select"><span>Script</span>
              <select value={scriptId} onChange={(e) => setScriptId(e.target.value)}>
                {scripts.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
            </label>
            <label className="select"><span>Caller speaks</span>
              <select value={lang} onChange={(e) => setLang(e.target.value as "hi" | "en")}>
                <option value="hi">हिंदी</option>
                <option value="en">English</option>
              </select>
            </label>
            <StarBorder theme="light" onClick={begin} color={C.saffron} trailColor={C.saffron} backgroundColor={C.teal}
              textColor="#ffffff" borderColor="rgba(20,80,74,0.35)" radius={10} duration={3.2} glow={0.7} className="cta">
              Start the call
            </StarBorder>
          </div>
        </>
      )}

      {phase === "ringing" && d && (
        <div className="phone ringing">
          <div className="phone-caller">+91 98XXX X4417</div>
          <div className="phone-sub">Incoming call · Unknown number</div>
          <div className="phone-actions">
            <button className="round round-red" onClick={() => { setPhase("over"); setLog([]); }}>Decline</button>
            <button className="round round-green" onClick={answerCall}>Answer</button>
          </div>
        </div>
      )}

      {phase === "talking" && d && (
        <div className="phone">
          <div className="phone-caller">"Inspector Rajesh Sharma"</div>
          <div className="phone-sub">Step {idx + 1} of {d.turns.length} · {d.turns[idx].label}{d.turns[idx].learned ? " · learned from a report" : ""}</div>
          <ol className="convo">
            {log.map((x, i) => (
              <li key={i}>
                <div className="bubble them" lang={lang}>{x.line}</div>
                <div className={`bubble you v-${x.j.verdict}`} lang={lang}>{x.reply}</div>
                <div className={`judge v-${x.j.verdict}`} lang={lang}>{x.j.feedback}</div>
              </li>
            ))}
            <li><div className="bubble them now" lang={lang}>{d.turns[idx].line}
              <button className="link" onClick={() => say(idx)}>Hear again</button></div></li>
          </ol>
          <div className="ask-row">
            {engine !== "none" && <MicButton size="small" state={listener.state} level={listener.level} onClick={mic} disabled={busy} />}
            <input value={typed} onChange={(e) => setTyped(e.target.value)} onKeyDown={(e) => e.key === "Enter" && reply(typed)}
              placeholder="Answer out loud, or type it" lang={lang} />
            <button className="btn" onClick={() => reply(typed)} disabled={busy || !typed.trim()}>Reply</button>
            <button className="round round-red small" onClick={() => reply("", true)} title="Hang up">Hang up</button>
          </div>
        </div>
      )}

      {phase === "over" && (
        <div className="drill-result">
          {log.length === 0 ? (
            <h2>You declined an unknown caller. That works too.</h2>
          ) : stoppedAt ? (
            <>
              <div className="verdict verdict-low"><span className="verdict-dot" />Safe</div>
              <h2>You stopped the scam at step {stoppedAt} of {d?.turns.length}.</h2>
              <p className="script-summary">They never got to: {d?.turns.slice(stoppedAt).map((t) => stepName(t.step).toLowerCase()).join(", ") || "nothing left"}.</p>
            </>
          ) : lostAt ? (
            <>
              <div className="verdict verdict-high"><span className="verdict-dot" />Caught at step {lostAt}</div>
              <h2>{last.j.cost}</h2>
              <p className="script-summary">The moment to hang up was earlier. Here's where each answer took the call:</p>
            </>
          ) : (
            <>
              <div className="verdict verdict-caution"><span className="verdict-dot" />Stayed on to the end</div>
              <h2>You stayed on the line through the whole script.</h2>
            </>
          )}
          {log.length > 0 && (
            <ol className="steps">
              {log.map((x, i) => (
                <li key={i} className={`step ${x.j.verdict === "safe" ? "step-here" : x.j.verdict === "comply" ? "step-next" : "step-heard"}`}>
                  <span className="step-num">{i + 1}</span>
                  <div className="step-body">
                    <div className="step-title">{stepName(x.step)}</div>
                    <div className="step-quote" lang={lang}>You said: “{x.reply}”</div>
                  </div>
                </li>
              ))}
            </ol>
          )}
          <div className="actions"><button className="btn btn-primary" onClick={() => setPhase("pick")}>Practise again</button></div>
        </div>
      )}
    </section>
  );
}

/* ---------------- app ---------------- */
export default function App() {
  const [lang, setLang] = useState<Lang | "auto">("auto");
  const [engine, setEngine] = useState<Engine>("none");
  const [text, setText] = useState("");
  const [typing, setTyping] = useState(false);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [busy, setBusy] = useState(false);
  const [shared, setShared] = useState<null | { added_labels: string[]; created: boolean }>(null);
  const [sharing, setSharing] = useState(false);
  const [reporting, setReporting] = useState(false);
  const [scripts, setScripts] = useState<ScriptSummary[]>([]);
  const [reportsToday, setReportsToday] = useState(0);
  const [error, setError] = useState("");
  const [mode, setMode] = useState<"check" | "drill" | "dna">("check");
  const [live, setLive] = useState(false);
  const [gpuFailed, setGpuFailed] = useState(() => !("gpu" in navigator));
  const listener = useListener(engine, lang);
  const liveTimer = useRef<number>();

  const refreshNetwork = () => api.scripts().then((r) => { setScripts(r.scripts); setReportsToday(r.reports_today); });
  useEffect(() => {
    const t = window.setInterval(() => { if (document.visibilityState === "visible") refreshNetwork(); }, 5000);
    return () => window.clearInterval(t);
  }, []);

  useEffect(() => {
    refreshNetwork();
    api.health().then((h) => {
      if (h.whisper) setEngine("whisper");
      else if (browserRecognitionSupported()) setEngine("browser");
    }).catch(() => browserRecognitionSupported() && setEngine("browser"));
    if ("speechSynthesis" in window) speechSynthesis.getVoices();
  }, []);

  // Kannada through Whisper is weak, so prefer the browser's recogniser for it when available.
  // Live coaching needs words as they're spoken, so it uses the browser's streaming recogniser.
  const effectiveEngine: Engine =
    (lang === "kn" || live) && engine === "whisper" && browserRecognitionSupported() ? "browser" : engine;
  const effListener = useListener(effectiveEngine, lang);
  const L = effectiveEngine === engine ? listener : effListener;

  const finalize = async (t: string, hint?: Lang) => {
    if (!t.trim()) return;
    setBusy(true);
    setError("");
    try {
      const a = await api.analyze(t, hint || (lang === "auto" ? undefined : lang));
      setAnalysis(a);
      setShared(null);
      setReporting(false);
      if (!live) speak(a.advice.speech, a.language);
    } catch (e) {
      setError("Couldn't analyse that. Is the AAWAZ server running?");
    } finally {
      setBusy(false);
    }
  };

  const toggleMic = async () => {
    if (L.state === "listening") {
      try {
        const t = await L.stop();
        setText(t);
        await finalize(t);
      } catch {
        setError("Couldn't transcribe that recording. Try again, or type it.");
      }
    } else {
      setText("");
      setAnalysis(null);
      setShared(null);
      setReporting(false);
      try {
        await L.start((interim) => {
          setText(interim);
          window.clearTimeout(liveTimer.current);
          liveTimer.current = window.setTimeout(() => {
            api.analyze(interim, lang === "auto" ? undefined : lang).then((a) => setAnalysis(a)).catch(() => {});
          }, 700);
        });
      } catch {
        setError("Microphone access was blocked. Allow it in the browser, or type what happened.");
      }
    }
  };

  const share = async () => {
    if (!text) return;
    setSharing(true);
    const r = await api.share(text, analysis?.language);
    setShared({ added_labels: r.added_labels, created: r.created });
    setAnalysis(r.analysis);
    setSharing(false);
    refreshNetwork();
  };

  const newConversation = () => {
    stopSpeaking();
    setText("");
    setAnalysis(null);
    setShared(null);
    setReporting(false);
    setTyping(false);
    refreshNetwork();
  };

  const status =
    L.state === "listening" && live ? "Following the call live. The script fills in as they talk."
      : L.state === "listening" ? "Listening. Tap again when you're done."
      : L.state === "transcribing" ? "Turning your words into text on this computer…"
        : busy ? "Checking it against known scripts…"
          : effectiveEngine === "none" ? "Speech isn't available in this browser. Type what happened instead."
            : "Tap and tell me what the caller said, the way you'd tell family.";

  return (
    <div className="page">
      <header className="top">
        <div className="brand">
          <div className="hero-field">
            {!gpuFailed && (
              <ShapeWaves text="Aawaz" fontFamily='"Newsreader", Georgia, serif' fontWeight={600} textSize={0.78}
                shapes="mixed" cellSize={7} dotSize={0.7} color={C.tealSoft} hoverColor={C.saffron}
                backgroundColor={C.paper} speed={0.6} scale={1.2} brightness={0.45} fade={0.18} glow={0}
                splashRadius={34} splashStrength={0.5} intro introDuration={1.4} onError={() => setGpuFailed(true)} />
            )}
            {gpuFailed && <span className="wordmark">Aawaz</span>}
          </div>
        </div>
        <nav className="tabs">
          <button className={mode === "check" ? "on" : ""} onClick={() => setMode("check")}>Check a call</button>
          <button className={mode === "drill" ? "on" : ""} onClick={() => { stopSpeaking(); setMode("drill"); refreshNetwork(); }}>Practise</button>
          <button className={mode === "dna" ? "on" : ""} onClick={() => { stopSpeaking(); setMode("dna"); refreshNetwork(); }}>Scam DNA</button>
        </nav>
        <div className="controls">
          <label className="select" title="The language you'll speak in">
            <select value={lang} onChange={(e) => setLang(e.target.value as Lang | "auto")}>
              <option value="auto">Detect automatically</option>
              <option value="hi">हिंदी (Hindi)</option>
              <option value="en">English</option>
              <option value="kn">ಕನ್ನಡ (Kannada)</option>
            </select>
          </label>
          <button className="btn" onClick={newConversation}>New</button>
        </div>
      </header>

      {mode === "drill" ? (
        <main className="grid single"><Drill scripts={scripts} engine={engine} /></main>
      ) : mode === "dna" ? (
        <main className="grid single"><Network scripts={scripts} /></main>
      ) : (
      <main className="grid">
        <section className="panel speak">
          <h1>What happened on the call?</h1>
          <div className="mic-wrap">
            <MicButton state={L.state} level={L.level} onClick={toggleMic} disabled={effectiveEngine === "none" || busy} />
            <p className="status">{status}</p>
            {browserRecognitionSupported() && (
              <label className="live">
                <input type="checkbox" checked={live} onChange={(e) => setLive(e.target.checked)} disabled={L.state === "listening"} />
                <span>The call is on speaker right now: follow it live and tell me what to say (silently)</span>
              </label>
            )}
            {(L.state !== "idle" || busy || analysis) && (
              <div className="pipeline">
                <CallChip icon="terminal" name="listen" argument={live ? "live" : "mic"} size={30} radius={8}
                  status={L.state === "listening" ? "running" : text ? "done" : "idle"} expectedMs={8000} {...CHIP} />
                <CallChip icon="file" name="transcribe" argument={effectiveEngine === "whisper" ? "whisper" : "browser"} size={30} radius={8}
                  status={L.state === "transcribing" ? "running" : text && L.state !== "listening" ? "done" : "idle"} expectedMs={4000} {...CHIP} />
                <CallChip icon="search" name="match" argument={`${scripts.length} scripts`} size={30} radius={8}
                  status={busy ? "running" : analysis && L.state !== "listening" ? "done" : "idle"} expectedMs={600} {...CHIP} />
              </div>
            )}
            <p className="engine">
              {effectiveEngine === "whisper" ? "Speech recognised on this computer (faster-whisper)" :
                effectiveEngine === "browser" ? "Speech recognised by your browser" : ""}
            </p>
          </div>

          {text && !typing && (
            <div className="heard-block">
              <div className="label-row"><span>You said</span>{analysis?.language && <span className="lang-tag">{LANG_LABEL[analysis.language]}</span>}</div>
              <Transcript text={text} heard={analysis?.heard || []} />
            </div>
          )}

          {typing ? (
            <div className="typed">
              <textarea value={text} onChange={(e) => setText(e.target.value)} rows={5} placeholder="He said he was from…" />
              <div className="actions">
                <button className="btn btn-primary" onClick={() => { setTyping(false); finalize(text); }}>Check it</button>
                <button className="link" onClick={() => setTyping(false)}>Cancel</button>
              </div>
            </div>
          ) : (
            <button className="link" onClick={() => setTyping(true)}>Type it instead</button>
          )}

          <div className="examples">
            <div className="label-row"><span>Or try an example</span></div>
            {EXAMPLES.map((ex) => (
              <button key={ex.title} className="example" onClick={() => { setText(ex.text); setTyping(false); finalize(ex.text, ex.lang); }}>
                {ex.title}
              </button>
            ))}
          </div>
          {error && <p className="error">{error}</p>}
        </section>

        {analysis && (analysis.heard.length > 0 || L.state === "idle") ? (
          <ScriptView key={text} a={analysis} shared={shared} onShare={share} sharing={sharing} text={text} engine={effectiveEngine} />
        ) : (
          <section className="panel empty">
            <h2>How it works</h2>
            <ol className="how">
              <li><strong>Tell it what happened</strong><span>In Hindi, English or Kannada, the way you'd tell family.</span></li>
              <li><strong>See where you are in the scam</strong><span>Your call is matched step by step to scripts other people reported.</span></li>
              <li><strong>Hear what comes next, and what to say</strong><span>Before the caller gets there.</span></li>
            </ol>
            <p className="fine">{scripts.length} scripts known · {reportsToday} reports today</p>
          </section>
        )}
      </main>
      )}

      <footer className="foot">
        <span>AAWAZ never records the call itself. You tell it what happened. Only anonymous step patterns are shared, and only if you choose to.</span>
        <span>Lost money? Call <a href="tel:1930">1930</a> now.</span>
      </footer>
    </div>
  );
}
