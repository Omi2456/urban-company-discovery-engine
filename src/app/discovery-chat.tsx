"use client";

import { FormEvent, useState } from "react";

type Citation = { source: string; date: string; quote: string; url: string; linkKind?: string; linkLabel?: string };
type Evidence = { source: string; date: string; excerpt: string; url: string; linkKind?: string; linkLabel?: string };
type Result = { answer: string; claims?: { text: string; sources: Citation[] }[]; evidence: Evidence[]; mode: "ai-grounded" | "retrieval" };
const suggestions = [
  "What friction do people describe after a service visit?",
  "What do reviews say about price transparency?",
  "What problems appear when customers seek support?",
  "Can public reviews tell us who booked again within 90 days?",
];

const sourceName: Record<string, string> = { google_play: "Google Play", apple_app_store: "Apple App Store", reddit: "Reddit" };
const sourceDate = (date: string) => date ? new Date(date).toLocaleDateString("en-IN") : "Date not provided";
const citationLabel = (source: Citation) => source.linkKind === "listing" ? `${sourceName[source.source] ?? source.source} listing (review not individually linked)` : source.linkLabel || "Open source";

export default function DiscoveryChat() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask(value: string) {
    const clean = value.trim();
    if (!clean || busy) return;
    setQuestion(clean);
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: clean }) });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || "The question could not be processed.");
      setResult(payload as Result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "The question could not be processed.");
    } finally {
      setBusy(false);
    }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void ask(question);
  }

  return <section className="wrap section ask-section" id="ask">
    <div className="section-heading"><div><p className="eyebrow">ASK THE EVIDENCE</p><h2>Explore a question in your own words.</h2></div><p className="section-aside">Answers use only the published excerpts below. A source record is not a person, booking, or measure of prevalence.</p></div>
    <div className="ask-panel">
      <form className="ask-form" onSubmit={submit}>
        <label htmlFor="discovery-question">Your research question</label>
        <div className="ask-input-row"><input id="discovery-question" value={question} onChange={(event) => setQuestion(event.target.value)} maxLength={400} placeholder="e.g. What makes issue resolution difficult?" /><button type="submit" disabled={busy || !question.trim()}>{busy ? "Searching…" : "Ask the engine"}<span>↗</span></button></div>
      </form>
      <div className="ask-suggestions">{suggestions.map((item) => <button key={item} type="button" onClick={() => void ask(item)} disabled={busy}>{item}</button>)}</div>
      {error ? <p className="ask-error" role="alert">{error}</p> : null}
      {result ? <div className="ask-result" aria-live="polite"><div className="answer-kicker"><span className="answer-spark">✳</span>{result.mode === "ai-grounded" ? "AI ANSWER · CLICKABLE SOURCE CITATIONS" : "RETRIEVAL ANSWER · NO MODEL CLAIMS"}</div>{result.claims?.length ? <ul className="ask-claims">{result.claims.map((claim, index) => <li key={`${claim.text.slice(0,32)}-${index}`}><p>{claim.text}</p><div className="claim-citations">{claim.sources.map((source, sourceIndex) => <div className="claim-citation" key={`${source.source}-${source.date}-${sourceIndex}`}><blockquote>“{source.quote}”</blockquote><span>{sourceName[source.source] ?? source.source} · {sourceDate(source.date)}</span><a href={source.url} target="_blank" rel="noreferrer">{citationLabel(source)} ↗</a></div>)}</div></li>)}</ul> : <p className="ask-answer">{result.answer}</p>}
        {result.evidence.length ? <div className="ask-evidence"><h3>Retrieved public excerpts ({result.evidence.length})</h3><div className="ask-evidence-list">{result.evidence.map((item, index) => <article key={`${item.source}-${item.date}-${index}`}><div><b>{sourceName[item.source] ?? item.source}</b><span>{sourceDate(item.date)}</span></div><p>“{item.excerpt}”</p><a href={item.url} target="_blank" rel="noreferrer">{item.linkLabel || "Open source"} ↗</a>{item.linkKind === "listing" ? <small>App listing link; this review is not individually linked.</small> : null}</article>)}</div></div> : <p className="ask-empty">No matching excerpt was retrieved. Try a broader phrase.</p>}
      </div> : null}
      <p className="ask-foot">With a Groq key configured, the optional model summarizes retrieved excerpts. Exact excerpts and source links remain visible; unsupported answers fall back to retrieval.</p>
    </div>
  </section>;
}
