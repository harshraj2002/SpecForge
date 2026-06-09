# SpecForge — System Diagrams

---

## 1. Swimlane Diagram

```mermaid
flowchart TD
    subgraph USER["🧑 User"]
        U1([Open App])
        U2([Create Project + Pick Model])
        U3([Enter Requirement])
        U4([Click Generate All])
        U5([View Artifacts in Tabs])
        U6([Switch / Clear Artifact])
        U7([Chat with AI])
        U8([Export .md / .zip])
    end

    subgraph FRONTEND["⚛️ Frontend — React + Vite"]
        F1[Sidebar / Project List]
        F2[ModelSelector Dropdown]
        F3[WorkspacePage / Requirement Input]
        F4[useGenerate Hook / SSE Stream Reader]
        F5[AppContext / Global State]
        F6[MarkdownViewer / Render + Copy + Clear]
        F7[ChatView / Optimistic UI]
        F8[API Client / fetch + ReadableStream]
    end

    subgraph BACKEND["🐍 Backend — FastAPI"]
        B1[POST /api/projects]
        B2[PUT /api/projects/id - Model update]
        B3[POST /api/generate/all - StreamingResponse SSE]
        B4[GenerationService / Orchestrator]
        B5[POST /api/chat/pid - StreamingResponse SSE]
        B6[ChatService / Context Builder]
        B7[DELETE /api/artifacts/pid/type]
        B8[GET /api/export/pid/markdown or zip]
    end

    subgraph AI["🤖 AI Layer — Ollama"]
        A1[PromptTemplates / 9 artifact types]
        A2[OllamaClient / httpx async stream]
        A3[Ollama LLM / localhost:11434]
        A4[Base64 Token Encoder]
    end

    subgraph DB["🗄️ Database — SQLite"]
        D1[(projects)]
        D2[(artifacts)]
        D3[(chat_messages)]
    end

    U1 --> F1
    U2 --> F1 --> B1 --> D1
    U2 --> F2 --> B2 --> D1
    U3 --> F3
    U4 --> F3 --> F4 --> F8
    F8 --> B3 --> B4
    B4 --> A1 --> A2 --> A3
    A3 -->|token stream| A2 --> A4 --> B4
    B4 -->|SSE base64 tokens| F8 --> F4
    F4 -->|decoded tokens| F5 --> F6
    B4 -->|save complete artifact| D2
    U5 --> F6
    U6 --> F6 -->|DELETE| B7 --> D2
    U7 --> F7 --> F8 --> B5 --> B6
    B6 --> D3
    B6 --> D2
    B6 --> A2
    A3 -->|token stream| B6 -->|SSE tokens| F7
    B6 -->|save messages| D3
    U8 --> F8 --> B8 --> D2

    style USER fill:#1e3a5f,color:#fff,stroke:#3b82f6
    style FRONTEND fill:#1e3a5f,color:#fff,stroke:#3b82f6
    style BACKEND fill:#14304a,color:#fff,stroke:#0d9488
    style AI fill:#1a2d1e,color:#fff,stroke:#10b981
    style DB fill:#2d1a14,color:#fff,stroke:#f59e0b
```

---

