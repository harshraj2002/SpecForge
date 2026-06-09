"""
app/prompts/templates.py
All prompt templates for SpecForge artifact generation.

Design principles:
- Each template has: SYSTEM (role) + USER (instruction + format)
- Explicit output format instructions keep responses structured
- "Return ONLY markdown" prevents chatty preambles
- Templates are plain Python strings — easy to edit and version
"""

# ─────────────────────────────────────────────────────────────────────────────
# Shared system prompt — sets the AI's persona for all generation tasks
# ─────────────────────────────────────────────────────────────────────────────

BASE_SYSTEM = """You are SpecForge, a senior AI software architect and full-stack engineer.
Your job is to generate precise, production-ready software specifications and code.
Always respond in clean, well-structured Markdown.
Do not add conversational preamble or closing remarks — output ONLY the requested artifact.
Use code blocks with language tags for all code snippets."""


# ─────────────────────────────────────────────────────────────────────────────
# Individual artifact prompts
# Each is a function that takes the user's project description and returns
# a fully formed prompt string.
# ─────────────────────────────────────────────────────────────────────────────

def spec_prompt(requirement: str) -> str:
    return f"""Generate a complete Software Requirements Specification (SRS) for the following project:

## Project Description
{requirement}

## Required Sections (produce ALL of them)

### 1. Feature Overview
A 3–5 sentence executive summary.

### 2. User Stories
At least 5 user stories in the format:
**As a** [role], **I want to** [action] **so that** [benefit].
Include acceptance criteria for each.

### 3. Functional Requirements
Categorized as:
- **P0 (Must Have):** Critical features
- **P1 (Should Have):** Important features
- **P2 (Nice to Have):** Future enhancements

### 4. Non-Functional Requirements
Cover: Performance, Security, Scalability, Usability, Reliability

### 5. Technical Constraints
Languages, frameworks, platforms, compatibility requirements.

### 6. Out of Scope
Explicitly list what is NOT included in this version.

### 7. Success Metrics
Measurable criteria to determine if the project is successful.

Return ONLY the markdown document. No preamble."""


def architecture_prompt(requirement: str) -> str:
    return f"""Generate a complete System Architecture document for:

## Project Description
{requirement}

## Required Sections

### 1. Architecture Overview
ASCII diagram showing all system layers and their connections.

### 2. Technology Stack
A table with: Layer | Technology | Version | Reason

### 3. System Components
Describe each major component: purpose, responsibilities, interfaces.

### 4. Data Flow
Step-by-step description of the main data flow through the system.

### 5. Integration Points
External services, APIs, or systems this project integrates with.

### 6. Deployment Architecture
How the system is deployed (local, Docker, cloud, etc.)

### 7. Scalability Considerations
How the architecture supports future growth.

Return ONLY the markdown document. No preamble."""


def schema_prompt(requirement: str) -> str:
    return f"""Generate a complete Database Schema for:

## Project Description
{requirement}

## Required Output

### 1. Entity Relationship Overview
ASCII ER diagram showing all tables and relationships.

### 2. Table Definitions
For EACH table provide:
- Table name and purpose
- All columns: name | type | constraints | description
- Primary keys, foreign keys, indexes

### 3. SQLAlchemy Models (Python)
Complete SQLAlchemy 2.0 ORM model code for all tables.
Use `Mapped` and `mapped_column` syntax.

### 4. SQL DDL
Raw SQL CREATE TABLE statements (SQLite compatible).

### 5. Seed Data (Optional)
Sample INSERT statements for testing.

Return ONLY the markdown document with proper code blocks. No preamble."""


def api_prompt(requirement: str) -> str:
    return f"""Generate a complete REST API Specification for:

## Project Description
{requirement}

## Required Output

### 1. API Overview
Base URL, versioning strategy, content type, error format.

### 2. Endpoints Table
| Method | Path | Description | Auth |

### 3. Detailed Endpoint Specs
For EACH endpoint:
- Method, path, description
- Request body (JSON schema)
- Response body (JSON schema)
- Status codes and error responses
- Example request/response

### 4. Pydantic Schemas (Python)
Complete Pydantic v2 request/response models.

### 5. FastAPI Router Code
Complete FastAPI router implementation with all endpoints.

Return ONLY the markdown document with proper code blocks. No preamble."""


def folders_prompt(requirement: str) -> str:
    return f"""Generate a complete Project Folder Structure for:

## Project Description
{requirement}

## Required Output

### 1. Directory Tree
Complete folder/file tree using ASCII art (like `tree` command output).
Include ALL files with brief inline comments explaining each file's purpose.

### 2. Key Files Explained
For the 10 most important files, explain:
- Purpose
- What it contains
- How it connects to other files

### 3. Naming Conventions
Explain the naming conventions used for files, folders, variables, and functions.

### 4. Architecture Pattern
Identify the architecture pattern used (MVC, Clean Architecture, Layered, etc.)
and explain how the folder structure reflects it.

Return ONLY the markdown document. No preamble."""


