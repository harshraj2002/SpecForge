# Technical Design: SpecForge

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER                           │
│   React 18 + Vite + TailwindCSS                                 │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │ WorkspaceSidebar│ │ SpecEditor  │  │  ArtifactViewer    │   │
│  │ (projects)   │  │ (input+chat) │  │  (rendered MD)     │   │
│  └──────────────┘  └──────────────┘  └────────────────────┘   │
└─────────────────────────────┬───────────────────────────────────┘
                              │ HTTP / SSE (streaming)
┌─────────────────────────────▼───────────────────────────────────┐
│                       BACKEND API LAYER                         │
│   FastAPI + Python 3.11                                         │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │ /projects    │  │ /generate    │  │ /chat              │   │
│  │ (CRUD)       │  │ (streaming)  │  │ (context-aware)    │   │
│  └──────────────┘  └──────────────┘  └────────────────────┘   │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    SERVICE LAYER                         │  │
│  │  ProjectService | GenerationService | ChatService        │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────┬───────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │
┌────────▼────────┐  ┌────────▼────────┐  ┌───────▼─────────┐
│   AI SERVICE    │  │  PROMPT LAYER   │  │  DATABASE LAYER  │
│   LAYER         │  │                 │  │                  │
│                 │  │ PromptTemplate  │  │  SQLite          │
│ OllamaClient    │  │ PromptBuilder   │  │  SQLAlchemy      │
│ StreamHandler   │  │ ContextInjector │  │  Alembic         │
│ ModelSelector   │  │                 │  │                  │
└────────┬────────┘  └─────────────────┘  └──────────────────┘
         │
