import type { Lang } from "./api";

const BCP: Record<Lang, string> = { en: "en-IN", hi: "hi-IN", kn: "kn-IN" };

// ---------- Speaking back (browser speech synthesis) ----------
export function hasVoice(lang: Lang): boolean {
  if (!("speechSynthesis" in window)) return false;
  return speechSynthesis.getVoices().some((v) => v.lang.toLowerCase().startsWith(lang));
}

// Rank installed voices: neural "Natural/Online" voices (Edge: Swara, Neerja, Sapna...) sound human;
// Google voices (Chrome) come next; anything else is the robotic fallback.
function voiceScore(v: SpeechSynthesisVoice, lang: Lang): number {
  const name = v.name.toLowerCase();
  const l = v.lang.toLowerCase().replace("_", "-");
  if (!l.startsWith(lang)) return -1;
  let score = 0;
  if (l === BCP[lang].toLowerCase()) score += 20;
  if (/natural|neural|online/.test(name)) score += 100;
  if (/google/.test(name)) score += 60;
  if (/swara|neerja|sapna|prabhat|madhur|gagan|aarohi|ananya/.test(name)) score += 15;
  if (/female|swara|neerja|sapna|aarohi|ananya/.test(name)) score += 5;
  if (!v.localService) score += 3;
  return score;
}

export function bestVoice(lang: Lang): SpeechSynthesisVoice | null {
  if (!("speechSynthesis" in window)) return null;
  let best: SpeechSynthesisVoice | null = null;
  let top = -1;
  for (const v of speechSynthesis.getVoices()) {
    const sc = voiceScore(v, lang);
    if (sc > top) { top = sc; best = v; }
  }
  return best;
}

export function voiceName(lang: Lang): string {
  return bestVoice(lang)?.name.replace(/^Microsoft /, "").replace(/ - .*$/, "") || "";
}

export function speak(text: string, lang: Lang, onEnd?: () => void): boolean {
  if (!("speechSynthesis" in window)) return false;
  speechSynthesis.cancel();
  const voice = bestVoice(lang);
  if (!voice && lang !== "en") return false;
  // Sentence by sentence: neural voices phrase better, and long utterances can get cut off.
  const parts = text.match(/[^.!?।]+[.!?।]?/g)?.map((x) => x.trim()).filter(Boolean) || [text];
  parts.forEach((part, i) => {
    const u = new SpeechSynthesisUtterance(part);
    u.lang = BCP[lang];
    if (voice) u.voice = voice;
    u.rate = /natural|neural|online/i.test(voice?.name || "") ? 1 : 0.95;
    u.pitch = 1;
    if (i === parts.length - 1) u.onend = () => onEnd?.();
    speechSynthesis.speak(u);
  });
  return true;
}

export function stopSpeaking() {
  if ("speechSynthesis" in window) speechSynthesis.cancel();
}

// ---------- Listening: browser speech recognition (live, used when on-device Whisper isn't available) ----------
type SR = {
  lang: string; continuous: boolean; interimResults: boolean; start(): void; stop(): void;
  onresult: ((e: any) => void) | null; onend: (() => void) | null; onerror: ((e: any) => void) | null;
};

export function browserRecognitionSupported(): boolean {
  return Boolean((window as any).SpeechRecognition || (window as any).webkitSpeechRecognition);
}

export function startBrowserRecognition(lang: Lang | "auto", onText: (text: string, final: boolean) => void, onEnd: () => void) {
  const Ctor = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
  const rec: SR = new Ctor();
  rec.lang = lang === "auto" ? "en-IN" : BCP[lang];
  rec.continuous = true;
  rec.interimResults = true;
  let finalText = "";
  rec.onresult = (e: any) => {
    let interim = "";
    for (let i = e.resultIndex; i < e.results.length; i++) {
      const r = e.results[i];
      if (r.isFinal) finalText += r[0].transcript + " ";
      else interim += r[0].transcript;
    }
    onText((finalText + interim).trim(), false);
  };
  rec.onerror = () => {};
  rec.onend = () => {
    onText(finalText.trim(), true);
    onEnd();
  };
  rec.start();
  return () => rec.stop();
}

// ---------- Listening: record audio for on-device Whisper, with a live level meter ----------
export async function startRecording(onLevel: (v: number) => void) {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
  const ctx = new AudioContext();
  const src = ctx.createMediaStreamSource(stream);
  const an = ctx.createAnalyser();
  an.fftSize = 512;
  src.connect(an);
  const buf = new Uint8Array(an.fftSize);
  let raf = 0;
  const tick = () => {
    an.getByteTimeDomainData(buf);
    let sum = 0;
    for (const b of buf) sum += ((b - 128) / 128) ** 2;
    onLevel(Math.min(1, Math.sqrt(sum / buf.length) * 4));
    raf = requestAnimationFrame(tick);
  };
  tick();
  const rec = new MediaRecorder(stream);
  const chunks: Blob[] = [];
  rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  rec.start(250);
  return () =>
    new Promise<Blob>((resolve) => {
      rec.onstop = () => {
        cancelAnimationFrame(raf);
        stream.getTracks().forEach((t) => t.stop());
        ctx.close();
        onLevel(0);
        resolve(new Blob(chunks, { type: rec.mimeType || "audio/webm" }));
      };
      rec.stop();
    });
}

// Level meter for browser recognition mode (recognition doesn't expose audio)
export async function levelOnly(onLevel: (v: number) => void) {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const ctx = new AudioContext();
    const an = ctx.createAnalyser();
    ctx.createMediaStreamSource(stream).connect(an);
    const buf = new Uint8Array(an.fftSize);
    let raf = 0;
    const tick = () => {
      an.getByteTimeDomainData(buf);
      let sum = 0;
      for (const b of buf) sum += ((b - 128) / 128) ** 2;
      onLevel(Math.min(1, Math.sqrt(sum / buf.length) * 4));
      raf = requestAnimationFrame(tick);
    };
    tick();
    return () => {
      cancelAnimationFrame(raf);
      stream.getTracks().forEach((t) => t.stop());
      ctx.close();
      onLevel(0);
    };
  } catch {
    return () => onLevel(0);
  }
}

if ("speechSynthesis" in window) speechSynthesis.onvoiceschanged = () => speechSynthesis.getVoices();
