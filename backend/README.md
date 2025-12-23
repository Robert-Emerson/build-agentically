# Research Paper App - Backend

FastAPI backend for the multi-agent research paper writing application.

## Quick Start

```bash
# Install dependencies
uv sync

# Run the server
uv run uvicorn app.main:app --reload

# API docs available at http://localhost:8000/docs
```

## Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI entry point with lifespan
│   ├── config.py               # Pydantic settings (env vars)
│   ├── api/routes/             # REST API endpoints
│   │   ├── projects.py         # Project CRUD
│   │   ├── documents.py        # Document CRUD + versions
│   │   └── agents.py           # Agent info + execution + SSE streaming
│   ├── db/
│   │   ├── models.py           # SQLAlchemy models
│   │   └── session.py          # Async session management
│   ├── llm/
│   │   ├── base.py             # BaseLLMProvider abstract interface
│   │   ├── factory.py          # LLMFactory for provider management
│   │   └── providers/          # Anthropic + OpenAI implementations
│   ├── orchestration/
│   │   └── agent.py            # AgentRunner for single agent execution
│   └── prompts/
│       └── loader.py           # YAML + Jinja2 template loader
├── prompts/
│   └── agents/                 # Agent YAML definitions
│       ├── research_writer.yaml
│       ├── ml_engineer.yaml
│       └── data_scientist.yaml
└── tests/
    ├── http/                   # httpyac integration tests
    └── unit/                   # pytest unit tests
```

## Configuration

Environment variables (or `.env` file):

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Anthropic API key | For Anthropic provider |
| `OPENAI_API_KEY` | OpenAI API key | For OpenAI provider |
| `OPENAI_BASE_URL` | Custom base URL | For OpenAI-compatible APIs |
| `DATABASE_URL` | SQLite path | No (defaults to `./data/app.db`) |

## LLM Abstraction Layer

The LLM layer (`app/llm/`) provides a unified interface for multiple providers:

```python
class BaseLLMProvider(ABC):
    async def complete(messages, model, temperature, max_tokens) -> LLMResponse
    async def stream(messages, model, ...) -> AsyncIterator[LLMStreamChunk]
```

**Providers:**
- `AnthropicProvider` - Native Anthropic API support
- `OpenAICompatibleProvider` - OpenAI and compatible APIs (Ollama, vLLM, etc.)

Use `LLMFactory` to get providers:
```python
from app.llm import LLMFactory
provider = LLMFactory.get_provider("anthropic")
```

## Prompt Template System

Agent definitions are YAML files with Jinja2 templating (`prompts/agents/`):

```yaml
id: research_writer
name: Research Writer
description: Expert at structuring research papers
system_prompt: |
  You are a research writing expert.
  {% if context %}Current context: {{ context }}{% endif %}
model_preference: claude-sonnet-4-20250514
temperature: 0.7
skills:
  - brainstorming
  - formatting
```

The `PromptLoader` class handles loading, caching, and rendering templates.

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
- `PATCH /api/projects/{id}/documents/{doc_id}` - Update document
- `DELETE /api/projects/{id}/documents/{doc_id}` - Delete document
- `GET /api/projects/{id}/documents/{doc_id}/versions` - List versions

### Agents
- `GET /api/agents` - List available agents
- `GET /api/agents/{id}` - Get agent info
- `POST /api/agents/{id}/execute` - Execute agent (non-streaming)
- `POST /api/agents/{id}/stream` - Execute agent with SSE streaming

## Testing

```bash
# Unit tests (45 tests, no API keys needed)
uv run pytest tests/unit -v

# Integration tests (requires running server)
npx httpyac tests/http/projects.http --all
npx httpyac tests/http/documents.http --all
npx httpyac tests/http/agents.http --all
```

## Database

SQLite with async SQLAlchemy. Tables are auto-created on startup.

**Models:**
- `Project` - Research projects with status tracking
- `Document` - Markdown documents within projects
- `DocumentVersion` - Version history for documents
- `AgentSession` - Agent execution sessions
- `CheckpointRecord` - User approval checkpoints
