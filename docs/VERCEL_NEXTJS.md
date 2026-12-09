# Vercel Next.js dashboard

The Vercel experience lives in `src/app/` and is intentionally separate from the Streamlit entrypoints. It follows the reference engine's Next.js + React + TypeScript + Tailwind + Vercel Analytics stack, while using original Urban Company-specific copy, components and evidence.

## Run locally

Requirements: Node.js 24, npm, and Python 3.11+ (Python is only needed when refreshing the checked-in data snapshot).

```bash
npm install
npm run dev
```

Open `http://localhost:3000`. To rebuild the snapshot from `public_data/` after collecting or labelling new records, run `npm run refresh:data` and commit the changed `src/data/dashboard.json` with the source exports. The Vercel build reads the checked-in JSON and does not need a Python runtime or API key.

## Deploy a separate Vercel project

1. Push branch `codex/nextjs-urban-company-discovery` to GitHub.
2. In Vercel, choose **Add New → Project**, import `Omi2456/urban-company-discovery-engine`, and select that branch.
3. Leave the root directory as `./`; use the detected Next.js framework and default build command `npm run build`.
4. Select Node.js 24 in Project Settings if needed. `package.json` pins Vercel builds to `24.x`.
5. Keep this as a separate Vercel project from the existing Streamlit app. No environment variables are required for the read-only dashboard.

## Evidence and fixed-question behavior

- The fixed research-question selector is a local, predefined set. There is no free-text chat, model API route, or runtime model call.
- Google Play URLs include each source `reviewId`; Reddit URLs point to the source discussion.
- The available Apple export contains only an app listing URL. Its cards say so and do not represent it as an individual-review permalink.
- Short hashed IDs are hidden from the main view. They remain in the export as internal deduplication keys.
- The page keeps the 90-day retention limitation and the absence of human-labelled validation visible.

## Before sharing the deployment

Open the page on desktop and mobile widths. Test each predefined question, source filter and excerpt search. Open Google Play and Reddit links, and verify that Apple cards identify their link as the app listing. Review the current source dates and counts against `public_data/dataset_manifest.json` after any data refresh.
