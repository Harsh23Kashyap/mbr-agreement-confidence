# website

One-page draw bench for the study, built with Vite and TypeScript.

- `npm ci && npm run build`: build/project_data.py writes public data from claims.json and results/extension-run1, then Vite writes dist/.
- `npm run check`: build/check_projection.py compares every field in dist/data.json with claims.json and results/.
- `npm run preview`: serves dist/ on 127.0.0.1.
- tools/check_export.py: checks an exported case card against the records and claims.
- `SITE_BASE`: base path for deployment (default relative).

Design notes in UI-SPEC.md and UNSLOP_REVIEW.md.