## 2. Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant FE  as Frontend React
    participant API as FastAPI :8000
    participant DB  as SQLite
    participant PT  as Prompt Templates
    participant OL  as Ollama LLM :11434

    rect rgb(20, 40, 80)
        Note over FE,OL: App Startup
        FE  ->> API: GET /api/projects
        API ->> DB:  SELECT * FROM projects
        DB  -->> API: rows
        API -->> FE:  projects[]
        FE  ->> API: GET /api/generate/models
        API ->> OL:  GET /api/tags
        OL  -->> API: installed models
        API -->> FE:  models + available true
        Note over FE: Sidebar renders - Ollama green dot
    end

    rect rgb(10, 50, 35)
        Note over User,DB: Create Project
        User ->> FE:  Enter name + pick model
        FE   ->> API: POST /api/projects
        API  ->> DB:  INSERT INTO projects
        DB   -->> API: project id name model
        API  -->> FE:  201 ProjectResponse
        FE   ->> FE:  Add to sidebar set active
    end

    rect rgb(30, 30, 60)
        Note over User,DB: Switch Ollama Model
        User ->> FE:  Click model badge pick new model
        FE   ->> API: PUT /api/projects/id with model
        API  ->> DB:  UPDATE projects SET model
        DB   -->> API: updated row
        API  -->> FE:  ProjectResponse
        FE   ->> FE:  Update state badge refreshes
    end

    rect rgb(50, 25, 10)
        Note over User,OL: Generate All Artifacts - SSE Streaming
        User ->> FE:  Type requirement then Generate All
        FE   ->> API: POST /api/generate/all
        API  ->> DB:  SELECT project WHERE id
        DB   -->> API: project row

        loop For each of 9 artifact types
            API -->> FE: data TYPE marker
            FE  ->> FE: Switch active tab
            API ->> PT: build_prompt type requirement
            PT  -->> API: system_prompt user_prompt
            API ->> OL:  POST /api/generate stream true

            loop Token by token
                OL  -->> API: response token done false
                API ->> API: base64 encode token
                API -->> FE: data base64token
                FE  ->> FE: atob decode append to MarkdownViewer
            end

            OL  -->> API: done true
            API ->> DB:  UPSERT artifact independent session
            DB  -->> API: saved
        end

        API -->> FE: data DONE
        FE  ->> FE: isGenerating false all tabs green dot
    end

    rect rgb(40, 20, 50)
        Note over User,DB: Clear and Regenerate Single Artifact
        User ->> FE:  Click Clear on DB Schema tab
        FE   ->> API: DELETE /api/artifacts/pid/schema
        API  ->> DB:  DELETE FROM artifacts WHERE type schema
        DB   -->> API: ok
        API  -->> FE:  204 No Content
        FE   ->> FE:  Clear artifact from state

        User ->> FE:  Click Regenerate DB Schema
        FE   ->> API: POST /api/generate/artifact type schema
        API  ->> PT:  build_prompt schema requirement
        PT   -->> API: prompts
        API  ->> OL:  stream true

        loop Tokens
            OL  -->> API: token
            API -->> FE:  data base64token
            FE  ->> FE:  append to MarkdownViewer
        end

        API  ->> DB:  UPSERT artifact
        API  -->> FE:  data DONE
    end

    rect rgb(10, 45, 40)
        Note over User,OL: Context-Aware Chat
        User ->> FE:  Type question then Enter
        FE   ->> FE:  Optimistic user + assistant bubbles
        FE   ->> API: POST /api/chat/project_id
        API  ->> DB:  INSERT chat_messages role user
        DB   -->> API: ok
        API  ->> DB:  SELECT history + spec artifact
        DB   -->> API: messages and spec content
        API  ->> PT:  build_chat_prompt spec history message
        PT   -->> API: context-aware full prompt
        API  ->> OL:  stream true

        loop Tokens
            OL  -->> API: token
            API -->> FE:  data base64token
            FE  ->> FE:  append to assistant bubble live
        end

        API  ->> DB:  INSERT chat_messages role assistant
        API  -->> FE:  data DONE
        FE   ->> API: GET /api/chat/pid reload with server IDs
        API  -->> FE:  messages[]
    end

    rect rgb(20, 45, 10)
        Note over User,DB: Export
        alt Markdown export
            User ->> FE:  Click .md
            FE   ->> API: GET /api/export/pid/markdown
            API  ->> DB:  SELECT all artifacts
            DB   -->> API: artifacts[]
            API  ->> API: Concatenate into single doc
            API  -->> FE:  text/markdown attachment
            FE   ->> User: Browser downloads spec.md
        else ZIP export
            User ->> FE:  Click .zip
            FE   ->> API: GET /api/export/pid/zip
            API  ->> DB:  SELECT all artifacts
            DB   -->> API: artifacts[]
            API  ->> API: Build ZIP with per-artifact md files
            API  -->> FE:  application/zip
            FE   ->> User: Browser downloads specforge.zip
        end
    end

    rect rgb(60, 15, 15)
        Note over FE,OL: Error Handling
        alt Ollama offline
            FE   ->>  API: GET /api/generate/health
            API  -x   OL:  Connection refused
            API  -->> FE:  ollama_available false
            FE   ->> User: Red dot - Run ollama serve
        else Model not installed
            API  ->>  OL:  generate model missing
            OL   -->> API: 404
            API  -->> FE:  data ERROR ollama pull needed
            FE   ->> User: Error banner with fix
        else Timeout over 120s
            Note over API,OL: timeout exceeded
            API  ->> DB:  Save partial content
            API  -->> FE:  data ERROR Timeout
            FE   ->> User: Error banner partial content shown
        end
    end
