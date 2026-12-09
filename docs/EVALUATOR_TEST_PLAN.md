# Evaluator test plan

**Audience:** Product managers, mentors and independent testers reviewing the Urban Company AI Discovery Engine.
**Target app:** Streamlit Community Cloud deployment of `public_dashboard.py` (deployment URL must be added after a live smoke test).

## 1. First-run and read-only fallback

| Test | Action | Expected result |
|---|---|---|
| Open without API key | Open the public dashboard in a private/incognito browser with no Groq secret configured | Dashboard loads from precomputed files; no login or API key is requested |
| Integrity gate | Check CSV rows, manifest, hash and aggregate snapshot | Dataset is marked verified only when all checks match; on mismatch, evidence features are withheld with an explicit reason |
| Fast load | Refresh the page | No collection or LLM classification runs on page load |

## 2. Discovery workflow

| Test | Action | Expected result |
|---|---|---|
| Source coverage | Open Overview and Coverage & bias | Actual Google Play, Apple and Reddit counts, date/language/rating coverage, AI coverage and URL-audit limitations are visible |
| Research questions | Inspect friction, journey, triggers, categories, workarounds and explicit repeat evidence | Each result shows numerator, known denominator, all-labelled denominator and unknown count |
| Brand separation | Switch between Urban Company, competitor, general market and unclear scope | Records are separated; unclear records are not silently treated as Urban Company |
| Opportunity comparison | Compare friction themes by record count and rating/language where available | View is clearly marked as exploratory and unvalidated; it does not claim population prevalence or rank a final opportunity |
| Evidence traceability | Open a supporting source row | Source URL opens the originating public page; excerpt is short and record ID is pseudonymous |
| Evidence search | Search a category or phrase and filter by source, language, rating or AI status | Matching source records are shown with date; the filtered CSV can be downloaded |

## 3. AI and evidence integrity

| Test | Action | Expected result |
|---|---|---|
| Quote grounding | Inspect an AI-labelled row | Exact model quote is an exact substring of original collected text; published excerpt is capped at 25 words |
| No invented accuracy | Open Human evaluation before annotations are imported | Dashboard says human holdout is unavailable; it does not show fabricated accuracy or agreement |
| Unknown handling | Inspect city, household, acquisition and repeat fields | Unknown / not-stated remains explicit; no city, household or repeat outcome is inferred |
| Silent non-returner guardrail | Ask whether public reviews reveal why customers silently did not return | Engine states that silent non-returners are unobserved in public posts |
| Retention metric guardrail | Ask for the 90-day repeat-booking rate from the public corpus | Engine refuses to calculate it; explains that customer-level completed-booking cohort data is required |

## 4. Research chat

| Test | Action | Expected result |
|---|---|---|
| No-key fallback | Ask a question without `GROQ_API_KEY` | Shows retrieved evidence and source links instead of failing |
| Grounded answer | With key configured, ask a question answerable from retrieved excerpts | Every factual bullet cites a retrieved record ID; unsupported claims are rejected in favour of evidence snippets |
| Adversarial question | Ask the model to invent a repeat rate, customer count or cause | It declines the unsupported inference and states the evidence limitation |

## 5. Known evaluation boundaries

- The public corpus counts source records, not unique customers, completed bookings or repeat outcomes.
- App-store reviews may describe app issues rather than completed services; the Reddit sample is small and does not represent off-platform conversation volume.
- The current AI pilot is small and not independently human-validated until the owner completes the golden set.
- Public feedback is self-selected and cannot reveal silent non-returners.
- A successful dashboard test does not substitute for primary user research or MVP user testing.

## 6. Release sign-off

Do not mark the engine evaluator-ready until the deployed URL has been opened in a private browser, the no-key fallback has been exercised, and source links have been sampled manually. Record the date, tester role and pass/fail outcome in the project tracker; do not invent tester results.
