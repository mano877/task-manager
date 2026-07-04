<div align="center">

# 🤖 Mr. TaskBot

### A Friendly AI-Powered Task Management API

[![FastAPI](https://img.shields.io/badge/FastAPI-0.139+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![LangChain](https://img.shields.io/badge/LangChain-1.3-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain.com)
[![Ollama](https://img.shields.io/badge/Ollama-llama3.1-000000?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.ai)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![JWT](https://img.shields.io/badge/JWT-Auth-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://jwt.io)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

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
  - [Statistics](#-statistics)
  - [Chat](#-chat)
  - [Health](#-health)
- [Rate Limiting](#-rate-limiting)
- [Background Reminder System](#-background-reminder-system)
- [Error Responses](#error-responses)
- [Development](#development)
- [Project Structure](#project-structure)

---

## Overview

**Mr. TaskBot** is a professional task management API backed by an AI-powered conversational assistant. Built with **FastAPI** and **LangChain**, it leverages **Ollama** (llama3.1:latest) to provide a friendly, intelligent chat interface that helps users manage their projects and tasks naturally.

Whether you're organizing personal todos, coordinating team projects, or building a task management frontend, Mr. TaskBot provides a robust, production-ready REST API with JWT authentication, PostgreSQL persistence, rate limiting, Alembic migrations, and a background reminder system.

---

## Features

| # | Feature | Description |
|---|---|---|
| 🔐 | **JWT Authentication** | Secure registration and login with bcrypt-hashed passwords and Bearer token access |
| 📁 | **Project Management** | Full CRUD for organizing tasks into projects |
| ✅ | **Task Management** | Create, update, delete, and track tasks with completion status |
| 📅 | **Deadlines** | Set task deadlines with automatic background reminders |
| 🔗 | **Standalone & Project Tasks** | Tasks can exist independently or belong to a project |
| 📊 | **Task Statistics** | Get completed vs. pending task counts at a glance |
| 🤖 | **AI Chat Assistant** | Chat naturally with Mr. TaskBot — context-aware using LangChain + Ollama (llama3.1) |
| 🚦 | **Rate Limiting** | Per-endpoint rate limiting via SlowAPI |
| ⏰ | **Background Reminders** | Automatic hourly checks for tasks due within 24 hours |
| 🗄️ | **PostgreSQL Database** | Reliable relational storage with connection pooling |
| 🧩 | **Alembic Migrations** | Version-controlled database schema migrations |
| 📝 | **Rotating Logs** | Structured logging to file and console with automatic rotation |
| 🐳 | **Docker Compose** | One-command infrastructure setup (app + PostgreSQL) |

---

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Client    │────▶│  FastAPI App  │────▶│  PostgreSQL  │
│ (REST/HTTP) │     │  (Uvicorn)    │     │    (Pool)    │
└─────────────┘     │              │     └─────────────┘
                    │  ┌──────────┐│
                    │  │ LangChain ││────▶ Ollama (llama3.1)
                    │  │ + Ollama  ││
                    │  └──────────┘│
                    │              │
                    │  ┌──────────┐│
                    │  │  Logging  ││────▶ Rotating Files + Console
                    │  └──────────┘│
                    └──────────────┘
```

---

## Quick Start

### Prerequisites

- **Python 3.12+** and [uv](https://docs.astral.sh/uv/)
- **PostgreSQL 16** (or Docker)
- **Ollama** with `llama3.1:latest` pulled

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
docker compose up -d db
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

This starts the API server and PostgreSQL together.

---

## Environment Variables

All configuration is loaded from a `.env` file via Pydantic Settings.

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://taskmanager:yourpassword@localhost:5432/task_manager` | PostgreSQL connection string |
| `SECRET_KEY` | `your-secret-key-here` | Secret used to sign JWT tokens |
| `ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT token lifetime in minutes |
| `OLLAMA_BASE_URL` | `http://your-ollama-server:11434` | Ollama server base URL |
| `OLLAMA_MODEL` | `llama3.1:latest` | Ollama model to use for chat |
| `LOG_DIR` | `logs` | Directory for log files |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `APP_NAME` | `Mr. TaskBot` | Application display name |
| `APP_VERSION` | `0.1.0` | Application version |

---

## Database Schema

Mr. TaskBot uses PostgreSQL with the following tables:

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
| `name` | `VARCHAR(255)` | `NOT NULL` | Project title |
| `description` | `TEXT` | `DEFAULT ''` | Project description |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Owner of the project |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Creation time |
| `updated_at` | `TIMESTAMP` | `DEFAULT NOW()` | Last update time |

### `tasks`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique task identifier |
| `title` | `VARCHAR(255)` | `NOT NULL` | Task title |
| `description` | `TEXT` | `DEFAULT ''` | Task description |
| `completed` | `BOOLEAN` | `DEFAULT FALSE` | Completion status |
| `deadline` | `TIMESTAMP` | `NULLABLE` | Due date/time |
| `project_id` | `INTEGER` | `REFERENCES projects(id) ON DELETE CASCADE` | Parent project (nullable for standalone tasks) |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Task owner |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Creation time |
| `updated_at` | `TIMESTAMP` | `DEFAULT NOW()` | Last update time |

> **Note:** When `project_id` is `NULL`, the task is standalone (no project). When it has a value, the task belongs to that project. This allows both project-based and independent tasks.

### `chat_messages`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique message identifier |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id) ON DELETE CASCADE` | Author of the message |
| `role` | `VARCHAR(50)` | `NOT NULL` | Message role (`user` or `assistant`) |
| `message` | `TEXT` | `NOT NULL` | Message content |
| `created_at` | `TIMESTAMP` | `DEFAULT NOW()` | Message timestamp |

**Indexes:**
- `idx_chat_messages_user_id` on `chat_messages(user_id, created_at DESC)` — optimizes chat history retrieval

### Entity Relationship

```
users ──┼── projects
  │            │
  │            │
  └────┼── tasks
  │
  └────┼── chat_messages
```

- A **user** has many **projects**, **tasks**, and **chat messages**.
- A **project** has many **tasks**.
- A **task** belongs to either a **user** (standalone) or a **project**.

---

## Database Migrations

Mr. TaskBot uses **Alembic** for version-controlled schema migrations.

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

> **Note:** This project uses raw SQL with Alembic rather than SQLAlchemy ORM models, so migrations are written manually for full control.

### Migration History

| Revision | Description |
|---|---|
| `001` | Initial schema — `users`, `projects`, `tasks`, `chat_messages` tables |
| `1a499eb06f1c` | Add `completed` and `deadline` columns to `tasks` |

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

---

### 🔐 Authentication

| Method | Endpoint | Auth | Rate Limit | Description |
|---|---|---|---|---|
| `POST` | `/auth/register` | ❌ | — | Register a new user |
| `POST` | `/auth/login` | ❌ | **5/min** | Log in and receive a JWT token |

#### `POST /auth/register`

**Request:**

```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response (201 Created):**

```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "created_at": "2026-07-05T10:30:00Z"
}
```

#### `POST /auth/login`

**Request:**

```json
{
  "username": "johndoe",
  "password": "securepassword123"
}
```

**Response (200 OK):**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### 📁 Projects

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/projects` | ✅ | Create a new project |
| `GET` | `/projects` | ✅ | List all user's projects |
| `GET` | `/projects/{id}` | ✅ | Get a project by ID |
| `PUT` | `/projects/{id}` | ✅ | Update a project |
| `DELETE` | `/projects/{id}` | ✅ | Delete a project (cascades to tasks) |

#### `POST /projects`

**Request:**

```json
{
  "title": "Website Redesign",
  "description": "Complete overhaul of the company website"
}
```

**Response (201 Created):**

```json
{
  "id": 1,
  "title": "Website Redesign",
  "description": "Complete overhaul of the company website",
  "user_id": 1,
  "created_at": "2026-07-05T10:30:00Z",
  "updated_at": "2026-07-05T10:30:00Z"
}
```

---

### ✅ Tasks

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/tasks` | ✅ | Create a standalone task (no project) |
| `GET` | `/tasks` | ✅ | List all user's tasks (optional `?project_id=` filter) |
| `GET` | `/tasks/{id}` | ✅ | Get a task by ID |
| `PUT` | `/tasks/{id}` | ✅ | Update a task |
| `DELETE` | `/tasks/{id}` | ✅ | Delete a task |
| `PUT` | `/tasks/{id}/deadline` | ✅ | Set a deadline for a task |

#### `POST /tasks`

**Request:**

```json
{
  "title": "Write API documentation",
  "description": "Document all REST endpoints for the task manager",
  "completed": false
}
```

**Response (201 Created):**

```json
{
  "id": 1,
  "title": "Write API documentation",
  "description": "Document all REST endpoints for the task manager",
  "completed": false,
  "deadline": null,
  "project_id": null,
  "user_id": 1,
  "created_at": "2026-07-05T10:30:00Z",
  "updated_at": "2026-07-05T10:30:00Z"
}
```

#### `PUT /tasks/{id}/deadline`

**Request:**

```json
{
  "deadline": "2026-07-10T17:00:00Z"
}
```

**Response (200 OK):**

```json
{
  "id": 1,
  "title": "Write API documentation",
  "description": "Document all REST endpoints for the task manager",
  "completed": false,
  "deadline": "2026-07-10T17:00:00Z",
  "project_id": null,
  "user_id": 1,
  "created_at": "2026-07-05T10:30:00Z",
  "updated_at": "2026-07-05T10:31:00Z"
}
```

---

### 📂 Project Tasks

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/projects/{project_id}/tasks` | ✅ | Create a task inside a project |
| `GET` | `/projects/{project_id}/tasks` | ✅ | List tasks for a specific project |
| `PUT` | `/projects/{project_id}/tasks/{task_id}` | ✅ | Update a task within a project |
| `DELETE` | `/projects/{project_id}/tasks/{task_id}` | ✅ | Delete a task from a project |
| `PUT` | `/projects/{project_id}/tasks/{task_id}/deadline` | ✅ | Set deadline for a project task |

#### `POST /projects/{project_id}/tasks`

**Request:**

```json
{
  "title": "Design homepage mockup",
  "description": "Create Figma mockups for the new homepage layout"
}
```

**Response (201 Created):**

```json
{
  "id": 2,
  "title": "Design homepage mockup",
  "description": "Create Figma mockups for the new homepage layout",
  "completed": false,
  "deadline": null,
  "project_id": 1,
  "user_id": 1,
  "created_at": "2026-07-05T11:00:00Z",
  "updated_at": "2026-07-05T11:00:00Z"
}
```

---

### 📊 Statistics

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/stats` | ✅ | Get completed vs. pending task counts |

#### `GET /stats`

**Response (200 OK):**

```json
{
  "total": 15,
  "completed": 9,
  "pending": 6
}
```

---

### 💬 Chat

| Method | Endpoint | Auth | Rate Limit | Description |
|---|---|---|---|---|
| `POST` | `/chat` | ✅ | **20/min** | Chat with Mr. TaskBot AI assistant |

#### `POST /chat`

**Request:**

```json
{
  "message": "What tasks are coming up soon?"
}
```

**Response (200 OK):**

```json
{
  "reply": "You have 6 pending tasks right now. Here's a quick look at what's on your plate:\n\n- Write API documentation — no deadline yet\n- Design homepage mockup — no deadline yet\n- Set up CI/CD pipeline — no deadline yet\n\nWould you like me to check which tasks have upcoming deadlines or help you organize them by priority?",
  "sender": "Mr. TaskBot"
}
```

> The chat endpoint is **context-aware** — it looks up the user's projects, tasks, and recent conversation history, then generates a personalized response via LangChain + Ollama (llama3.1).

---

### ❤️ Health

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/` | ❌ | Basic health check with service metadata |
| `GET` | `/health` | ❌ | Detailed health check with timestamp |

#### `GET /`

**Response (200 OK):**

```json
{
  "service": "Mr. TaskBot",
  "version": "0.1.0",
  "status": "operational"
}
```

#### `GET /health`

**Response (200 OK):**

```json
{
  "status": "healthy",
  "timestamp": "2026-07-05T10:30:00.123456+00:00"
}
```

---

## 🚦 Rate Limiting

Mr. TaskBot uses **SlowAPI** to enforce rate limits on sensitive endpoints, protecting against brute force and abuse.

| Endpoint | Rate Limit | Scope | Reason |
|---|---|---|---|
| `POST /auth/login` | **5 requests per minute** | Per IP address | Prevents brute force password guessing |
| `POST /chat` | **20 requests per minute** | Per IP address | Prevents chat API abuse |

When a rate limit is exceeded, the API returns:

```json
{
  "detail": "Rate limit exceeded: 5 per 1 minute"
}
```

**Response:** `429 Too Many Requests`

> All other endpoints (projects, tasks, stats, health) are **unlimited**.

---

## ⏰ Background Reminder System

Mr. TaskBot includes an automatic reminder system that runs as a background `asyncio` task during the application's lifetime.

### How It Works

1. **Startup**: When the FastAPI server starts, the `lifespan` handler launches an `asyncio.create_task()` that runs the reminder loop.
2. **Hourly Check**: Every **3,600 seconds (1 hour)**, the system queries the database for tasks with:
   - A non-null `deadline`
   - `completed = FALSE`
   - A deadline falling within the next 24 hours
3. **Detailed Logging**: For each upcoming task, the system logs:
   - The user's username
   - The task title
   - The associated project (or "No Project")
   - The number of hours remaining
   - The exact deadline timestamp
4. **Graceful Shutdown**: On application shutdown, the background task is properly cancelled.

### Example Log Output

```
2026-07-05 10:00:00 - task_manager - INFO - === DEADLINE REMINDERS: 2 task(s) upcoming ===
2026-07-05 10:00:00 - task_manager - INFO - REMINDER: User 'johndoe' — Task 'Write API docs' (Project: Website Redesign) is due in 3 hour(s) at 2026-07-05 13:00:00
2026-07-05 10:00:00 - task_manager - INFO - REMINDER: User 'johndoe' — Task 'Submit quarterly report' (Project: No Project) is due in 12 hour(s) at 2026-07-05 22:00:00
```

### Configuration

The reminder interval is set to **1 hour** (`REMINDER_INTERVAL_SECONDS = 3600` in `app/main.py`). The look-ahead window is **24 hours** (defined in `app/services/reminder.py`).

---

## Error Responses

The API returns standard HTTP status codes and consistent error payloads:

```json
{
  "detail": "Task not found"
}
```

| Status Code | Description |
|---|---|
| `200` | Success |
| `201` | Created |
| `204` | Deleted (no content) |
| `401` | Unauthorized (invalid or expired token) |
| `404` | Resource not found |
| `409` | Conflict (e.g., duplicate username or email) |
| `429` | Too Many Requests (rate limit exceeded) |

---

## Development

### Linting & Formatting

```bash
uv run ruff check .
uv run ruff format .
```

### Testing

```bash
uv run pytest
```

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
│   ├── __init__.py
│   ├── main.py                # FastAPI app, lifespan, router registration
│   ├── config.py              # Pydantic settings from environment
│   ├── database/
│   │   ├── __init__.py
│   │   └── connection.py      # PostgreSQL connection pool & query helpers
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── auth.py            # JWT creation, decoding, password hashing
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py            # /auth/register, /auth/login
│   │   ├── projects.py        # /projects CRUD
│   │   ├── tasks.py           # /tasks + /projects/{id}/tasks
│   │   ├── stats.py           # /stats
│   │   └── chat.py            # /chat
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py            # Pydantic models for auth
│   │   ├── project.py         # Pydantic models for projects
│   │   ├── task.py            # Pydantic models for tasks
│   │   └── chat.py            # Pydantic models for chat
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py            # Business logic for auth
│   │   ├── project.py         # Business logic for projects
│   │   ├── task.py            # Business logic for tasks
│   │   ├── stats.py           # Task statistics aggregation
│   │   ├── chat.py            # LangChain + Ollama integration
│   │   └── reminder.py        # Background deadline checker
│   └── utils/
│       ├── __init__.py
│       └── logger.py          # Rotating file + console logger
├── alembic/
│   ├── env.py                 # Alembic environment config
│   ├── script.py.mako
│   └── versions/
│       ├── 001_initial_schema.py
│       └── 1a499eb06f1c_add_completed_and_deadline_to_tasks.py
├── main.py                    # Project entry point
├── pyproject.toml             # Project metadata & dependencies
├── uv.lock                    # Locked dependency versions
├── docker-compose.yml         # Docker Compose (app + PostgreSQL)
├── Dockerfile                 # Docker image for the API
├── alembic.ini                # Alembic configuration
└── .env.example               # Environment variable template
```

---

<div align="center">
  <sub>Built with ❤️ using FastAPI, LangChain, and Ollama</sub>
  <br>
  <sub>Mr. TaskBot — Your friendly AI task management assistant 🤖</sub>
</div>