┌────────▼────────┐
│  OLLAMA (local) │
│  :11434         │
│  qwen2.5-coder  │
│  deepseek-coder │
└─────────────────┘
```

---

## Technology Stack

### Frontend
- **Framework:** React 18 (functional components + hooks)
- **Build Tool:** Vite 5
- **Styling:** TailwindCSS 3
- **Markdown:** react-markdown + remark-gfm + rehype-highlight
- **HTTP Client:** fetch (native SSE for streaming)
- **State:** React Context + useReducer (no Redux needed for MVP)
- **Icons:** lucide-react

### Backend
- **Framework:** FastAPI 0.110+
- **Language:** Python 3.11+
- **ORM:** SQLAlchemy 2.0 (async)
- **Validation:** Pydantic v2
- **DB:** SQLite (aiosqlite driver)
- **Streaming:** StreamingResponse (Server-Sent Events)
- **CORS:** fastapi.middleware.cors

### AI Runtime
- **Engine:** Ollama (local, no API key)
- **API:** http://localhost:11434/api/generate
- **Client:** httpx (async)
- **Streaming:** chunked JSON line-by-line parsing

### DevOps
- **Containerization:** Docker + Docker Compose
- **Environment:** .env files (no secrets required for MVP)

---

## Data Model

```sql
-- Projects table
CREATE TABLE projects (
    id          TEXT PRIMARY KEY,          -- UUID
    name        TEXT NOT NULL,
    description TEXT,
    model       TEXT NOT NULL DEFAULT 'qwen2.5-coder:7b',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Artifacts table (generated outputs per project)
CREATE TABLE artifacts (
    id          TEXT PRIMARY KEY,          -- UUID
    project_id  TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    type        TEXT NOT NULL,             -- 'spec'|'architecture'|'schema'|'api'|
                                           --   'folders'|'backend'|'frontend'|'tests'
    content     TEXT NOT NULL,             -- Markdown string
    model       TEXT NOT NULL,
    prompt_used TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Chat messages table
CREATE TABLE chat_messages (
    id          TEXT PRIMARY KEY,
    project_id  TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    role        TEXT NOT NULL,             -- 'user' | 'assistant'
    content     TEXT NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## API Design

### Projects
| Method | Path | Description |
|--------|------|-------------|
| GET    | /api/projects | List all projects |
| POST   | /api/projects | Create project |
| GET    | /api/projects/{id} | Get project + artifacts |
| PUT    | /api/projects/{id} | Update project |
| DELETE | /api/projects/{id} | Delete project |

### Generation (Streaming SSE)
| Method | Path | Description |
|--------|------|-------------|
| POST   | /api/generate/spec | Generate full spec (streaming) |
| POST   | /api/generate/artifact | Generate single artifact (streaming) |
| GET    | /api/generate/models | List available Ollama models |

### Artifacts
| Method | Path | Description |
|--------|------|-------------|
| GET    | /api/artifacts/{project_id} | List artifacts for project |
| GET    | /api/artifacts/{id} | Get single artifact |
| DELETE | /api/artifacts/{id} | Delete artifact |

### Chat
| Method | Path | Description |
|--------|------|-------------|
| GET    | /api/chat/{project_id} | Get chat history |
| POST   | /api/chat/{project_id} | Send message (streaming SSE) |
| DELETE | /api/chat/{project_id} | Clear history |

### Export
| Method | Path | Description |
|--------|------|-------------|
| GET    | /api/export/{project_id}/markdown | Export full spec as .md |
| GET    | /api/export/{project_id}/zip | Export all generated files as .zip |

---

## Prompt Architecture

Each generation type has a dedicated prompt template:

```
SYSTEM_PROMPT (role definition)
    + CONTEXT_BLOCK (project description)
    + ARTIFACT_PROMPT (specific task instructions)
    + FORMAT_INSTRUCTIONS (output format)
```

Templates stored as Python strings in `app/prompts/templates.py`.

---

## Frontend Component Tree

```
App
├── Layout
│   ├── Sidebar
│   │   ├── ProjectList
│   │   │   └── ProjectItem
│   │   └── NewProjectButton
│   └── MainPanel
│       ├── ProjectHeader
│       ├── TabBar (Spec | Architecture | Schema | API | Code | Tests | Chat)
│       └── TabContent
│           ├── SpecView (MarkdownViewer + GenerateButton)
│           ├── ArchitectureView
│           ├── SchemaView
│           ├── APIView
│           ├── CodeView (Backend | Frontend tabs)
│           ├── TestsView
│           └── ChatView
│               ├── MessageList
│               └── ChatInput
├── NewProjectModal
├── ModelSelector
└── StatusBar (Ollama connection indicator)
```

---

## Security Considerations (Local MVP)
- No auth (intentional, local only)
- CORS restricted to localhost origins
- Input length capped at 10,000 chars to prevent runaway prompts
- No file system write outside `./workspace/` directory
- SQL parameterized queries via SQLAlchemy ORM

---

## Error Handling Strategy
- Ollama unreachable → 503 with friendly message
- Model not found → 404 with list of available models
- Generation timeout (>120s) → 408 with partial result saved
- DB errors → 500 with rollback
- Frontend: error banner, retry button, partial content still shown

---

## Folder Structure

```
specforge/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entry
│   │   ├── config.py                # Settings (env vars)
│   │   ├── database.py              # SQLAlchemy async engine
│   │   ├── models/                  # SQLAlchemy ORM models
│   │   │   ├── project.py
│   │   │   ├── artifact.py
│   │   │   └── chat_message.py
│   │   ├── schemas/                 # Pydantic schemas
│   │   │   ├── project.py
│   │   │   ├── artifact.py
│   │   │   └── chat.py
│   │   ├── routers/                 # FastAPI routers
│   │   │   ├── projects.py
│   │   │   ├── generate.py
│   │   │   ├── artifacts.py
│   │   │   ├── chat.py
│   │   │   └── export.py
│   │   ├── services/                # Business logic
│   │   │   ├── project_service.py
│   │   │   ├── generation_service.py
│   │   │   ├── chat_service.py
│   │   │   └── export_service.py
│   │   ├── ai/                      # Ollama integration
│   │   │   ├── ollama_client.py
│   │   │   └── stream_handler.py
│   │   └── prompts/                 # Prompt templates
│   │       └── templates.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── api/                     # API client functions
│   │   │   └── client.js
│   │   ├── components/
│   │   │   ├── Sidebar/
│   │   │   ├── TabBar/
│   │   │   ├── MarkdownViewer/
│   │   │   ├── ChatView/
│   │   │   ├── GenerateButton/
│   │   │   └── StatusBar/
│   │   ├── context/
│   │   │   └── AppContext.jsx
│   │   ├── hooks/
│   │   │   ├── useProjects.js
│   │   │   ├── useGenerate.js
│   │   │   └── useChat.js
│   │   └── pages/
│   │       └── WorkspacePage.jsx
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

**Status:** ✅ Approved
**Next Phase:** Tasks
