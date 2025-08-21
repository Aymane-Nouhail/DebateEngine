# LangGraph Debate Engine (FastAPI + Next.js)

Backend & frontend scaffolding created. See subfolders `backend/` and `frontend/` for details. You can run locally (venv + npm) or via Docker.

## Docker Quick Start

Create `.env` for backend (copy from `backend/.env.example`) with `OPENAI_API_KEY`.

Build & run both services:

```bash
docker compose up --build
```

Then open http://localhost:3000

Hot reload (dev) suggestion: for iterative backend dev mount code:

```yaml
# example override in docker-compose.override.yml
services:
	backend:
		volumes:
			- ./backend/app:/app/app
			- ./backend/main.py:/app/main.py
		command: python main.py
```

Environment variable for frontend API base: `NEXT_PUBLIC_API_BASE` (set in compose to `http://backend:8000/api`).