```

---

## 3. Solution Flow Diagram

```mermaid
flowchart TD
    START([Developer has an idea]) --> INPUT

    subgraph INPUT["Step 1 - Requirement Input"]
        direction LR
        I1[Create Project in Sidebar] --> I2[Select Ollama Model] --> I3[Type plain-English requirement]
    end

    INPUT --> GEN

    subgraph GEN["Step 2 - AI Generation Pipeline"]
        direction TB
        G1[Click Generate All] --> G2[POST /api/generate/all]
        G2 --> G3{For each of 9 artifact types}

        G3 --> G4A[spec]
        G3 --> G4B[architecture]
        G3 --> G4C[schema]
        G3 --> G4D[api]
        G3 --> G4E[folders]
        G3 --> G4F[backend]
        G3 --> G4G[frontend]
        G3 --> G4H[tests]
        G3 --> G4I[readme]

        G4A & G4B & G4C & G4D & G4E & G4F & G4G & G4H & G4I --> G5

        G5[PromptTemplates builds expert prompt] --> G6[OllamaClient streams tokens]
        G6 --> G7[Base64 encode - SSE safe]
        G7 --> G8[Save to SQLite independent session]
    end

    GEN --> VIEW

    subgraph VIEW["Step 3 - Review and Refine"]
        direction LR
        V1[Tabs show green dot when ready] --> V2[MarkdownViewer renders content]
        V2 --> V3{Happy with output?}
        V3 -->|No - clear tab| V4[Delete artifact and regenerate]
        V3 -->|Change model| V5[ModelSelector switches model]
        V4 & V5 --> V2
        V3 -->|Yes| V6[All 9 tabs populated]
    end

    VIEW --> CHAT

    subgraph CHAT["Step 4 - AI Chat Assistant"]
        direction LR
        C1[Open Chat tab] --> C2[Ask questions about the spec]
        C2 --> C3[ChatService injects spec + history]
        C3 --> C4[Ollama streams context-aware answer]
        C4 --> C5[Persisted in SQLite per project]
        C5 --> C2
    end

    CHAT --> EXPORT

    subgraph EXPORT["Step 5 - Export"]
        direction LR
        E1{Choose format}
        E1 -->|.md| E2[Single markdown full spec]
        E1 -->|.zip| E3[ZIP with one .md per artifact]
        E2 & E3 --> E4[Download to local machine]
    end

    EXPORT --> DONE([Project scaffold ready to build])

    subgraph ARTIFACTS["9 Artifacts Generated"]
        direction TB
        AR1[Requirements Spec]
        AR2[Architecture Diagram]
        AR3[Database Schema]
        AR4[REST API Design]
        AR5[Folder Structure]
        AR6[Backend Code]
        AR7[Frontend Code]
        AR8[Test Suite]
        AR9[README]
    end

    GEN -.->|produces| ARTIFACTS

    subgraph LOCAL["100% Local - No Cloud"]
        L1[Ollama localhost:11434]
        L2[SQLite local file]
        L3[No API keys - No internet]
    end

    GEN -.->|uses| LOCAL

    style START fill:#1e3a8a,color:#fff,stroke:#3b82f6
    style DONE  fill:#14532d,color:#fff,stroke:#10b981
    style INPUT fill:#1e3a5f,color:#fff,stroke:#3b82f6
    style GEN   fill:#1c2940,color:#fff,stroke:#f59e0b
    style VIEW  fill:#1c2940,color:#fff,stroke:#0d9488
    style CHAT  fill:#1c2940,color:#fff,stroke:#8b5cf6
    style EXPORT fill:#1c2940,color:#fff,stroke:#10b981
    style ARTIFACTS fill:#1a2e1a,color:#fff,stroke:#10b981
    style LOCAL fill:#2a1a10,color:#fff,stroke:#f59e0b
```