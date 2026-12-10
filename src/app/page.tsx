"use client";

import { useMemo, useState } from "react";
import data from "@/data/dashboard.json";
import DiscoveryChat from "./discovery-chat";

type Evidence = (typeof data.evidence)[number];

const sourceNames: Record<string, string> = {
  google_play: "Google Play",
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

const recommendationCounts = data.findings.relevantEvidence.reduce<Record<string, number>>((counts, record) => {
  const value = record.labels?.recommendation_source;
  if (value && value !== "unknown") counts[value] = (counts[value] ?? 0) + 1;
  return counts;
}, {});
const recommendationSummary = Object.entries(recommendationCounts).sort((a, b) => b[1] - a[1]).map(([label, count]) => `${prettyLabel(label)} (${count})`).join(", ");
const knownRecommendations = Object.values(recommendationCounts).reduce((sum, count) => sum + count, 0);
const acquisitionKnown = data.findings.relevantEvidence.filter((record) => record.labels?.acquisition_channel && record.labels.acquisition_channel !== "unknown").length;

const questions = [
  { id: "after", question: "What do customers expect once a booking is complete?", answer: `${data.findings.stageCounts.service_delivery} records focus on service delivery; ${data.findings.stageCounts.post_service} on what happened afterwards; and ${data.findings.stageCounts.issue_resolution} on an issue or recovery. These stories surface expectations worth interviewing about. Public app reviews do not establish whether work was completed or whether the customer booked again.`, evidence: ["post_service", "issue_resolution", "service_delivery"] },
  { id: "need", question: "How do customers decide a service is needed, and when?", answer: `Among ${data.findings.relevantOutputs} relevant labelled records, ${data.findings.triggerCounts.planned ?? 0} describe a planned need and ${data.findings.triggerCounts.reactive ?? 0} a reactive need; ${data.findings.triggerCounts.unknown ?? 0} are unstated or unclear. The public sample can suggest moments that trigger a booking, but it cannot estimate how often needs occur across UC customers.`, evidence: ["need_recognition", "booking_decision"] },
  { id: "who", question: "Who or what do people turn to for the same or a different service?", answer: `${knownRecommendations} of ${data.findings.relevantOutputs} relevant AI-labelled records explicitly name a recommendation or discovery source${recommendationSummary ? `: ${recommendationSummary}` : ""}. The remaining records do not state one. This small, unvalidated sample cannot rank what people generally turn to.`, evidence: [] },
  { id: "why_return", question: "How do people explain why they did or did not book again, in their own words?", answer: `The pilot labels ${data.findings.repeatCounts.explicit_repeat ?? 0} records as explicit repeat and ${data.findings.repeatCounts.explicit_non_repeat ?? 0} as explicit non-repeat among ${data.findings.relevantOutputs} relevant records. They are not linked to booking dates or a 90-day window, and the short public excerpts cannot explain the full reasons people returned or did not.`, evidence: [] },
  { id: "alternatives", question: "What do customers do outside the app when they need a service?", answer: `Only ${data.findings.workaroundCount} of the ${data.findings.relevantOutputs} relevant labelled records state a concrete workaround. That is too little evidence to rank local providers, neighbours, family or WhatsApp as common alternatives. This is a strong topic for the required interviews.`, evidence: [] },
  { id: "return", question: "What separates customers who return from customers who do not?", answer: `This review corpus cannot answer that outcome question. Of the ${data.findings.relevantOutputs} relevant labelled records, only ${(data.findings.repeatCounts.explicit_repeat ?? 0) + (data.findings.repeatCounts.explicit_non_repeat ?? 0)} contain explicit repeat or non-repeat evidence, and none can be linked to an anchor booking and a 90-day window. Cohort data or interviews with verified returner and non-returner participants are needed.`, evidence: [] },
  { id: "segments", question: "How do patterns vary by service category, city, household type and discovery source?", answer: `Service category is unknown in ${data.findings.categoryCounts.unknown ?? 0} of ${data.findings.relevantOutputs} relevant records. City is stated in ${data.findings.cityKnownCount}, household type in ${data.findings.householdKnownCount}, and discovery source in ${acquisitionKnown}. The sample is small and uneven, so the engine does not claim reliable subgroup comparisons.`, evidence: ["category"] },
  { id: "opportunities", question: "Which unmet needs could be opportunity areas?", answer: `In the ${data.findings.relevantOutputs} relevant outputs, reliability and punctuality (${data.findings.frictionCounts.reliability_and_punctuality ?? 0} records) and support and recovery (${data.findings.frictionCounts.customer_support_and_recovery ?? 0}) are tied as the most frequent known friction themes, followed by price clarity (${data.findings.frictionCounts.price_transparency ?? 0}). They are hypotheses for primary research, not estimates of the customer population or proof of repeat-booking impact.`, evidence: ["friction"] },
  { id: "metric", question: "Can public feedback quantify 90-day repeat booking?", answer: "No. Public review and discussion posts are neither verified bookings nor linked customer histories. The stated business metric needs an anchor-booking cohort and booking events; this engine is for discovering and comparing hypotheses from public feedback.", evidence: [] },
];

function formatDate(value: string) {
  if (!value) return "Date not provided";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric" }).format(date);
}

function prettyLabel(value: string) {
  return value.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function SourceLink({ item }: { item: Evidence }) {
  return <a className="source-link" href={item.sourceUrl} target="_blank" rel="noreferrer">{item.linkKind === "listing" ? "Open app listing ↗" : "Open original source ↗"}</a>;
}

function EvidenceCard({ item }: { item: Evidence }) {
  const labels = item.labels;
  const quote = labels?.evidence_quote_valid && labels.evidence_quote ? labels.evidence_quote : item.excerpt;
  const tags = [labels?.journey_stage && labels.journey_stage !== "unknown" ? stageNames[labels.journey_stage] ?? prettyLabel(labels.journey_stage) : null,
    labels?.friction_theme && labels.friction_theme !== "unknown" ? frictionNames[labels.friction_theme] ?? prettyLabel(labels.friction_theme) : null].filter(Boolean);
  return <article className="evidence-card">
    <div className="evidence-meta"><span className={`source-dot ${item.source}`} />{sourceNames[item.source] ?? item.source.replaceAll("_", " ")}<span>·</span>{formatDate(item.date)}{item.rating ? <span className="rating">{item.rating} ★</span> : null}</div>
    <p className="quote">“{quote}”</p>
    <div className="evidence-bottom"><span className="tags">{tags.map((tag) => <span className="tag" key={tag}>{tag}</span>)}</span><SourceLink item={item} /></div>
    {item.linkKind === "listing" ? <p className="link-note">The export stores the App Store listing URL, not a review-specific permalink.</p> : null}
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
      <section className="hero wrap">
        <div className="hero-copy"><p className="eyebrow">PUBLIC FEEDBACK · DISCOVERY, NOT RETENTION MEASUREMENT</p><h1>What makes home services feel worth coming back to?</h1><p className="hero-lede">A source-linked exploration of Urban Company feedback. Follow the customer journey, compare early opportunity signals, and open the original public evidence.</p><div className="hero-actions"><a className="button button-blue" href="#opportunities">Explore opportunity signals <span>↓</span></a><a className="text-link" href="#method">See the method <span>↗</span></a></div><div className="hero-note"><span className="status-dot" />Read-only · Findings are hypotheses · No customer-level booking data</div></div>
        <div className="hero-art" aria-hidden="true"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="orbit-core"><span>HOME</span><b>service</b><span>JOURNEY</span></div><span className="orbit-node node-blue">Need</span><span className="orbit-node node-orange">Book</span><span className="orbit-node node-green">Return?</span><span className="orbit-node node-pink">Experience</span></div>
      </section>

      <section className="metric-strip wrap" aria-label="Dataset summary">
        <div className="metric-intro"><span className="eyebrow">THE EVIDENCE BASE</span><p>Public conversations, with clear limits on what they can tell us.</p></div>
        <div className="metric"><strong>{data.manifest.row_count.toLocaleString("en-IN")}</strong><span>public records</span></div>
        <div className="metric"><strong>{data.findings.relevantOutputs}</strong><span>AI-labelled as relevant</span></div>
        <div className="metric"><strong>{data.humanAnnotation.labelled_records}</strong><span>human-labelled records</span></div>
        <div className="metric"><strong>0</strong><span>linked 90-day outcomes</span></div>
      </section>

      <section id="method" className="method-band"><div className="wrap method-content"><div><p className="eyebrow">A TRACEABLE WORKFLOW</p><h2>From public post to reviewable signal.</h2></div><div className="method-steps"><div><span>01</span><b>Collect</b><p>Public app reviews and a small curated discussion sample.</p></div><div><span>02</span><b>Screen</b><p>Identify first-hand, relevant service experiences.</p></div><div><span>03</span><b>Label</b><p>Extract journey, need, friction and context with exact-quote checks.</p></div><div><span>04</span><b>Inspect</b><p>Compare counted signals and open source records.</p></div></div><p className="method-foot">The public page reads a precomputed snapshot. It does not scrape sources or call an AI model at page load.</p></div></section>

      <section className="wrap section" id="journey"><div className="section-heading"><div><p className="eyebrow">THE CUSTOMER JOURNEY</p><h2>Where the labelled stories cluster</h2></div><p className="section-aside">Each count is a labelled public record, not a customer, booking, or population estimate.</p></div><div className="journey-layout"><div className="journey-visual"><div className="journey-line" />{stageRows.map(([stage, count], index) => <div className="journey-step" key={stage}><div className={`journey-marker marker-${index % 4}`}><span>{String(index + 1).padStart(2, "0")}</span></div><div className="journey-label"><b>{stageNames[stage] ?? prettyLabel(stage)}</b><span>{count} {count === 1 ? "record" : "records"}</span></div><div className="journey-bar"><i style={{ width: `${Math.max(6, (count / Math.max(...stageRows.map(([, c]) => c))) * 100)}%` }} /></div></div>)}</div><aside className="journey-aside"><span className="aside-icon">↗</span><p className="eyebrow">WHAT THIS CAN’T SHOW</p><h3>Whether the customer booked again.</h3><p>A public post rarely tells us what that person did 90 days later. The business metric needs customer-level anchor bookings and later completed bookings.</p><a href="#questions" className="text-link">Explore the fixed research questions <span>↓</span></a></aside></div></section>

      <section className="opportunity-band" id="opportunities"><div className="wrap section"><div className="section-heading"><div><p className="eyebrow">EARLY OPPORTUNITY SIGNALS</p><h2>What deserves a closer look?</h2></div><p className="section-aside">Signals from {findings.relevantOutputs} relevant labelled records. Counts overlap with broader journey context and are exploratory.</p></div><div className="opportunity-grid"><article className="opportunity-card primary-card"><div className="card-top"><span className="card-number">01</span><span className="signal-tag">TIED TOP KNOWN THEME</span></div><h3>Make service delivery feel dependable.</h3><p>Reliability and punctuality ties with support and recovery as the most frequent stated friction theme. Interviews can test what “reliable” means before, during and after the visit.</p><div className="signal-count"><strong>{findings.frictionCounts.reliability_and_punctuality ?? 0}</strong><span>of {findings.relevantOutputs} relevant records</span></div><a href="#evidence">See supporting records ↗</a></article><article className="opportunity-card"><div className="card-top"><span className="card-number">02</span><span className="signal-tag signal-muted">TIED TOP KNOWN THEME</span></div><h3>Make recovery clearer when plans change.</h3><p>Support and issue recovery is tied with reliability. Explore what users expected when a provider was late, cancelled, or a service did not resolve the issue.</p><div className="signal-count"><strong>{findings.frictionCounts.customer_support_and_recovery ?? 0}</strong><span>of {findings.relevantOutputs} relevant records</span></div><a href="#evidence">See supporting records ↗</a></article><article className="opportunity-card"><div className="card-top"><span className="card-number">03</span><span className="signal-tag signal-muted">NEEDS VALIDATION</span></div><h3>Reduce uncertainty around price and scope.</h3><p>Some posts mention price clarity or mismatched expectations. Test how estimates, inclusions and service outcomes shape a customer’s next choice.</p><div className="signal-count"><strong>{findings.frictionCounts.price_transparency ?? 0}</strong><span>of {findings.relevantOutputs} relevant records</span></div><a href="#evidence">See supporting records ↗</a></article></div></div></section>

      <section className="wrap section" id="questions"><div className="section-heading"><div><p className="eyebrow">RESEARCH QUESTIONS</p><h2>Explore what the evidence can answer</h2></div><p className="section-aside">Choose from fixed questions grounded in this project brief. Answers show counts and limitations from the same evidence base.</p></div><div className="question-layout"><div className="question-list" role="tablist" aria-label="Predefined research questions">{questions.map((item, index) => <button role="tab" aria-selected={questionId === item.id} className={`question-tab ${questionId === item.id ? "active" : ""}`} key={item.id} onClick={() => setQuestionId(item.id)}><span>{String(index + 1).padStart(2, "0")}</span>{item.question}<b>↗</b></button>)}</div><article className="answer-panel" role="tabpanel"><div className="answer-kicker"><span className="answer-spark">✳</span> EVIDENCE-BASED RESPONSE</div><h3>{currentQuestion.question}</h3><p>{currentQuestion.answer}</p>{currentQuestion.id === "opportunities" ? <div className="mini-bars">{frictionRows.slice(0, 5).map(([key, count]) => <div className="mini-row" key={key}><span>{frictionNames[key] ?? prettyLabel(key)}</span><div><i style={{ width: `${(count / maxFriction) * 100}%` }} /></div><b>{count}</b></div>)}</div> : null}<div className="answer-caveat"><span>i</span><p>These are patterns in a self-selected public sample. They are not verified service outcomes or customer-level repeat behaviour.</p></div><a className="text-link" href="#evidence">Inspect the evidence below <span>↓</span></a></article></div></section>

      <DiscoveryChat />
      <section className="evidence-section" id="evidence"><div className="wrap section"><div className="section-heading"><div><p className="eyebrow">OPEN SOURCE EVIDENCE</p><h2>Read the posts behind the patterns</h2></div><p className="section-aside">Source links open the original platform. The default view focuses on 2024–2026; switch to all dates to see older records. Platform-specific link limits are identified in the cards.</p></div><div className="source-coverage">{data.coverage.map((item) => {const recentCount = (data.evidence as Evidence[]).filter((record) => record.source === item.source && Number(record.date.slice(0, 4)) >= 2024 && Number(record.date.slice(0, 4)) <= 2026).length; return <div className="coverage-cell" key={item.source}><div className="coverage-title"><span className={`source-dot ${item.source}`} />{sourceNames[item.source] ?? item.source}</div><strong>{item.records.toLocaleString("en-IN")}</strong><span>{recentCount.toLocaleString("en-IN")} from 2024–2026 · {formatDate(item.first_published)} — {formatDate(item.last_published)}</span></div>})}</div><div className="evidence-toolbar"><div className="evidence-mode" role="group" aria-label="Evidence set"><button className={evidenceMode === "labelled" ? "selected" : ""} onClick={() => setEvidenceMode("labelled")}>AI-labelled set ({findings.relevantOutputs})</button><button className={evidenceMode === "all" ? "selected" : ""} onClick={() => setEvidenceMode("all")}>All collected records ({data.evidence.length.toLocaleString("en-IN")})</button></div><div className="evidence-controls"><label className="search-field"><span>⌕</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Find a word in the excerpts" aria-label="Search evidence excerpts" /></label><select value={dateRange} onChange={(event) => setDateRange(event.target.value)} aria-label="Filter by year"><option value="2024-2026">2024–2026</option><option value="all">All dates</option></select><select value={source} onChange={(event) => setSource(event.target.value)} aria-label="Filter by source"><option value="all">All sources</option><option value="google_play">Google Play</option><option value="apple_app_store">Apple App Store</option><option value="reddit">Reddit</option></select></div></div><p className="evidence-count">Showing {filteredEvidence.length.toLocaleString("en-IN")} {dateRange === "all" ? "records across all dates" : "records dated 2024–2026"} in {evidenceMode === "labelled" ? "the relevant AI-labelled set" : "the public corpus"}. Hashed IDs are internal deduplication keys; source links are the reference.</p><div className="evidence-grid">{filteredEvidence.slice(0, 18).map((item) => <EvidenceCard key={item.recordId} item={item} />)}</div>{filteredEvidence.length > 18 ? <p className="more-note">Showing the first 18 matches. Narrow the search or source filter to explore further.</p> : null}{filteredEvidence.length === 0 ? <p className="empty-state">No records match. Try another word or source.</p> : null}</div></section>

      <section className="validation-band"><div className="wrap validation-content"><div><p className="eyebrow">QUALITY & LIMITS</p><h2>Useful for discovery. Not proof of repeat behaviour.</h2><p>The AI pilot returned {data.pilot.detailed_outputs_returned} detailed outputs: {data.findings.validOutputs} passed the exact-quote and schema checks; {data.pilot.excluded_from_analysis} were excluded. Of the valid outputs, {data.findings.relevantOutputs} were marked relevant. No independent human-labelled holdout set is present, so accuracy is not reported.</p></div><div className="validation-stats"><div><strong>{data.findings.validOutputs}/{data.pilot.detailed_outputs_returned}</strong><span>outputs passed checks</span></div><div><strong>{data.humanAnnotation.labelled_records}</strong><span>human-labelled holdout</span></div><div><strong>Not measured</strong><span>90-day repeat rate</span></div></div></div></section>

      <footer className="footer"><div className="wrap footer-inner"><a href="#top" className="brand"><span className="brand-mark"><i /><i /><i /><i /></span><span>UC <b>Discovery Engine</b></span></a><p>Public feedback · Exploratory findings · Updated {formatDate(data.generatedAt)}</p><a href="https://github.com/Omi2456/urban-company-discovery-engine" target="_blank" rel="noreferrer">Project repository ↗</a></div></footer>
    </main>
  </>;
}
