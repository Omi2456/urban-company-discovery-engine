# Urban Company Discovery Engine · Next.js edition

The Next.js dashboard combines counted discovery questions, public source excerpts, and open-ended retrieval over the published 25-word excerpts. It answers questions about Urban Company's public feedback; it does not estimate the 90-day repeat-booking metric.

The current snapshot contains 1,966 public source records: 1,533 Google Play, 417 Apple App Store and 16 curated Reddit records. It has 44 AI labels that pass exact-quote and schema checks, 42 marked relevant, and zero independent human labels. See [the audit findings](docs/AUDIT_FINDINGS.md) for linkability and evaluation limits.

## Local run

```bash
npm install
npm run dev
```

Question search works without an API key. Set `GROQ_API_KEY` and optionally `GROQ_MODEL` in the local environment to enable concise model summaries of retrieved excerpts. The model can only use the published excerpt snapshot; the server checks cited record IDs and exact quoted substrings, and falls back to retrieval when the response is invalid or unavailable. Never commit credentials.

Run `npm run refresh:data` after replacing the public CSV or aggregate files. The exporter checks the CSV checksum, row count, unique IDs, source counts and AI-label count against the manifest and aggregate snapshot before writing the dashboard data.

## Vercel deployment

Import `Omi2456/urban-company-discovery-engine`, select the audit branch, keep the repository root as the project root, and use the default Next.js build command. Add `GROQ_API_KEY` only when model summaries are desired; retrieval still works without it. Set any provider usage limits before exposing a public key-backed endpoint. Data collection remains an offline workflow and does not run on page load.
