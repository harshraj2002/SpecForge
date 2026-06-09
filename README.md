# ⚡ SpecForge — AI-Powered Spec-to-Code Generator

> Transform a plain-English project idea into complete software specifications,
> architecture diagrams, database schemas, REST API definitions, folder structures,
> and starter code — all running **100 % locally** using Ollama. No API keys. No cloud.

---

## ✨ Features

| Category | What you get |
|----------|-------------|
| **Spec Generation** | Requirements doc with user stories, P0/P1/P2 features, NFRs, constraints |
| **Architecture** | ASCII system diagram, tech-stack table, component breakdown |
| **DB Schema** | SQLAlchemy 2.0 models, ER diagram, SQL DDL — migration-ready |
| **REST API** | FastAPI routes, Pydantic schemas, OpenAPI-compatible output |
| **Folder Structure** | Full directory tree with per-file purpose comments |
| **Backend Code** | FastAPI app: routers, services, repositories, error handling |
| **Frontend Code** | React + Vite + Tailwind: components, hooks, API client |
| **Test Suite** | pytest + React Testing Library: happy path, edge, error cases |
| **README** | Complete project README auto-generated from your spec |
| **Chat Assistant** | Context-aware AI chat that knows your entire project spec |
| **Export** | Download full spec as `.md` or all artifacts as `.zip` |
| **Multi-project** | Unlimited local projects, all persisted in SQLite |
| **Model Selector** | Switch Ollama models per project at any time from the UI |

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 · Vite 5 · TailwindCSS 3 · react-markdown |
| Backend | FastAPI 0.110 · Python 3.11+ · Pydantic v2 |
| Database | SQLite via SQLAlchemy 2.0 async (aiosqlite) |
| AI Runtime | Ollama (local LLM — no internet required) |
| Recommended Models | `qwen2.5-coder:7b` · `deepseek-coder:6.7b` |
| DevOps | Docker · Docker Compose · Nginx (SSE-safe proxy) |

---

