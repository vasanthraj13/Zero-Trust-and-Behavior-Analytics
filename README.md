Zero Trust Platform (skeleton)

This repository contains a scaffold for a zero-trust platform with a Vite + React frontend and a FastAPI backend.

Structure highlights:
- `frontend/` — Vite + React TypeScript app (UI, API clients, guards, state)
- `backend/app/` — FastAPI application (core, middleware, identity, access, risk, ML stubs)
- `policy/` — YAML policies and thresholds
- `database/` — schema and seed SQL files
- `docker-compose.yml` — development composition for backend, frontend, and postgres

Quick start (requires Docker):

```bash
docker-compose up --build
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

See individual folders for details.
