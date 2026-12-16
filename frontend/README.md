# Frontend (Phase 8)

Create the app here, from the repo root:

```bash
npm create vite@latest frontend -- --template react
cd frontend && npm install && npm install -D vite-plugin-pwa vitest @testing-library/react @testing-library/jest-dom jsdom
echo "VITE_API_URL=http://localhost:8000" > .env.local
```

Screens for version 1: Estimate (form + result with price range), Comparables, Town trend (Recharts), Saved (localStorage).
See the build guide for the Estimate.jsx and vite.config.js skeletons.