## 📋 Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Python | 3.11+ | [python.org](https://python.org) |
| Node.js | 20+ | [nodejs.org](https://nodejs.org) |
| Ollama | latest | [ollama.com](https://ollama.com) |
| Docker | optional | [docker.com](https://docker.com) |

---

## 🚀 Quick Start

### Option A — Manual (recommended for development)

```bash
# 1. Clone
git clone https://github.com/yourname/specforge.git
cd specforge

# 2. Start Ollama and pull a model
ollama serve &
ollama pull qwen2.5-coder:7b          # ~4.5 GB
# optional second model
ollama pull deepseek-coder:6.7b       # ~3.8 GB

# 3. Backend
cd backend
python -m venv venv
source venv/bin/activate              # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000

# 4. Frontend  (new terminal)
cd frontend
npm install
npm run dev

# 5. Open http://localhost:5173
```

### Option B — Docker Compose

```bash
# Ollama must be running on your host first
ollama serve &
ollama pull qwen2.5-coder:7b

docker compose up --build

# Open http://localhost:5173
```

---

## 🎮 How to Use

1. **Create a project** — Click "New Project" in the sidebar, enter a name, and pick an Ollama model from the dropdown.
2. **Describe your idea** — Type a plain-English description in the "Project Requirement" box (the more detail, the better the output).
3. **Generate** — Click **Generate All Artifacts** to stream all 9 artifact types automatically, or click **Regenerate [Tab]** to refresh just the currently visible tab.
4. **Switch models** — Click the model badge in the top-right header to open the model picker and switch at any time. The change is saved immediately.
5. **Clear & regenerate** — Each artifact tab has a **Clear** button (trash icon, top-right of the content area) to wipe that artifact so you can regenerate it with a different prompt or model.
6. **Chat** — Open the **Chat** tab to ask the AI questions. It has full context of your generated spec.
7. **Export** — Click **.md** or **.zip** in the header to download your full spec.

---

## 📁 Project Structure

```
specforge/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entry, CORS, lifespan
│   │   ├── config.py                # Pydantic settings (env vars)
│   │   ├── database.py              # Async SQLAlchemy engine + session
│   │   ├── models/                  # ORM: Project, Artifact, ChatMessage
│   │   ├── schemas/                 # Pydantic v2 request/response schemas
│   │   ├── routers/
│   │   │   ├── projects.py          # CRUD  /api/projects
│   │   │   ├── generate.py          # SSE   /api/generate/artifact|all
│   │   │   ├── artifacts.py         # CRUD  /api/artifacts/{pid}/{type}
│   │   │   ├── chat.py              # SSE   /api/chat/{pid}
│   │   │   └── export.py            # DL    /api/export/{pid}/markdown|zip
│   │   ├── services/
│   │   │   ├── generation_service.py  # Prompt → Ollama → SSE → DB save
│   │   │   ├── chat_service.py        # History + context-aware prompts
│   │   │   ├── project_service.py     # Project CRUD
│   │   │   └── export_service.py      # Markdown + ZIP assembly
│   │   ├── ai/
│   │   │   ├── ollama_client.py     # Async httpx client, streaming
│   │   │   └── stream_handler.py    # SSE encoding helpers
│   │   └── prompts/
│   │       └── templates.py         # 9 artifact prompt templates + chat
│   ├── tests/                       # 34 pytest tests (all passing)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   └── src/
│       ├── api/client.js            # All API calls + SSE ReadableStream reader
│       ├── context/AppContext.jsx   # Global state (useReducer)
│       ├── hooks/
│       │   ├── useGenerate.js       # Streaming artifact generation
│       │   ├── useChat.js           # Chat with optimistic UI
│       │   └── useProjects.js       # Project CRUD convenience hook
│       ├── components/
│       │   ├── Sidebar/             # Project list + new-project form
│       │   ├── ModelSelector/       # Ollama model switcher dropdown
│       │   ├── StatusBar/           # Ollama connection indicator
│       │   ├── MarkdownViewer/      # Rendered MD + Copy + Clear buttons
│       │   └── ChatView/            # Streaming chat interface
│       └── pages/WorkspacePage.jsx  # Main layout
│
├── spec/001-specforge/              # Spec-driven dev docs for this project
│   ├── requirements.md
│   ├── design.md
│   └── tasks.md
│
└── docker-compose.yml
```

---

## 🔌 API Reference

### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/projects` | List all projects |
| POST | `/api/projects` | Create project |
| GET | `/api/projects/{id}` | Get project |
| PUT | `/api/projects/{id}` | Update name / model |
| DELETE | `/api/projects/{id}` | Delete project + all artifacts |
| GET | `/api/projects/{id}/artifacts` | List all artifacts for project |

### Generation (Server-Sent Events)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/generate/artifact` | Stream single artifact type |
| POST | `/api/generate/all` | Stream all 9 artifacts sequentially |
| GET | `/api/generate/models` | List installed Ollama models |
| GET | `/api/generate/health` | Ollama connectivity check |

### Artifacts
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/artifacts/{project_id}/{type}` | Get single artifact |
| DELETE | `/api/artifacts/{project_id}/{type}` | Delete single artifact |

Valid `type` values: `spec` · `architecture` · `schema` · `api` · `folders` · `backend` · `frontend` · `tests` · `readme`

### Chat (Server-Sent Events)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/chat/{project_id}` | Get chat history |
| POST | `/api/chat/{project_id}` | Send message + stream response |
| DELETE | `/api/chat/{project_id}` | Clear chat history |

### Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/export/{project_id}/markdown` | Download full spec as `.md` |
| GET | `/api/export/{project_id}/zip` | Download all artifacts as `.zip` |

---

## 🤖 Ollama Model Guide

| Model | Size | Best for |
|-------|------|----------|
| `qwen2.5-coder:7b` | ~4.5 GB | Code gen, schemas, APIs — **recommended** |
| `deepseek-coder:6.7b` | ~3.8 GB | Code gen, fast responses |
| `llama3.2:3b` | ~2 GB | Fast specs on low-RAM machines |
| `mistral:7b` | ~4.1 GB | Strong spec/requirements writing |
| `codellama:7b` | ~3.8 GB | Alternative code generator |

```bash
ollama pull qwen2.5-coder:7b     # recommended
ollama list                       # see installed models
```

The model selector dropdown in the UI reflects `ollama list` in real time.

---

## ⚙️ Environment Variables

```env
# backend/.env  (copy from .env.example)

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_DEFAULT_MODEL=qwen2.5-coder:7b
OLLAMA_TIMEOUT=120

DATABASE_URL=sqlite+aiosqlite:///./specforge.db

CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

No secrets, tokens, or API keys required.

---

## 🧪 Running Tests

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest tests/ -v

# Expected: 34 passed
```

---

## 🔧 Troubleshooting

**Ollama shows offline (red dot in sidebar)**
```bash
ollama serve          # start Ollama
ollama list           # confirm models are installed
```

**"Model not found" error during generation**
```bash
ollama pull qwen2.5-coder:7b   # pull the model first
```

**DB Schema / Folders / Backend tabs blank after generation**
- This was a SQLite session contention bug — fixed in `generation_service.py`.
- Each artifact now saves with an independent DB session.

**Tokens appear garbled / as base64**
- SSE tokens are base64-encoded by the backend to protect newline-containing markdown from breaking SSE frames.
- The frontend decodes them automatically in `src/api/client.js`.
- If you see raw base64, ensure you're running the latest `client.js`.

**Frontend can't reach backend**
- In dev mode, Vite proxies `/api/*` to `http://localhost:8000` via `vite.config.js`.
- Make sure the backend is running on port 8000.

**Docker: Ollama unreachable from container**
- The compose file uses `host.docker.internal` to reach Ollama on the host.
- On Linux, ensure `extra_hosts: host.docker.internal:host-gateway` is supported (Docker 20.10+).

---

## 🏗 Spec-Driven Development

SpecForge was built using its own spec-driven workflow. The full living documentation lives in `spec/001-specforge/`:

| File | Contents |
|------|----------|
| `requirements.md` | 13 user stories, P0/P1/P2 features, NFRs, constraints, success metrics |
| `design.md` | System architecture, 5-layer design, data model, API contracts, component tree |
| `tasks.md` | 8-phase implementation checklist with phase-gate approval markers |

Each phase was explicitly approved (`.requirements-approved`, `.design-approved`, `.tasks-approved`) before the next phase began — exactly the workflow SpecForge enforces for your projects.

---

## 📄 License

MIT — free to use, modify, and distribute.