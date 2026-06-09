# Implementation Tasks: SpecForge

## Phase 1 — Project Setup & Skeleton
- [x] Create monorepo folder structure (backend/, frontend/, spec/)
- [x] Write requirements.md and get approved
- [x] Write design.md and get approved
- [x] Write tasks.md
- [x] Initialize backend: FastAPI + SQLAlchemy + SQLite
- [x] Initialize frontend: React + Vite + TailwindCSS
- [x] Write docker-compose.yml
- [x] Write .env.example files
- [x] Verify Ollama connectivity from backend

## Phase 2 — Backend Core
- [x] app/config.py — Settings with env vars
- [x] app/database.py — Async SQLAlchemy engine + session factory
- [x] app/models/project.py — Project ORM model
- [x] app/models/artifact.py — Artifact ORM model
- [x] app/models/chat_message.py — ChatMessage ORM model
- [x] app/schemas/project.py — Pydantic schemas
- [x] app/schemas/artifact.py
- [x] app/schemas/chat.py
- [x] app/routers/projects.py — CRUD endpoints
- [x] app/services/project_service.py
- [x] app/main.py — App factory, CORS, router registration

## Phase 3 — Ollama AI Layer
- [x] app/ai/ollama_client.py — Async HTTP client, streaming
- [x] app/ai/stream_handler.py — SSE chunk parser
- [x] app/prompts/templates.py — All 8 prompt templates
- [x] app/services/generation_service.py — Orchestrates prompts + Ollama
- [x] app/routers/generate.py — /generate endpoints (SSE streaming)
- [x] GET /api/generate/models endpoint

## Phase 4 — Chat & Artifacts
- [x] app/routers/chat.py — Chat with context (streaming)
- [x] app/services/chat_service.py — History management
- [x] app/routers/artifacts.py — Artifact CRUD
- [x] app/routers/export.py — Markdown + ZIP export

## Phase 5 — Frontend Core
- [x] Vite + React project init with Tailwind
- [x] src/api/client.js — All API calls + SSE streaming helper
- [x] src/context/AppContext.jsx — Global state (projects, active project, tab)
- [x] src/hooks/useProjects.js
- [x] src/hooks/useGenerate.js — Streaming hook
- [x] src/hooks/useChat.js

## Phase 6 — Frontend Components
- [x] src/components/Sidebar — Project list, new project button
- [x] src/components/StatusBar — Ollama connection indicator
- [x] src/components/ModelSelector — Dropdown for Ollama models
- [x] src/components/MarkdownViewer — react-markdown with syntax highlight
- [x] src/components/GenerateButton — With loading/streaming state
- [x] src/components/TabBar — Artifact type tabs
- [x] src/pages/WorkspacePage.jsx — Main layout
- [x] src/App.jsx — Root with context provider

## Phase 7 — Generation Views
- [x] SpecView — Requirements input + generated spec viewer
- [x] ArchitectureView
- [x] SchemaView
- [x] APIView
- [x] CodeView (Backend + Frontend sub-tabs)
- [x] TestsView
- [x] ChatView — Message list + streaming input

## Phase 8 — Polish & Docker
- [x] Error handling (Ollama down, generation fail)
- [x] Copy-to-clipboard for all artifacts
- [x] Export full spec as .md download
- [x] Docker Compose full stack test
- [x] README.md with setup instructions
- [x] Final integration test: idea → full spec end-to-end

---

## Definition of Done
- Each task: code written, tested manually, no console errors
- All P0 requirements from requirements.md implemented
- `docker compose up` brings up full working stack
- Complete idea → spec flow works in under 3 minutes

---

**Status:** ✅ Approved
**Next Phase:** Implementation
