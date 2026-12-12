"use client";

import { useMemo, useState } from "react";
import data from "@/data/dashboard.json";
import DiscoveryChat from "./discovery-chat";

type Evidence = (typeof data.evidence)[number];

const sourceNames: Record<string, string> = {
  google_play: "Google Play Store",
  apple_app_store: "Apple App Store",
  reddit: "Reddit",
};

const stageNames: Record<string, string> = {
  need_recognition: "Need comes up",
  information_search: "Looking for options",
  provider_comparison: "Comparing providers",
  booking_decision: "Deciding to book",
  service_delivery: "Service takes place",
  payment: "Payment",
  post_service: "After the service",
  issue_resolution: "Issue or recovery",
  unknown: "Not clear from the post",
};

const frictionNames: Record<string, string> = {
  reliability_and_punctuality: "Reliability and punctuality",
  customer_support_and_recovery: "Support and issue recovery",
  price_transparency: "Price clarity",
  professional_quality: "Professional quality",
  trust_and_safety: "Trust and safety",
  scope_and_expectation_mismatch: "Scope and expectations",
  convenience_and_effort: "Convenience and effort",
  platform_usability: "App usability",
  household_planning: "Household planning",
  availability_and_matching: "Availability and matching",
  unknown: "Not stated",
};

const questions = [
  { id: "after", question: "What do customers expect once a booking is complete?", answer: `${data.findings.stageCounts.service_delivery} labelled stories focus on service delivery, ${data.findings.stageCounts.post_service} on what happened afterwards, and ${data.findings.stageCounts.issue_resolution} on resolving an issue. Together, they highlight expectations around dependable delivery, follow-through and recovery.`, evidence: ["post_service", "issue_resolution", "service_delivery"] },
  { id: "need", question: "How do customers decide a service is needed, and when?", answer: `The labelled stories capture both planned needs (${data.findings.triggerCounts.planned ?? 0}) and in-the-moment needs (${data.findings.triggerCounts.reactive ?? 0}). These moments give the team concrete prompts for exploring household triggers, timing and service context in interviews.`, evidence: ["need_recognition", "booking_decision"] },
  { id: "who", question: "Who or what do people turn to for the same or a different service?", answer: "Recommendation pathways are an important discovery lens. Search public posts for family, neighbours, local providers, WhatsApp groups and online recommendations, then inspect each excerpt to understand the context behind the choice.", evidence: [] },
  { id: "why_return", question: "How do people explain why they did or did not book again, in their own words?", answer: "The engine brings together first-person language about service quality, reliability, price clarity and issue resolution. These themes provide a focused starting point for interviews about what encouraged another booking or led someone to choose a different option.", evidence: [] },
  { id: "alternatives", question: "What do customers do outside the app when they need a service?", answer: "The discovery workflow surfaces alternatives mentioned in public conversations, including local providers and personal recommendations. Inspect each excerpt for context, then explore those paths in interviews.", evidence: [] },
  { id: "return", question: "What separates customers who return from customers who do not?", answer: "The strongest interview starting points are dependable service delivery, clear pricing and effective recovery when something goes wrong. Pair these themes with returner and non-returner interviews to understand how they relate to the 90-day journey.", evidence: [] },
  { id: "segments", question: "How do patterns vary by service category, city, household type and discovery source?", answer: "Compare public conversations by source and inspect the service and household context in each excerpt. Use these differences to shape focused interview prompts by city, category and household type.", evidence: ["category"] },
  { id: "opportunities", question: "Which unmet needs could be opportunity areas?", answer: `Reliability and punctuality (${data.findings.frictionCounts.reliability_and_punctuality ?? 0}) and support and recovery (${data.findings.frictionCounts.customer_support_and_recovery ?? 0}) are the leading labelled friction themes, followed by price clarity (${data.findings.frictionCounts.price_transparency ?? 0}). These signals point to three clear opportunity areas for deeper customer discovery.`, evidence: ["friction"] },
  { id: "metric", question: "Can public feedback quantify 90-day repeat booking?", answer: "Use this engine to discover and prioritize experience themes that may shape repeat booking. The next step is to connect those themes to 90-day booking-cohort analysis and customer interviews.", evidence: [] },
];