def backend_prompt(requirement: str) -> str:
    return f"""Generate complete Backend Starter Code for:

## Project Description
{requirement}

## Required Output

Generate production-ready FastAPI backend code including:

### 1. main.py
Complete FastAPI application with CORS, lifespan, and router registration.

### 2. config.py
Settings using pydantic-settings with environment variable support.

### 3. database.py
Async SQLAlchemy setup with session dependency.

### 4. Core Service Layer
The most important service class with full CRUD implementation.

### 5. Core Router
Complete FastAPI router with all CRUD endpoints, proper status codes,
error handling, and response models.

### 6. Error Handling
Custom exception classes and global exception handlers.

### 7. Environment Variables (.env.example)
All required environment variables with example values.

Each file should be in a separate code block labeled with its path.
Return ONLY the markdown document. No preamble."""


def frontend_prompt(requirement: str) -> str:
    return f"""Generate complete Frontend Starter Code for:

## Project Description
{requirement}

## Tech Stack: React 18 + Vite + TailwindCSS

## Required Output

### 1. App.jsx
Root component with routing setup (React Router v6).

### 2. API Client (src/api/client.js)
All API functions with fetch, error handling, and loading states.

### 3. Main Page Component
The primary page with full layout, state management, and API integration.

### 4. Key Reusable Components (at least 3)
Complete component code with props, state, and TailwindCSS styling.

### 5. Custom Hooks (at least 2)
Data fetching hooks with loading/error states.

### 6. package.json
With all required dependencies.

### 7. tailwind.config.js
Tailwind configuration.

Each file should be in a separate code block labeled with its path.
Return ONLY the markdown document. No preamble."""


def tests_prompt(requirement: str) -> str:
    return f"""Generate complete Test Cases for:

## Project Description
{requirement}

## Required Output

### 1. Testing Strategy
Overview of testing approach, tools, and coverage goals.

### 2. Backend Tests (pytest)
- Unit tests for service layer functions
- Integration tests for API endpoints using httpx TestClient
- At least 3 test cases per major feature (happy path, edge case, error case)

### 3. Frontend Tests (Vitest + React Testing Library)
- Component render tests
- User interaction tests
- API mock tests

### 4. Test Data Factories
Helper functions for generating test data.

### 5. CI Test Configuration
pytest.ini or pyproject.toml test settings.

Each test file in a separate code block labeled with its path.
Return ONLY the markdown document. No preamble."""


def readme_prompt(requirement: str) -> str:
    return f"""Generate a complete README.md for:

## Project Description
{requirement}

## Required Sections

# Project Name
Badges, one-liner description.

## Features
Bullet list of key features.

## Tech Stack
Table of technologies used.

## Prerequisites
What needs to be installed before setup.

## Quick Start
Step-by-step setup commands (copy-pasteable).

## Project Structure
Abbreviated folder tree with descriptions.

## API Documentation
Link or summary of API endpoints.

## Development
How to run in development mode, hot reload, etc.

## Docker
docker compose commands.

## Contributing
Brief contribution guidelines.

## License

Return ONLY the markdown document. No preamble."""


# ─────────────────────────────────────────────────────────────────────────────
# Prompt router — maps artifact type string → prompt function
# ─────────────────────────────────────────────────────────────────────────────

PROMPT_MAP = {
    "spec": spec_prompt,
    "architecture": architecture_prompt,
    "schema": schema_prompt,
    "api": api_prompt,
    "folders": folders_prompt,
    "backend": backend_prompt,
    "frontend": frontend_prompt,
    "tests": tests_prompt,
    "readme": readme_prompt,
}

# Ordered list for "generate all" flow
ARTIFACT_ORDER = ["spec", "architecture", "schema", "api", "folders", "backend", "frontend", "tests", "readme"]


def build_prompt(artifact_type: str, requirement: str) -> tuple[str, str]:
    """
    Returns (system_prompt, user_prompt) for the given artifact type.
    Raises KeyError if artifact_type is not in PROMPT_MAP.
    """
    if artifact_type not in PROMPT_MAP:
        raise KeyError(f"Unknown artifact type: '{artifact_type}'. "
                       f"Valid types: {list(PROMPT_MAP.keys())}")
    user_prompt = PROMPT_MAP[artifact_type](requirement)
    return BASE_SYSTEM, user_prompt


def build_chat_prompt(project_spec: str, history: list[dict], user_message: str) -> tuple[str, str]:
    """
    Build a context-aware chat prompt.

    Args:
        project_spec: The project's generated spec (for context)
        history: List of {"role": "user"|"assistant", "content": str}
        user_message: The new user message

    Returns:
        (system_prompt, full_prompt_with_history)
    """
    system = (
        BASE_SYSTEM + "\n\n"
        "You are helping refine and discuss a software specification. "
        "Always refer back to the project context when answering."
    )

    context_block = ""
    if project_spec:
        context_block = f"""## Project Specification Context
{project_spec[:3000]}  <!-- truncated for context window -->

---
"""

    # Format conversation history
    history_block = ""
    for msg in history[-10:]:  # Last 10 messages to stay within context
        role_label = "User" if msg["role"] == "user" else "Assistant"
        history_block += f"**{role_label}:** {msg['content']}\n\n"

    full_prompt = (
        f"{context_block}"
        f"## Conversation History\n{history_block}"
        f"**User:** {user_message}\n\n"
        f"**Assistant:**"
    )

    return system, full_prompt
