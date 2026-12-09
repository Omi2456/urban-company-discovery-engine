# Urban Company Discovery Engine · Vercel edition

This branch adds a read-only Next.js discovery experience that follows the reference engine's broad stack and information architecture. It is an original implementation using the project's Urban Company data; it does not copy the reference repository's source code.

The dashboard brings together source coverage, the customer journey, opportunity signals, predefined research questions and linked evidence. Its question selector only answers the fixed questions shown on screen. It has no open-ended chat input, server-side AI route, or API-key requirement.

The exported public snapshot includes 1,966 records: 1,533 Google Play, 417 Apple App Store and 16 curated Reddit records. The AI pilot has 44 valid outputs, of which 42 are marked relevant. No human-labelled validation set is present. Public posts cannot establish the 90-day repeat-booking outcome.

For setup and Vercel deployment, see [`docs/VERCEL_NEXTJS.md`](docs/VERCEL_NEXTJS.md). The Streamlit app and its entrypoints remain available on the existing branch.