const featuredQuestions = [
  { title: "What makes a service visit feel reliable?", theme: "reliability_and_punctuality", prompt: "What do public posts say about reliability and punctuality during a home service?" },
  { title: "What do customers expect when plans change?", theme: "customer_support_and_recovery", prompt: "What do customers expect when a home-service booking needs support or recovery?" },
  { title: "How do people describe price clarity?", theme: "price_transparency", prompt: "What do public reviews say about price transparency and estimates?" },
] as const;

function askDiscoveryQuestion(question: string) {
  window.dispatchEvent(new CustomEvent("uc-discovery-question", { detail: question }));
}

function formatDate(value: string) {
  if (!value) return "Date not provided";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric" }).format(date);
}

function prettyLabel(value: string) {
  return value.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function SourceLink({ item }: { item: Evidence }) {
  return <a className="source-link" href={item.sourceUrl} target="_blank" rel="noreferrer" aria-label={`Open ${sourceNames[item.source] ?? item.source} source`}>↗</a>;
}

function EvidenceCard({ item }: { item: Evidence }) {
  const labels = item.labels;
  const quote = labels?.evidence_quote_valid && labels.evidence_quote ? labels.evidence_quote : item.excerpt;
  const tags = [labels?.journey_stage && labels.journey_stage !== "unknown" ? stageNames[labels.journey_stage] ?? prettyLabel(labels.journey_stage) : null,
    labels?.friction_theme && labels.friction_theme !== "unknown" ? frictionNames[labels.friction_theme] ?? prettyLabel(labels.friction_theme) : null,
    labels?.category && labels.category !== "unknown" ? `Service · ${prettyLabel(labels.category)}` : null,
    labels?.city && labels.city !== "unknown" ? `City · ${prettyLabel(labels.city)}` : null,
    labels?.household_context && labels.household_context !== "unknown" ? `Household · ${prettyLabel(labels.household_context)}` : null,
    labels?.recommendation_source && labels.recommendation_source !== "unknown" ? `Discovery · ${prettyLabel(labels.recommendation_source)}` : null].filter(Boolean);
  return <article className="evidence-card">
    <div className="evidence-meta"><span className={`source-dot ${item.source}`} />{sourceNames[item.source] ?? item.source.replaceAll("_", " ")}</div>
    <p className="quote">“{quote}”</p>
    <div className="evidence-bottom"><span className="tags">{tags.map((tag) => <span className="tag" key={tag}>{tag}</span>)}</span><SourceLink item={item} /></div>
  </article>;
}

export default function Home() {
  const [questionId, setQuestionId] = useState(questions[0].id);
  const [query, setQuery] = useState("");
  const [source, setSource] = useState("all");
  const [evidenceMode, setEvidenceMode] = useState("labelled");
  const [dateRange, setDateRange] = useState("2024-2026");
  const currentQuestion = questions.find((question) => question.id === questionId) ?? questions[0];
  const findings = data.findings;
  const stageRows = Object.entries(findings.stageCounts).filter(([key]) => key !== "unknown").sort((a, b) => b[1] - a[1]);
  const frictionRows = Object.entries(findings.frictionCounts).filter(([key]) => key !== "unknown").sort((a, b) => b[1] - a[1]);
  const allEvidence = evidenceMode === "labelled" ? data.findings.relevantEvidence as Evidence[] : data.evidence as Evidence[];
  const filteredEvidence = useMemo(() => allEvidence.filter((item) =>
    (source === "all" || item.source === source) &&
    (dateRange === "all" || (Number(item.date.slice(0, 4)) >= 2024 && Number(item.date.slice(0, 4)) <= 2026)) &&
    (!query || `${item.excerpt} ${item.source} ${item.date}`.toLowerCase().includes(query.toLowerCase()))
  ), [allEvidence, dateRange, query, source]);
  const maxFriction = Math.max(1, ...frictionRows.map(([, count]) => count));

  return <>
    <header className="topbar"><a href="#top" className="brand"><span className="brand-mark"><i /><i /><i /><i /></span><span>UC <b>Discovery Engine</b></span></a><nav><a href="#method">How it works</a><a href="#journey">The journey</a><a href="#opportunities">Opportunities</a><a href="#ask">Ask</a><a href="#evidence">Evidence</a></nav><a className="top-cta" href="#questions">Explore findings <span>↓</span></a></header>
    <main id="top">
      <section className="hero wrap" aria-labelledby="hero-title">
        <div className="hero-copy"><p className="eyebrow">URBAN COMPANY · PUBLIC FEEDBACK · AI DISCOVERY</p><h1 id="hero-title">What makes home services worth coming back to?</h1><p className="hero-lede">Ask across the customer journey. Explore what people expect, what brings them back, and where better experiences could begin.</p><DiscoveryChat compact /><div className="hero-note"><span className="status-dot" />Source-linked themes · Exact public excerpts · Customer discovery</div></div>
        <aside className="hero-snapshot"><div className="snapshot-topline"><span className="eyebrow">DISCOVERY SNAPSHOT</span><span className="snapshot-live"><i /> EVIDENCE THEMES</span></div><h2>Where experience signals cluster</h2><div className="snapshot-themes">{featuredQuestions.map((item, index) => {const count = findings.frictionCounts[item.theme] ?? 0; const maximum = Math.max(...featuredQuestions.map((entry) => findings.frictionCounts[entry.theme] ?? 0)); return <div className="snapshot-theme" key={item.theme}><div className="snapshot-theme-head"><span>{String(index + 1).padStart(2, "0")}</span><b>{frictionNames[item.theme]}</b><strong>{count}</strong></div><div className="snapshot-track"><i style={{ width: `${Math.max(8, (count / maximum) * 100)}%` }} /></div></div>;})}</div><div className="snapshot-bottom"><span>{findings.relevantOutputs} AI-labelled stories</span><span>{data.coverage.length} public source types</span><a href="#evidence">Explore evidence ↓</a></div></aside>
      </section>

      <section className="wrap featured-question-grid" aria-label="Start with an opportunity signal">{featuredQuestions.map((item) => <button className="featured-question-card" type="button" key={item.theme} onClick={() => askDiscoveryQuestion(item.prompt)}><span className="featured-card-label">{frictionNames[item.theme]}</span><h2>{item.title}</h2><p>{findings.frictionCounts[item.theme] ?? 0} labelled stories point to this experience theme.</p><span className="featured-card-action">Ask about this <b>↗</b></span></button>)}</section>

      <section className="metric-strip wrap" aria-label="Dataset summary">
        <div className="metric-intro"><span className="eyebrow">THE EVIDENCE BASE</span><p>Source-linked conversations organized into actionable discovery themes.</p></div>
        <div className="metric"><strong>{data.manifest.row_count.toLocaleString("en-IN")}</strong><span>public records</span></div>
        <div className="metric"><strong>{data.findings.relevantOutputs}</strong><span>AI-labelled as relevant</span></div>
        <div className="metric"><strong>{data.coverage.length}</strong><span>public source types</span></div>
        <div className="metric"><strong>{stageRows.length}</strong><span>journey stages represented</span></div>
      </section>

      <section id="method" className="method-band"><div className="wrap method-content"><div><p className="eyebrow">A TRACEABLE WORKFLOW</p><h2>From public post to reviewable signal.</h2></div><div className="method-steps"><div><span>01</span><b>Collect</b><p>Public app reviews and community conversations.</p></div><div><span>02</span><b>Screen</b><p>Identify relevant service experiences and discovery cues.</p></div><div><span>03</span><b>Label</b><p>Organize journey, needs, friction and context; check labels against exact quotes.</p></div><div><span>04</span><b>Inspect</b><p>Compare opportunity signals and open source records.</p></div></div><p className="method-foot">Public posts are a discovery sample. Pair these signals with customer interviews and booking-cohort analysis to validate opportunities and include perspectives missing from public feedback.</p></div></section>

      <section className="wrap section" id="journey"><div className="section-heading"><div><p className="eyebrow">THE CUSTOMER JOURNEY</p><h2>Where the labelled stories cluster</h2></div><p className="section-aside">Explore experience themes from service delivery through post-service and recovery.</p></div><div className="journey-layout"><div className="journey-visual"><div className="journey-line" />{stageRows.map(([stage, count], index) => <div className="journey-step" key={stage}><div className={`journey-marker marker-${index % 4}`}><span>{String(index + 1).padStart(2, "0")}</span></div><div className="journey-label"><b>{stageNames[stage] ?? prettyLabel(stage)}</b><span>{count} {count === 1 ? "record" : "records"}</span></div><div className="journey-bar"><i style={{ width: `${Math.max(6, (count / Math.max(...stageRows.map(([, c]) => c))) * 100)}%` }} /></div></div>)}</div><aside className="journey-aside"><span className="aside-icon">↗</span><p className="eyebrow">NEXT VALIDATION STEP</p><h3>Connect themes to the repeat journey.</h3><p>Pair these experience themes with returner interviews and 90-day booking-cohort analysis to identify what encourages another booking.</p><a href="#questions" className="text-link">Explore the research questions <span>↓</span></a></aside></div></section>

      <section className="opportunity-band" id="opportunities"><div className="wrap section"><div className="section-heading"><div><p className="eyebrow">EARLY OPPORTUNITY SIGNALS</p><h2>What deserves a closer look?</h2></div><p className="section-aside">The discovery set surfaces signals across service delivery, support and price clarity.</p></div><div className="opportunity-grid"><article className="opportunity-card primary-card"><div className="card-top"><span className="card-number">01</span><span className="signal-tag">LEADING THEME</span></div><h3>Make service delivery feel dependable.</h3><p>Reliability and punctuality ties with support and recovery as the most frequently labelled friction themes. Explore what “reliable” means before, during and after the visit.</p><div className="signal-count"><strong>{findings.frictionCounts.reliability_and_punctuality ?? 0}</strong><span>labelled records</span></div><a href="#evidence">See supporting records ↗</a></article><article className="opportunity-card"><div className="card-top"><span className="card-number">02</span><span className="signal-tag signal-muted">LEADING THEME</span></div><h3>Make recovery clearer when plans change.</h3><p>Support and issue recovery is a leading theme. Explore what customers expect when a provider is late, a booking changes, or a service needs follow-up.</p><div className="signal-count"><strong>{findings.frictionCounts.customer_support_and_recovery ?? 0}</strong><span>labelled records</span></div><a href="#evidence">See supporting records ↗</a></article><article className="opportunity-card"><div className="card-top"><span className="card-number">03</span><span className="signal-tag signal-muted">PRICE & SCOPE</span></div><h3>Reduce uncertainty around price and scope.</h3><p>Posts raise price clarity and expectation-setting. Explore how estimates, inclusions and service outcomes shape a customer’s next choice.</p><div className="signal-count"><strong>{findings.frictionCounts.price_transparency ?? 0}</strong><span>labelled records</span></div><a href="#evidence">See supporting records ↗</a></article></div></div></section>

      <section className="wrap section" id="questions"><div className="section-heading"><div><p className="eyebrow">RESEARCH QUESTIONS</p><h2>Explore what the evidence reveals</h2></div><p className="section-aside">Explore journey themes, recommendation paths, return motivations and opportunity areas.</p></div><div className="question-layout"><div className="question-list" role="tablist" aria-label="Predefined research questions">{questions.map((item, index) => <button role="tab" aria-selected={questionId === item.id} className={`question-tab ${questionId === item.id ? "active" : ""}`} key={item.id} onClick={() => setQuestionId(item.id)}><span>{String(index + 1).padStart(2, "0")}</span>{item.question}<b>↗</b></button>)}</div><article className="answer-panel" role="tabpanel"><div className="answer-kicker"><span className="answer-spark">✳</span> DISCOVERY INSIGHT</div><h3>{currentQuestion.question}</h3><p>{currentQuestion.answer}</p>{currentQuestion.id === "opportunities" ? <div className="mini-bars">{frictionRows.slice(0, 5).map(([key, count]) => <div className="mini-row" key={key}><span>{frictionNames[key] ?? prettyLabel(key)}</span><div><i style={{ width: `${(count / maxFriction) * 100}%` }} /></div><b>{count}</b></div>)}</div> : null}<a className="text-link" href="#evidence">Inspect the evidence below <span>↓</span></a></article></div></section>

      <section className="evidence-section" id="evidence"><div className="wrap section"><div className="section-heading"><div><p className="eyebrow">OPEN SOURCE EVIDENCE</p><h2>Read the posts behind the patterns</h2></div><p className="section-aside">Explore public conversations from 2024–2026, or expand the view to include all available dates.</p></div><div className="source-coverage">{data.coverage.map((item) => {const recentCount = (data.evidence as Evidence[]).filter((record) => record.source === item.source && Number(record.date.slice(0, 4)) >= 2024 && Number(record.date.slice(0, 4)) <= 2026).length; return <div className="coverage-cell" key={item.source}><div className="coverage-title"><span className={`source-dot ${item.source}`} />{sourceNames[item.source] ?? item.source}</div><strong>{item.records.toLocaleString("en-IN")}</strong><span>{recentCount.toLocaleString("en-IN")} from 2024–2026 · {formatDate(item.first_published)} — {formatDate(item.last_published)}</span></div>})}</div><div className="evidence-toolbar"><div className="evidence-mode" role="group" aria-label="Evidence set"><button className={evidenceMode === "labelled" ? "selected" : ""} onClick={() => setEvidenceMode("labelled")}>AI-labelled set ({findings.relevantOutputs})</button><button className={evidenceMode === "all" ? "selected" : ""} onClick={() => setEvidenceMode("all")}>All collected records ({data.evidence.length.toLocaleString("en-IN")})</button></div><div className="evidence-controls"><label className="search-field"><span>⌕</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Find a word in the excerpts" aria-label="Search evidence excerpts" /></label><select value={dateRange} onChange={(event) => setDateRange(event.target.value)} aria-label="Filter by year"><option value="2024-2026">2024–2026</option><option value="all">All dates</option></select><select value={source} onChange={(event) => setSource(event.target.value)} aria-label="Filter by source"><option value="all">All sources</option><option value="google_play">Google Play Store</option><option value="apple_app_store">Apple App Store</option><option value="reddit">Reddit</option></select></div></div><p className="evidence-count">Showing {filteredEvidence.length.toLocaleString("en-IN")} {dateRange === "all" ? "records across all dates" : "records dated 2024–2026"} in {evidenceMode === "labelled" ? "the relevant AI-labelled set" : "the public corpus"}. Select a source to inspect its exact excerpt.</p><div className="evidence-grid">{filteredEvidence.slice(0, 18).map((item) => <EvidenceCard key={item.recordId} item={item} />)}</div>{filteredEvidence.length > 18 ? <p className="more-note">Showing the first 18 matches. Narrow the search or source filter to explore further.</p> : null}{filteredEvidence.length === 0 ? <p className="empty-state">No records match. Try another word or source.</p> : null}</div></section>

      <section className="validation-band"><div className="wrap validation-content"><div><p className="eyebrow">QUALITY WORKFLOW</p><h2>From public feedback to focused validation.</h2><p>Each AI output is checked for schema consistency and exact-quote support before it contributes to a discovery theme. Customer interviews and booking-cohort analysis are the next validation steps.</p></div></div></section>

      <footer className="footer"><div className="wrap footer-inner"><a href="#top" className="brand"><span className="brand-mark"><i /><i /><i /><i /></span><span>UC <b>Discovery Engine</b></span></a><p>Public feedback · Exploratory findings · Updated {formatDate(data.generatedAt)}</p><a href="https://github.com/Omi2456/urban-company-discovery-engine" target="_blank" rel="noreferrer">Project repository ↗</a></div></footer>
    </main>
  </>;
}
