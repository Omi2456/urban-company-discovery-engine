# Vercel Next.js dashboard

The Vercel experience lives in `src/app/` and is intentionally separate from the Streamlit entrypoints. It follows the reference engine's Next.js + React + TypeScript + Tailwind + Vercel Analytics stack, while using original Urban Company-specific copy, components and evidence.

## Run locally

Requirements: Node.js 24, npm, and Python 3.11+ (Python is only needed when refreshing the checked-in data snapshot).

```bash
npm install
npm run dev
```

Open `http://localhost:3000`. To rebuild the snapshot from `public_data/` after collecting or labelling new records, run `npm run refresh:data` and commit the changed `src/data/dashboard.json` with the source exports. Export now stops if the CSV checksum, row count, unique IDs, source counts or AI-label count disagree with the manifest and aggregate snapshot. The Vercel build reads checked-in JSON and does not need a Python runtime.

## Deploy a separate Vercel project

1. Push the reviewed feature branch to GitHub.
2. In Vercel, choose **Add New → Project**, import `Omi2456/urban-company-discovery-engine`, and select that branch.
3. Leave the root directory as `./`; use the detected Next.js framework and default build command `npm run build`.
4. Select Node.js 24 in Project Settings if needed. `package.json` pins Vercel builds to `24.x`.
5. Keep this as a separate Vercel project from the existing Streamlit app. Question retrieval works without environment variables. Add `GROQ_API_KEY` and optionally `GROQ_MODEL` to enable model summaries. The public endpoint uses short in-memory request limits; apply provider-side usage limits before exposing a key-backed deployment.

## Evidence and question behavior

- Fixed research questions use the checked-in snapshot. The open-ended question panel searches the published excerpts and shows retrieved source records. When configured, Groq summarizes retrieved excerpts; cited IDs and exact quoted substrings are checked, and provider failures fall back to retrieval.
- Google Play URLs include each source `reviewId`; Reddit URLs point to the source discussion.
- The current Apple export contains only the app listing URL, so cards say the review is not individually linked. Future collection preserves Apple's exact item URL only when the feed supplies one; it never constructs a review URL from an ID.
- Short hashed IDs are hidden from the main view. They remain in the export as internal deduplication keys.
- The page keeps the 90-day retention limitation and the absence of human-labelled validation visible. Requests have short in-memory limits; these reset when serverless instances restart, so they are not a substitute for provider-side usage limits.

## Before sharing the deployment

Open the page on desktop and mobile widths. Test fixed questions, open-ended retrieval with and without a model key, source filters and excerpt search. Manually open a sample of Google Play and Apple links. Review the source dates and counts against `public_data/dataset_manifest.json` after any data refresh. Do not claim production readiness until these deployment checks and independent human annotation are complete.
