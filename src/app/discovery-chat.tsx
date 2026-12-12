"use client";

import { FormEvent, useCallback, useEffect, useRef, useState } from "react";

type Citation = { source: string; quote: string; url: string; linkKind?: string; linkLabel?: string };
type Evidence = { source: string; excerpt: string; url: string; linkKind?: string; linkLabel?: string };
type Result = { answer: string; claims?: { text: string; sources: Citation[] }[]; evidence: Evidence[]; mode: "ai-grounded" | "retrieval" };
const suggestions = [
  "What do customers expect after a booking is complete?",
  "How do people decide a home service is needed, and when?",
  "Who do people turn to for recommendations or another service?",
  "Why do people say they did or did not book again?",
  "What do people do outside the app when they need a service?",
  "What themes distinguish people who return from those who do not?",
  "How do themes differ by service, city, household, or discovery source?",
  "What unmet needs emerge across public conversations?",
  "How can these themes be tested against 90-day repeat booking?",
];

const sourceName: Record<string, string> = { google_play: "Google Play Store", apple_app_store: "Apple App Store", reddit: "Reddit" };

export default function DiscoveryChat({ compact = false }: { compact?: boolean }) {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [focused, setFocused] = useState(false);
  const [showAllSuggestions, setShowAllSuggestions] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const ask = useCallback(async (value: string) => {
    const clean = value.trim();
    if (!clean || busy) return;
    setQuestion(clean);
    setFocused(true);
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
  }, [busy]);

  useEffect(() => {
    const handleSuggestedQuestion = (event: Event) => {
      const suggestedQuestion = (event as CustomEvent<string>).detail;
      if (suggestedQuestion) void ask(suggestedQuestion);
      document.getElementById("ask")?.scrollIntoView({ behavior: "smooth", block: "center" });
    };
    window.addEventListener("uc-discovery-question", handleSuggestedQuestion);
    return () => window.removeEventListener("uc-discovery-question", handleSuggestedQuestion);
  }, [ask]);

  useEffect(() => {
    if (!focused) return;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.body.style.overflow = previousOverflow; };
  }, [focused]);

  useEffect(() => {
    if (focused) inputRef.current?.focus();
  }, [focused]);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void ask(question);
  }

  function returnToDiscovery() {
    setFocused(false);
    setQuestion("");
    setResult(null);
    setError("");
    setShowAllSuggestions(false);
  }

  const Wrapper = compact ? "div" : "section";
  const visibleSuggestions = showAllSuggestions ? suggestions : suggestions.slice(0, compact ? 3 : suggestions.length);
  const sourceNameFor = (source: string) => sourceName[source] ?? source;
  const composer = <form className="ask-form" onSubmit={submit}>
    {!compact ? <label htmlFor="discovery-question">Your research question</label> : null}
    <div className="ask-input-row"><input ref={inputRef} id="discovery-question" value={question} onChange={(event) => setQuestion(event.target.value)} maxLength={400} placeholder={focused ? "Ask a follow-up question…" : "Ask anything about Urban Company home services…"} /><button type="submit" disabled={busy || !question.trim()} aria-label="Ask the discovery engine">{busy ? "Thinking…" : focused ? "Send" : "Ask"}<span>↗</span></button></div>
  </form>;
  const answer = result?.claims?.length ? <ul className="ask-claims">{result.claims.map((claim, index) => <li key={`${claim.text.slice(0, 32)}-${index}`}><p>{claim.text}</p><div className="claim-citations">{claim.sources.map((item, sourceIndex) => <div className="claim-citation" key={`${item.source}-${sourceIndex}`}><blockquote>“{item.quote}”</blockquote><a href={item.url} target="_blank" rel="noreferrer">{sourceNameFor(item.source)} ↗</a></div>)}</div></li>)}</ul> : result ? <p className="ask-answer">{result.answer}</p> : null;

  return <Wrapper className={compact ? "hero-chat" : "wrap section ask-section"} id="ask">
    {focused ? <div className="chat-focus-shell">
      <header className="chat-focus-header"><button type="button" onClick={returnToDiscovery}>← <span>Back to discovery</span></button><a href="#top" onClick={returnToDiscovery} className="chat-focus-brand"><span className="brand-mark"><i /><i /><i /><i /></span>UC <b>Discovery Engine</b></a><span className="chat-focus-label">SOURCE-LINKED CHAT</span></header>
      <div className="chat-focus-messages" aria-live="polite"><div className="chat-user-turn"><div className="chat-user-bubble">{question}</div></div><section className="chat-answer-card"><div className="answer-kicker"><span className="answer-spark">✳</span>{result?.mode === "ai-grounded" ? "AI DISCOVERY RESPONSE" : "EXPLORING PUBLIC EVIDENCE"}</div>{busy ? <div className="chat-thinking"><span className="thinking-dot" />Finding relevant excerpts and preparing a source-linked answer…</div> : error ? <p className="ask-error" role="alert">{error}</p> : answer}
        {!busy && !error && result?.evidence.length ? <details className="chat-sources"><summary>Explore {result.evidence.length} supporting excerpts</summary><div className="ask-evidence-list">{result.evidence.map((item, index) => <article key={`${item.source}-${index}`}><div><b>{sourceNameFor(item.source)}</b></div><p>“{item.excerpt}”</p><a href={item.url} target="_blank" rel="noreferrer" aria-label={`Open ${sourceNameFor(item.source)}`}>Open source ↗</a></article>)}</div></details> : null}
      </section>
      {!busy && !error ? <div className="chat-followups"><span>Explore another research question</span><div>{suggestions.filter((item) => item !== question).slice(0, 3).map((item) => <button key={item} type="button" onClick={() => void ask(item)}>{item}</button>)}</div></div> : null}</div>
      <div className="chat-focus-composer">{composer}<p>Answers link back to the public excerpts behind each theme.</p></div>
    </div> : <div className="ask-panel">
      {!compact ? <div className="section-heading"><div><p className="eyebrow">ASK THE EVIDENCE</p><h2>Explore a question in your own words.</h2></div><p className="section-aside">Ask a question, then inspect the exact public excerpts and source platforms behind the response.</p></div> : null}
      {composer}
      <div className="ask-suggestions" aria-label="Suggested research questions">{visibleSuggestions.map((item) => <button key={item} type="button" onClick={() => void ask(item)} disabled={busy}>{item}</button>)}{compact && !showAllSuggestions ? <button className="ask-more-prompts" type="button" onClick={() => setShowAllSuggestions(true)}>More research questions +</button> : null}</div>
      {error ? <p className="ask-error" role="alert">{error}</p> : null}
      <p className="ask-foot">Ask natural-language questions and follow each answer to its public source excerpt.</p>
    </div>}
  </Wrapper>;
}
