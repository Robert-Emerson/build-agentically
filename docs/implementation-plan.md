# Research Paper Writing Application - Implementation Plan

## Overview

A multi-agent research paper writing application with:
- **Frontend**: SvelteKit + TypeScript
- **Backend**: FastAPI (Python)
- **LLM Support**: Custom abstraction for Anthropic + OpenAI-compatible APIs
- **Persistence**: SQLite (designed for cloud migration)
- **Real-time**: SSE (streaming) + WebSocket (bidirectional control)

## Core Architecture

```
┌─────────────────┐      SSE/WebSocket      ┌─────────────────┐
│    Frontend     │ ◄────────────────────► │     Backend     │
│   (SvelteKit)   │        REST API         │    (FastAPI)    │
└─────────────────┘                         └────────┬────────┘
                                                     │
                                            ┌────────▼────────┐
                                            │  LLM Abstraction │
                                            │      Layer       │
                                            └────────┬────────┘
                                                     │
                              ┌──────────────────────┼──────────────────────┐
                              ▼                      ▼                      ▼
                        ┌──────────┐          ┌──────────┐          ┌──────────┐
                        │ Anthropic │          │  OpenAI  │          │  Local   │
                        │   API    │          │ Compatible│          │  Models  │
                        └──────────┘          └──────────┘          └──────────┘
```

## Progress Summary

| Phase | Status | Notes |
|-------|--------|-------|
| Phase 1: Foundation | ✅ Complete | Backend structure, DB, APIs, LLM layer |
| Phase 2: Core Features | ✅ Complete | Agent execution, SSE, frontend with Playwright tests |
| Phase 3: Orchestration | ⬜ Not started | Multi-agent workflows |
| Phase 4: Skills | ⬜ Not started | Skill implementations |
| Phase 5: Polish | ⬜ Not started | Export, error handling |

---

## Implementation Phases

### Phase 1: Foundation ✅ COMPLETE

1. ✅ Set up project structure (backend + frontend)
2. ✅ Implement database models (Project, Document, DocumentVersion, AgentSession, Checkpoint)
3. ✅ Create basic REST API endpoints (CRUD for projects/documents) with .http test files
4. ✅ Build LLM abstraction layer with Anthropic + OpenAI providers
5. ✅ Unit tests for LLM layer (45 tests passing)

**Testing approach:** `.http` files for API testing + pytest for unit tests
**Package management:** `uv` for Python dependencies

### Phase 2: Core Features ✅ COMPLETE

1. ✅ Implement prompt template loader (YAML + Jinja2)
2. ✅ Single agent execution with streaming
3. ✅ SSE endpoint for token streaming
4. ✅ Basic frontend: project list, document editor, markdown preview
   - TailwindCSS styling with custom component classes
   - Project list with card grid, create/delete modals
   - Document workspace with sidebar navigation
   - CodeMirror editor with markdown syntax highlighting and line numbers
   - Toggle between Edit and Preview modes
   - Rendered markdown preview with syntax-highlighted code blocks
   - Debounced auto-save (1.5s after typing stops)
   - Playwright end-to-end tests (9 tests)

### Phase 3: Orchestration

1. Multi-agent orchestration engine
2. Workflow definitions (sequential steps with dependencies)
3. Checkpoint system (approval required, review suggested, milestone)
4. WebSocket for bidirectional checkpoint control
5. Agent control UI (start, pause, resume, cancel)

### Phase 4: Skills

1. Skill base class and registry
2. Implement skills: citation, formatting, brainstorming, evaluation, visualization
3. LLM tool/function calling integration

### Phase 5: Polish

1. Document version history
2. Export functionality (PDF, LaTeX)
3. Comprehensive error handling
4. Testing suite

---

## Current Backend Structure

```
/backend/
├── pyproject.toml              # uv-compatible Python project
├── app/
│   ├── main.py                 # FastAPI entry point with lifespan
│   ├── config.py               # Pydantic settings
│   ├── api/routes/
│   │   ├── __init__.py         # Router aggregation
│   │   ├── projects.py         # Project CRUD
│   │   ├── documents.py        # Document CRUD + versions
│   │   └── agents.py           # Agent info + execution + SSE streaming
│   ├── db/
│   │   ├── __init__.py         # Exports all models
│   │   ├── models.py           # SQLAlchemy models
│   │   └── session.py          # Async session management
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── base.py             # BaseLLMProvider, LLMMessage, LLMResponse
│   │   ├── factory.py          # LLMFactory for provider management
│   │   └── providers/
│   │       ├── anthropic_provider.py
│   │       └── openai_provider.py
│   ├── orchestration/
│   │   ├── __init__.py
│   │   └── agent.py            # AgentRunner for single agent execution
│   ├── prompts/
│   │   ├── __init__.py
│   │   └── loader.py           # PromptLoader for YAML templates
│   └── skills/                 # Placeholder for Phase 4
├── prompts/
│   └── agents/
│       ├── research_writer.yaml
│       ├── ml_engineer.yaml
│       └── data_scientist.yaml
└── tests/
    ├── conftest.py
    ├── http/
    │   ├── projects.http
    │   ├── documents.http
    │   └── agents.http
    └── unit/
        ├── test_llm_base.py
        ├── test_llm_factory.py
        ├── test_llm_providers.py
        ├── test_prompts.py
        └── test_agent_runner.py
```

