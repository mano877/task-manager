<div align="center">

# 🤖 Mr. TaskBot

### A Friendly AI-Powered Task Management API

[![FastAPI](https://img.shields.io/badge/FastAPI-0.139+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-Cache-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io)
[![LangChain](https://img.shields.io/badge/LangChain-1.3-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain.com)
[![Ollama](https://img.shields.io/badge/Ollama-llama3.1-000000?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.ai)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![JWT](https://img.shields.io/badge/JWT-Auth-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://jwt.io)

</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Environment Variables](#environment-variables)
- [Database Schema](#database-schema)
- [Database Migrations](#database-migrations)
- [API Reference](#api-reference)
  - [Authentication](#-authentication)
  - [Projects](#-projects)
  - [Tasks](#-tasks)
  - [Project Tasks](#-project-tasks)
  - [My Tasks](#-my-tasks)
  - [Statistics](#-statistics)
  - [Chat & Workspace Summary](#-chat--workspace-summary)
  - [Health](#-health)
- [Rate Limiting](#-rate-limiting)
- [Caching](#-caching)
- [Background Reminder System](#-background-reminder-system)
- [Error Responses](#error-responses)
- [Development](#development)
- [Project Structure](#project-structure)

---

## Overview

**Mr. TaskBot** is a professional task management API backed by an AI-powered conversational assistant. Built with **FastAPI**, it gives every user two complementary ways to organize work:

- **Projects**, each holding its own project-scoped tasks.
- **My Tasks**  a fully standalone personal task list (with status, priority, due dates, categories and tags) that is never tied to a project.

On top of that, **Mr. TaskBot** (LangChain + Ollama) is a chat assistant that is actually aware of your workspace: every reply is generated with a live summary of what's overdue, due today, high-priority, and recently changed across both Projects and My Tasks — so you can ask "what should I work on today?" and get a real answer.

---

## Features

| # | Feature | Description |
|---|---|---|
| 🔐 | **JWT Authentication** | Registration and login with bcrypt-hashed passwords, password-complexity validation, and Bearer token access |
| 📁 | **Project Management** | Full CRUD for organizing tasks into projects |
| ✅ | **Tasks** | Standalone or project-scoped tasks with completion tracking, deadlines, and a full **archive → soft-delete (trash) → restore / permanent delete** lifecycle — nothing is ever removed immediately |
| 🗂️ | **My Tasks** | A separate personal task system: status (todo/in progress/done), priority, due dates, free-text category, tags, search, filtering, sorting, pagination, and the same archive/trash lifecycle as Tasks |
| 📊 | **Statistics** | Task completion stats (including "completed today") for both Tasks and My Tasks |
| 🤖 | **AI Chat Assistant** | Chat naturally with Mr. TaskBot — every message is answered using a live workspace summary (overdue, due today, high priority, upcoming, recently completed, active/at-risk projects) via LangChain + Ollama |
| 🧭 | **Workspace Summary** | `GET /chat/summary` the same data that powers the AI's context, exposed as a compact endpoint for the frontend's welcome banner and quick suggestions |
| 🚦 | **Rate Limiting** | Per-endpoint rate limiting via SlowAPI on login and chat endpoints |
| ⏰ | **Background Reminders** | Automatic hourly log-based check for tasks due within 24 hours |
| 🗄️ | **PostgreSQL Database** | Reliable relational storage with connection pooling (raw SQL via `psycopg2`, no ORM) |
| ⚡ | **Redis Caching** | Optional response caching layer, the app degrades gracefully and keeps working if Redis is unreachable |
| 🧩 | **Alembic Migrations** | Version-controlled, hand-written schema migrations |
| 📝 | **Rotating Logs** | Structured logging to file and console with automatic rotation |
| 🐳 | **Docker Compose** | One-command infrastructure setup (API + PostgreSQL + Redis) |

---

## Architecture

```
┌─────────────┐     ┌───────────────┐     ┌─────────────┐
│   Client    │────▶│  FastAPI App   │────▶│  PostgreSQL  │
│ (REST/HTTP) │     │   (Uvicorn)    │     │    (Pool)    │
└─────────────┘     │                │     └─────────────┘
                     │  ┌──────────┐ │
                     │  │ LangChain │ │────▶ Ollama (llama3.1)
                     │  │ + Ollama  │ │
                     │  └──────────┘ │
                     │                │
                     │  ┌──────────┐ │
                     │  │  Redis    │ │────▶ Optional cache (graceful fallback)
                     │  └──────────┘ │
                     │                │
                     │  ┌──────────┐ │
                     │  │  Logging  │ │────▶ Rotating Files + Console
                     │  └──────────┘ │
                     └────────────────┘
```

**Layering:** `routers/` (HTTP + auth + validation) → `services/` (business logic, raw SQL via `database/connection.py`) → PostgreSQL. Pydantic models live in `schemas/`. Nothing bypasses the service layer — routers never touch the database directly.

---

## Quick Start

### Prerequisites

- **Python 3.12+** and [uv](https://docs.astral.sh/uv/)
- **PostgreSQL 16** (or Docker)
- **Redis** (optional — the app runs fine without it, just without caching)
- **Ollama** with `llama3.1:latest` pulled (optional — chat falls back to a friendly error message if unreachable; every other endpoint works without it)

### 1. Clone and Install

```bash
git clone <repository-url>
cd task-manager

# Install dependencies
uv sync
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your configuration (see [Environment Variables](#environment-variables) below).

### 3. Start Infrastructure (Docker)

```bash
docker compose up -d db redis
```

### 4. Run Database Migrations

```bash
uv run alembic upgrade head
```

### 5. Start the Server

```bash
uv run uvicorn app.main:app --reload --port 8000
```

The API will be available at **http://localhost:8000**.
Interactive Swagger docs at **http://localhost:8000/docs**.

### Docker (Full Stack)

```bash
docker compose up --build
```

This starts the API, PostgreSQL, and Redis together.

---

## Environment Variables

All configuration is loaded from a `.env` file via Pydantic Settings (`app/config.py`).

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres:yourpassword@localhost:5432/task_manager` | PostgreSQL connection string |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string (optional — caching is skipped if unreachable) |
| `SECRET_KEY` | `your-secret-key-here` | Secret used to sign JWT tokens |
| `ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT token lifetime in minutes |
| `OLLAMA_BASE_URL` | `http://your-ollama-server:11434` | Ollama server base URL |
| `OLLAMA_MODEL` | `llama3.1:latest` | Ollama model used for chat |
| `LOG_DIR` | `logs` | Directory for log files |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `APP_NAME` | `Mr. TaskBot` | Application display name |
| `APP_VERSION` | `0.1.0` | Application version |

---

## Database Schema

PostgreSQL, four tables, no ORM models are plain dicts returned by raw SQL via `psycopg2`.

### `users`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique user identifier |
| `username` | `VARCHAR(100)` | `UNIQUE NOT NULL` | Login username |
| `email` | `VARCHAR(255)` | `UNIQUE NOT NULL` | User email address |
| `hashed_password` | `VARCHAR(255)` | `NOT NULL` | bcrypt-hashed password |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Account creation time |

### `projects`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique project identifier |
| `title` | `VARCHAR(255)` | `NOT NULL` | Project title |
| `description` | `TEXT` | `DEFAULT ''` | Project description |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Owner of the project |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Creation time |
| `updated_at` | `TIMESTAMP` | `DEFAULT NOW()` | Last update time |

### `tasks`

Standalone tasks **and** project tasks share this table. A task is project-scoped when `project_id` is set, and standalone when it's `NULL`.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique task identifier |
| `title` | `VARCHAR(255)` | `NOT NULL` | Task title |
| `description` | `TEXT` | `DEFAULT ''` | Task description |
| `completed` | `BOOLEAN` | `DEFAULT FALSE` | Completion status |
| `completed_at` | `TIMESTAMPTZ` | `NULLABLE` | Set/cleared automatically when `completed` toggles |
| `deadline` | `TIMESTAMPTZ` | `NULLABLE` | Due date/time |
| `project_id` | `INTEGER` | `REFERENCES projects(id) ON DELETE CASCADE`, nullable | Parent project — `NULL` means standalone |
| `archived` | `BOOLEAN` | `DEFAULT FALSE` | Archived (hidden from the default list, still recoverable) |
| `deleted_at` | `TIMESTAMPTZ` | `NULLABLE` | Soft-delete marker — set on trash, cleared on restore |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Task owner |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Creation time |
| `updated_at` | `TIMESTAMP` | `DEFAULT NOW()` | Last update time |

### `my_tasks`

Fully independent from `projects`/`tasks` — no `project_id` column exists here at all.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique task identifier |
| `title` | `VARCHAR(255)` | `NOT NULL` | Task title |
| `description` | `TEXT` | `DEFAULT ''` | Task description |
| `status` | `VARCHAR(20)` | `DEFAULT 'todo'`, check constraint | `todo` / `in_progress` / `done` |
| `priority` | `VARCHAR(10)` | `DEFAULT 'medium'`, check constraint | `low` / `medium` / `high` |
| `due_date` | `TIMESTAMPTZ` | `NULLABLE` | Due date/time |
| `category` | `VARCHAR(100)` | `NULLABLE` | Free-text category |
| `tags` | `TEXT[]` | `DEFAULT '{}'`, GIN-indexed | Tags (deduped, trimmed) |
| `archived` | `BOOLEAN` | `DEFAULT FALSE` | Archived (hidden from the default list, still recoverable) |
| `completed_at` | `TIMESTAMPTZ` | `NULLABLE` | Set/cleared automatically when `status` transitions to/from `done` |
| `deleted_at` | `TIMESTAMPTZ` | `NULLABLE` | Soft-delete marker — set on trash, cleared on restore |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Task owner |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Creation time |
| `updated_at` | `TIMESTAMP` | `DEFAULT NOW()` | Last update time |

### `chat_messages`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique message identifier |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Author of the message |
| `role` | `VARCHAR(50)` | `NOT NULL` | Message role (`user` or `assistant`) |
| `message` | `TEXT` | `NOT NULL` | Message content |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Message timestamp |

**Indexes:** `idx_chat_messages_user_id`, `idx_tasks_user_archived`, `idx_tasks_user_deleted`, `idx_my_tasks_user_id`, `idx_my_tasks_user_status`, `idx_my_tasks_user_deleted`, `idx_my_tasks_category`, `idx_my_tasks_tags` (GIN).

### Entity Relationship

```
users ──┬── projects ── tasks (project_id set)
        ├── tasks (project_id NULL — standalone)
        ├── my_tasks (always independent of projects)
        └── chat_messages
```

---

## Database Migrations

Mr. TaskBot uses **Alembic** with hand-written raw-SQL migrations (no ORM models to autogenerate from).

### Run Migrations

```bash
# Apply all pending migrations
uv run alembic upgrade head

# Check current migration status
uv run alembic current

# View migration history
uv run alembic history
```

### Create a New Migration

```bash
uv run alembic revision -m "description of changes"
```

### Migration History

| Revision | Description |
|---|---|
| `001` | Initial schema — `users`, `projects`, `tasks`, `chat_messages` |
| `1a499eb06f1c` | Add `completed` and `deadline` to `tasks` |
| `6e0e818101a9` | Rename `projects.name` → `projects.title` |
| `274ce53f5047` | Convert `tasks.deadline` to `TIMESTAMPTZ` |
| `b7f3a1c9d2e4` | Make `tasks.project_id` nullable (enables standalone tasks) |
| `c4d8e2f1a6b3` | Create the `my_tasks` table |
| `d291f6a7c8e5` | Add `archived` and `deleted_at` to `tasks` |
| `e5a3c9d7f102` | Add `category` and `tags` to `my_tasks` |
| `f1b8d4e6a3c7` | Add `completed_at` to `tasks` and `my_tasks` |

### Rollback

```bash
# Roll back one migration
uv run alembic downgrade -1

# Roll back to a specific revision
uv run alembic downgrade 001
```

---

## API Reference

All authenticated endpoints require a Bearer token in the `Authorization` header:

```
Authorization: Bearer <your-jwt-token>
```

Full interactive documentation (with live request/response schemas) is always available at **`/docs`** once the server is running.

---

### 🔐 Authentication

| Method | Endpoint | Auth | Rate Limit | Description |
|---|---|---|---|---|
| `POST` | `/auth/register` | ❌ | — | Register a new user |
| `POST` | `/auth/login` | ❌ | **5/min** | Log in and receive a JWT token |

#### `POST /auth/register`

```json
// Request
{ "username": "johndoe", "email": "john@example.com", "password": "securepass123" }
```
```json
// Response (201 Created)
{ "id": 1, "username": "johndoe", "email": "john@example.com", "created_at": "2026-08-06T10:30:00Z" }
```

#### `POST /auth/login`

```json
// Request
{ "username": "johndoe", "password": "securepass123" }
```
```json
// Response (200 OK)
{ "access_token": "eyJhbGciOiJIUzI1NiIs...", "token_type": "bearer" }
```

---

### 📁 Projects

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/projects` | ✅ | Create a new project |
| `GET` | `/projects` | ✅ | List all of the user's projects |
| `GET` | `/projects/{id}` | ✅ | Get a project by ID |
| `PATCH` | `/projects/{id}` | ✅ | Partially update a project |
| `DELETE` | `/projects/{id}` | ✅ | Delete a project (cascades to its tasks) |

---

### ✅ Tasks

Standalone and project tasks share one resource. `POST /tasks` accepts an optional `project_id` in the body; nested project routes (below) are a read-only convenience.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/tasks` | ✅ | Create a task (`project_id` optional in the body) |
| `GET` | `/tasks` | ✅ | List active tasks (optional `?project_id=` filter) |
| `GET` | `/tasks/archived` | ✅ | List archived tasks (optional `?project_id=` filter) |
| `GET` | `/tasks/{id}` | ✅ | Get a task by ID |
| `PATCH` | `/tasks/{id}` | ✅ | Partially update a task |
| `DELETE` | `/tasks/{id}` | ✅ | **Soft-delete** — moves the task to trash |
| `PATCH` | `/tasks/{id}/archive` | ✅ | Archive a task |
| `PATCH` | `/tasks/{id}/restore` | ✅ | Restore an archived or trashed task back to active |
| `DELETE` | `/tasks/{id}/permanent` | ✅ | **Permanently** delete a task — irreversible |
| `PUT` | `/tasks/{id}/deadline` | ✅ | Set a task's deadline |

```json
// POST /tasks — Response (201 Created)
{
  "id": 1, "title": "Write API documentation", "description": "", "completed": false,
  "completed_at": null, "deadline": null, "project_id": null,
  "archived": false, "deleted_at": null,
  "user_id": 1, "created_at": "2026-08-06T10:30:00Z", "updated_at": "2026-08-06T10:30:00Z"
}
```

---

### 📂 Project Tasks

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/projects/{project_id}/tasks` | ✅ | List active tasks for a specific project |

> Creating, updating, archiving, and deleting project tasks all go through the standalone `/tasks` endpoints above (pass `project_id` on create). This nested route only exists to avoid duplicate CRUD surfaces.

---

### 🗂️ My Tasks

A fully independent personal task list — never associated with a project.

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/my-tasks` | ✅ | Create a personal task |
| `GET` | `/my-tasks` | ✅ | Search, filter, sort, and paginate personal tasks |
| `GET` | `/my-tasks/stats` | ✅ | Completion stats for personal tasks |
| `GET` | `/my-tasks/categories` | ✅ | Distinct categories currently in use |
| `GET` | `/my-tasks/tags` | ✅ | Distinct tags currently in use |
| `GET` | `/my-tasks/{id}` | ✅ | Get a personal task by ID |
| `PATCH` | `/my-tasks/{id}` | ✅ | Partially update a personal task |
| `DELETE` | `/my-tasks/{id}` | ✅ | **Soft-delete** — moves the task to trash |
| `PATCH` | `/my-tasks/{id}/archive` | ✅ | Archive a personal task |
| `PATCH` | `/my-tasks/{id}/restore` | ✅ | Restore an archived or trashed task back to active |
| `DELETE` | `/my-tasks/{id}/permanent` | ✅ | **Permanently** delete a personal task — irreversible |

**`GET /my-tasks` query parameters:** `q` (search), `status`, `priority`, `category`, `tag`, `archived`, `deleted` (view the trash), `due_before`, `due_after`, `overdue`, `sort_by`, `sort_order`, `page`, `page_size`.

```json
// GET /my-tasks/stats — Response (200 OK)
{
  "total": 12, "active": 10, "archived": 2, "overdue": 1, "completed_today": 3,
  "completion_rate": 41.67,
  "by_status": { "todo": 5, "in_progress": 2, "done": 5 },
  "by_priority": { "low": 3, "medium": 6, "high": 3 }
}
```

---

### 📊 Statistics

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/stats` | ✅ | Completed vs. pending counts for Tasks (project + standalone) |

```json
// Response (200 OK)
{ "total": 15, "completed": 9, "pending": 6, "completed_today": 2 }
```

---

### 💬 Chat & Workspace Summary

| Method | Endpoint | Auth | Rate Limit | Description |
|---|---|---|---|---|
| `POST` | `/chat` | ✅ | **20/min** | Chat with Mr. TaskBot |
| `GET` | `/chat/summary` | ✅ | **30/min** | Compact workspace summary (My Tasks + Projects) |

#### `POST /chat`

```json
// Request
{ "message": "What should I work on today?" }
```
```json
// Response (200 OK)
{ "reply": "You've got one task due today — Renew SSL certificate...", "sender": "Mr. TaskBot" }
```

> Every call rebuilds a **live workspace summary** (overdue, due today, high priority, upcoming, recently completed My Tasks; active projects, projects with overdue tasks, projects with upcoming deadlines, recently updated projects) and injects it as system context — so answers always reflect the user's current data, not just what was true when the conversation started.

#### `GET /chat/summary`

Returns the same underlying data as structured JSON (`my_tasks` and `projects` buckets, each with a `count` and a short `items` preview) — used by the frontend to render an instant, LLM-free welcome banner and quick-suggestion chips when the Chat page opens.

---

### ❤️ Health

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/` | ❌ | Basic health check with service metadata |
| `GET` | `/health` | ❌ | Detailed health check with timestamp |

---

## 🚦 Rate Limiting

Enforced via **SlowAPI**, keyed per client IP address.

| Endpoint | Rate Limit | Reason |
|---|---|---|
| `POST /auth/login` | 5/minute | Prevents brute-force password guessing |
| `POST /chat` | 20/minute | Prevents LLM abuse |
| `GET /chat/summary` | 30/minute | Defensive limit on a read endpoint called once per page load |

Exceeding a limit returns `429 Too Many Requests`:

```json
{ "detail": "Rate limit exceeded: 5 per 1 minute" }
```

All other endpoints are unlimited.

---

## ⚡ Caching

`app/utils/cache.py` wraps an optional Redis client. Mutating endpoints (create/update/delete across projects, tasks, and my-tasks) call `cache_clear_pattern()` to invalidate any cached data for that user. If Redis is unreachable at startup or at any point, every cache operation is a silent no-op — **the API never fails because of Redis**, it just runs without the caching benefit.

---

## ⏰ Background Reminder System

A lightweight, **logging-only** background check — it does not send emails, push notifications, or browser alerts.

1. **Startup**: the FastAPI `lifespan` handler launches an `asyncio.create_task()` running the reminder loop.
2. **Hourly check**: every 3,600 seconds, it queries for active (non-archived, non-deleted) tasks with a deadline in the next 24 hours.
3. **Logging**: for each one, it logs the username, task title, project (or "No Project"), hours remaining, and deadline.
4. **Shutdown**: the task is cancelled cleanly when the app stops.

```
2026-08-06 10:00:00 - task_manager - INFO - === DEADLINE REMINDERS: 2 task(s) upcoming ===
2026-08-06 10:00:00 - task_manager - INFO - REMINDER: User 'johndoe' — Task 'Write API docs' (Project: Website Redesign) is due in 3 hour(s) at 2026-08-06 13:00:00
```

Configured via `REMINDER_INTERVAL_SECONDS` in `app/main.py` (interval) and `app/services/reminder.py` (24h look-ahead window).

---

## Error Responses

```json
{ "detail": "Task not found" }
```

| Status Code | Description |
|---|---|
| `200` | Success |
| `201` | Created |
| `204` | Deleted (no content) |
| `401` | Unauthorized (invalid or expired token) |
| `404` | Resource not found |
| `409` | Conflict (e.g., duplicate username or email) |
| `422` | Validation error (e.g., blank title, bad password format) |
| `429` | Too Many Requests (rate limit exceeded) |

---

## Development

### Testing

```bash
uv run pytest
```

Tests refuse to run against any database whose name doesn't contain `"test"` — a safety check in `tests/conftest.py` that protects real data from accidental truncation. CI (`.github/workflows/ci.yml`) runs the same suite against a throwaway Postgres service on every push/PR to `main`.

### Logging

Logs are written to both:
- **Console** — real-time output during development
- **Rotating files** in `logs/app.log` — 5 MB per file, 3 backup rotations

Configure via `LOG_DIR` and `LOG_LEVEL` in your `.env` file.

---

## Project Structure

```
.
├── app/
│   ├── main.py                    # FastAPI app, lifespan, router registration
│   ├── config.py                  # Pydantic settings from environment
│   ├── database/
│   │   └── connection.py          # PostgreSQL connection pool & query helpers
│   ├── middleware/
│   │   └── auth.py                # JWT creation, decoding, password hashing
│   ├── routers/
│   │   ├── auth.py                # /auth/register, /auth/login
│   │   ├── projects.py            # /projects CRUD
│   │   ├── tasks.py               # /tasks (+ lifecycle) and nested /projects/{id}/tasks
│   │   ├── my_tasks.py            # /my-tasks (+ lifecycle, search/filter/sort/pagination)
│   │   ├── stats.py               # /stats
│   │   └── chat.py                # /chat, /chat/summary
│   ├── schemas/
│   │   ├── auth.py, project.py, task.py, my_task.py, chat.py
│   │   ├── stats.py                # StatsResponse
│   │   ├── workspace_summary.py    # WorkspaceSummaryResponse and buckets
│   │   └── validators.py           # Shared field validators (title trimming, etc.)
│   ├── services/
│   │   ├── auth.py, project.py, task.py, my_task.py, stats.py, chat.py
│   │   ├── workspace_summary.py    # Composes my_task + project summaries — no duplicated logic
│   │   └── reminder.py             # Background deadline checker (logging only)
│   └── utils/
│       ├── cache.py                # Optional Redis caching, fails open
│       └── logger.py               # Rotating file + console logger
├── alembic/
│   ├── env.py
│   └── versions/                   # 9 hand-written migrations — see Migration History above
├── tests/
│   ├── conftest.py                 # Test-database safety check + fixtures
│   └── test_auth.py
├── .github/workflows/ci.yml        # Postgres service + pytest on push/PR
├── main.py                         # Project entry point
├── pyproject.toml                  # Project metadata & dependencies (uv)
├── uv.lock
├── docker-compose.yml              # API + PostgreSQL + Redis
├── Dockerfile
├── alembic.ini
└── .env.example
```

---

<div align="center">
  <sub>Built with ❤️ using FastAPI, LangChain, and Ollama</sub>
  <br>
  <sub>Mr. TaskBot — Your friendly AI task management assistant 🤖</sub>
</div>
