# Project execution tracker

**Purpose:** Track the NextLeap Urban Company project. Mark work complete only when supported by evidence.

## Discovery engine

| Workstream | Current state | Remaining action | Owner |
|---|---|---|---|
| Public corpus | 952 records: 812 Google Play, 124 Apple App Store, 16 curated Reddit; checksum and aggregate snapshot reconcile | Run the updated collection workflow and report actual yield | Engine / project owner |
| Source scope | Google Play and Apple reviews plus a small curated Reddit sample; optional Reddit API requires approved OAuth access | Keep platform coverage, methods and limitations visible | Complete |
| AI labels | 46 detailed outputs; 44 pass quote/schema checks, 2 excluded (4.6% usable coverage) | Expand the bounded batch toward 100 valid labels if quota permits | Engine / project owner |
| Human evaluation | 0 independent labels; 0 holdout scores | Independently label a frozen development/holdout sample before any accuracy claim | Project owner |
| Dashboard | Read-only Streamlit app; integrity checks and optional grounded chat; 35 tests pass | Merge the pull request, then deploy on Streamlit Community Cloud and test the live app | Project owner |
| Benchmark | Direct comparison to Rohit's repo documented in `ROHIT_BENCHMARK_AND_UC_BUILD_PLAN.md` | Close validation gaps; do not claim equivalent scale/evaluation | Joint |
| Data adequacy | Useful for app-friction hypotheses; insufficient for service-level or 90-day retention claims | Use interviews and authorized cohort data for the core business question | Project owner |

## Product project beyond the engine

| Deliverable | What is required to complete it |
|---|---|
| Problem definition | Segment, journey moment, root cause, workaround, user value and business rationale triangulated with actual research |
| Primary research | Interviews with qualifying Urban Company customers, including returners and non-returners across service categories; preserve consent and anonymise notes |
| Business metric | Define the 90-day repeat-booking cohort and leading indicators using authorized booking data |
| AI-native MVP | Deploy a real target-user task with clear safety/privacy guardrails; no account or booking actions unless separately designed and authorized |
| MVP user testing | At least three target users complete real tasks; record observations and iterations |
| Final deck | Concise story: problem, evidence, research, MVP, test results, success measures, risks and limitations |

## Owner-only inputs

Do not fabricate interviews, survey responses, human annotations, cohort metrics or user-test results. Add only anonymised records that were actually collected, and provide internal booking data only when its use is authorized.
