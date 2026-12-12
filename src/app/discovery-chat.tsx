"use client";

import { FormEvent, useState } from "react";

type Citation = { source: string; quote: string; url: string; linkKind?: string; linkLabel?: string };
type Evidence = { source: string; excerpt: string; url: string; linkKind?: string; linkLabel?: string };
type Result = { answer: string; claims?: { text: string; sources: Citation[] }[]; evidence: Evidence[]; mode: "ai-grounded" | "retrieval" };
const suggestions = [
  "What friction do people describe after a service visit?",
  "What do reviews say about price transparency?",
  "What problems appear when customers seek support?",
  "Can public reviews tell us who booked again within 90 days?",
];

const sourceName: Record<string, string> = { google_play: "Google Play Store", apple_app_store: "Apple App Store", reddit: "Reddit" };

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
    <div className="section-heading"><div><p className="eyebrow">ASK THE EVIDENCE</p><h2>Explore a question in your own words.</h2></div><p className="section-aside">Ask a question, then inspect the exact public excerpts and source platforms behind the response.</p></div>
    <div className="ask-panel">
      <form className="ask-form" onSubmit={submit}>
        <label htmlFor="discovery-question">Your research question</label>
        <div className="ask-input-row"><input id="discovery-question" value={question} onChange={(event) => setQuestion(event.target.value)} maxLength={400} placeholder="e.g. What makes issue resolution difficult?" /><button type="submit" disabled={busy || !question.trim()}>{busy ? "Searching…" : "Ask the engine"}<span>↗</span></button></div>
      </form>
      <div className="ask-suggestions">{suggestions.map((item) => <button key={item} type="button" onClick={() => void ask(item)} disabled={busy}>{item}</button>)}</div>
      {error ? <p className="ask-error" role="alert">{error}</p> : null}
      {result ? <div className="ask-result" aria-live="polite"><div className="answer-kicker"><span className="answer-spark">✳</span>{result.mode === "ai-grounded" ? "AI DISCOVERY RESPONSE · SOURCE-LINKED" : "PUBLIC EVIDENCE RESULTS"}</div>{result.claims?.length ? <ul className="ask-claims">{result.claims.map((claim, index) => <li key={`${claim.text.slice(0,32)}-${index}`}><p>{claim.text}</p><div className="claim-citations">{claim.sources.map((source, sourceIndex) => <div className="claim-citation" key={`${source.source}-${sourceIndex}`}><blockquote>“{source.quote}”</blockquote><a href={source.url} target="_blank" rel="noreferrer">{sourceName[source.source] ?? source.source} ↗</a></div>)}</div></li>)}</ul> : <p className="ask-answer">{result.answer}</p>}
        {result.evidence.length ? <div className="ask-evidence"><h3>Related public excerpts ({result.evidence.length})</h3><div className="ask-evidence-list">{result.evidence.map((item, index) => <article key={`${item.source}-${index}`}><div><b>{sourceName[item.source] ?? item.source}</b></div><p>“{item.excerpt}”</p><a href={item.url} target="_blank" rel="noreferrer" aria-label={`Open ${sourceName[item.source] ?? item.source}`}>↗</a></article>)}</div></div> : null}
      </div> : null}
      <p className="ask-foot">Ask natural-language questions and follow each answer to its public source excerpt.</p>
    </div>
  </section>;
}