## Current Frontend Structure

```
/frontend/
├── package.json                # SvelteKit 2 + Svelte 5 + Tailwind + Playwright
├── svelte.config.js
├── vite.config.ts              # Proxy /api to backend
├── tsconfig.json
├── tailwind.config.js          # Tailwind configuration
├── postcss.config.js           # PostCSS for Tailwind
├── playwright.config.ts        # Playwright test configuration
├── README.md                   # Setup and test instructions
├── tests/
│   ├── projects.spec.ts        # Project CRUD tests (4 tests)
│   └── documents.spec.ts       # Document creation/editing tests (5 tests)
└── src/
    ├── app.html
    ├── app.css                 # Tailwind imports + custom components
    ├── lib/
    │   ├── api/
    │   │   ├── client.ts       # Base API client with error handling
    │   │   ├── projects.ts     # Project API
    │   │   └── documents.ts    # Document API + versions
    │   ├── types/
    │   │   ├── project.ts      # Project, ProjectCreate, ProjectUpdate
    │   │   └── document.ts     # Document, DocumentVersion types
    │   ├── stores/
    │   │   ├── projects.ts     # Project list store
    │   │   └── documents.ts    # Document + save state store
    │   └── components/
    │       ├── ProjectCard.svelte      # Project card with status badge
    │       ├── DocumentEditor.svelte   # CodeMirror markdown editor
    │       └── MarkdownPreview.svelte  # Rendered markdown with syntax highlighting
    └── routes/
        ├── +layout.svelte      # App shell with nav
        ├── +page.svelte        # Landing page
        └── projects/
            ├── +page.svelte    # Project list with create modal
            └── [id]/
                └── +page.svelte # Document workspace (sidebar + editor)
```

---

## API Endpoints

### Projects
- `GET /api/projects` - List all projects
- `POST /api/projects` - Create project
- `GET /api/projects/{id}` - Get project
- `PATCH /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project

### Documents
- `GET /api/projects/{id}/documents` - List documents
- `POST /api/projects/{id}/documents` - Create document
- `GET /api/projects/{id}/documents/{doc_id}` - Get document
- `PATCH /api/projects/{id}/documents/{doc_id}` - Update document (creates version)
- `DELETE /api/projects/{id}/documents/{doc_id}` - Delete document
- `GET /api/projects/{id}/documents/{doc_id}/versions` - List versions

### Agents
- `GET /api/agents` - List available agents
- `GET /api/agents/{id}` - Get agent info
- `POST /api/agents/{id}/execute` - Execute agent (non-streaming)
- `POST /api/agents/{id}/stream` - Execute agent with SSE streaming

---

## Database Schema

- **Project**: id, name, description, status, settings (JSON)
- **Document**: id, project_id, title, content, document_type, version, doc_metadata (JSON)
- **DocumentVersion**: id, document_id, version_number, content, change_summary, created_by
- **AgentSession**: id, project_id, workflow_id, status, state (JSON)
- **CheckpointRecord**: id, session_id, type, agent_id, description, context (JSON), user_decision

---

## LLM Abstraction Interface

```python
class BaseLLMProvider(ABC):
    async def complete(messages, model, temperature, max_tokens) -> LLMResponse
    async def stream(messages, model, ...) -> AsyncIterator[LLMStreamChunk]
    async def count_tokens(text, model) -> int
```

---

## Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Backend | FastAPI | Async, OpenAPI docs, native WebSocket/SSE |
| Database | SQLite + SQLAlchemy | ACID, single file, easy PostgreSQL migration |
| Streaming | SSE (sse-starlette) | Simpler than WS for unidirectional streaming |
| Control | WebSocket | Bidirectional for checkpoint approvals |
| Templates | YAML + Jinja2 | Human-readable, version-controllable |
| Frontend | SvelteKit 2.x + Tailwind | Modern reactivity, excellent TS support |
| Testing | pytest + httpyac | Unit tests + HTTP integration tests |

---

## Test Commands

```bash
# Backend unit tests (45 tests)
cd backend && uv run pytest tests/unit -v

# Backend API integration tests
cd backend && npx httpyac tests/http/projects.http --all
cd backend && npx httpyac tests/http/documents.http --all
cd backend && npx httpyac tests/http/agents.http --all

# Frontend E2E tests (9 tests) - requires backend running
cd frontend && npm run test           # Headless
cd frontend && npm run test:headed    # With visible browser
cd frontend && npm run test:ui        # Interactive Playwright UI

# Run backend
cd backend && uv sync && uv run uvicorn app.main:app --reload

# Run frontend
cd frontend && npm install && npm run dev
```

---

## Next Steps

1. **Agent UI integration** - Connect frontend to agent streaming endpoint, add agent control panel
2. **Multi-agent orchestration** - Implement workflow engine with checkpoints
3. **Skills framework** - Build skill base class and implement core skills
