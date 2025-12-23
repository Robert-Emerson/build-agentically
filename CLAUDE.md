# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Research paper writing application with multiple LLM agents (ML engineer, data scientist, research writer) and skills (citation management, formatting, brainstorming, evaluation, visualization). Agents collaborate autonomously with user oversight checkpoints.

## Tech Stack

- **Frontend**: SvelteKit + TypeScript
- **Backend**: FastAPI (Python)
- **Database**: SQLite (SQLAlchemy ORM)
- **LLM**: Custom abstraction supporting Anthropic + OpenAI-compatible APIs

## Project Structure

- `/backend` - FastAPI application
- `/frontend` - SvelteKit application
- `/docs` - Project documentation

## Commands

### Backend
```bash
cd backend && uv sync && uv run uvicorn app.main:app --reload
```

### Unit Tests
```bash
cd backend && uv run pytest tests/unit -v
```

### API Integration Tests
```bash
cd backend && npx httpyac tests/http/projects.http --all
cd backend && npx httpyac tests/http/documents.http --all
cd backend && npx httpyac tests/http/agents.http --all
```

### Frontend
```bash
cd frontend && npm install && npm run dev
```

## Architecture

- Agent definitions are YAML prompt templates in `/backend/prompts/agents/`
- Skills are Python classes in `/backend/app/skills/`
- Real-time updates via SSE (streaming) + WebSocket (checkpoint control)
- Checkpoints allow user approval before agents proceed with significant actions
