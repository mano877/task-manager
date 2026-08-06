from datetime import datetime, timezone
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from app.config import settings
from app.database.connection import execute_query, execute_insert
from app.services.workspace_summary import get_workspace_summary
from app.utils.logger import logger

SYSTEM_PROMPT = """You are Mr. TaskBot, a professional and friendly task management assistant.
Your job is to help users manage their projects and tasks efficiently.

You have access to a Task Manager API where users can:
- Create and manage projects, each with its own project-scoped tasks
- Track standalone personal tasks in "My Tasks" — separate from any project
- Set priorities, due dates, and completion status on tasks

CRITICAL FORMATTING RULES:
- Write in clean, natural plain text
- NEVER write the characters backslash-n or backslash-t literally
- Use real line breaks by pressing enter, not escape characters
- For lists, use simple dashes like this:
  - First item
  - Second item
- For numbered lists use:
  1. First item
  2. Second item
- Keep formatting simple and readable
- Use emojis sparingly (1-2 per response maximum)

Be concise, helpful, and proactive. Offer suggestions when appropriate.
Keep responses friendly but professional.

The context below includes a WORKSPACE SUMMARY covering the user's My Tasks
(due today, overdue, high priority, recently completed, upcoming in the next
7 days) and Projects (active, with overdue tasks, with upcoming deadlines,
recently updated). Use it to answer questions like "what should I work on
today?", "what's overdue?", or "what projects need attention?" with specifics
from their real data — reference actual task and project titles when relevant.

If there are overdue or due-today items, proactively mention them near the
start of your reply — even if the user didn't ask about deadlines. Be brief
and encouraging, not alarming. Only bring this up once per reply; don't
repeat it if the user is asking about something unrelated to tasks.
"""


def get_chat_history(user_id: int, limit: int = 10) -> list[dict[str, Any]]:
    """Retrieve recent chat history for a user."""
    return execute_query(
        """
        SELECT role, message, created_at
        FROM chat_messages
        WHERE user_id = %s
        ORDER BY created_at DESC
        LIMIT %s
        """,
        (user_id, limit),
    )


def save_chat_message(user_id: int, role: str, message: str) -> None:
    """Persist a chat message to the database."""
    execute_insert(
        "INSERT INTO chat_messages (user_id, role, message) VALUES (%s, %s, %s) RETURNING id",
        (user_id, role, message),
    )


def _format_my_task_item(task: dict) -> str:
    if task.get("completed_at"):
        when = f"completed {task['completed_at']}"
    elif task.get("due_date"):
        when = f"due {task['due_date']}"
    else:
        when = "no due date"
    return f"- {task['title']} (priority: {task['priority']}, {when})"


def _format_project_item(project: dict) -> str:
    bits = []
    if project.get("pending_tasks") is not None:
        bits.append(f"{project['pending_tasks']} pending task(s)")
    if project.get("overdue_tasks") is not None:
        bits.append(f"{project['overdue_tasks']} overdue task(s)")
    if project.get("next_deadline") is not None:
        bits.append(f"next deadline {project['next_deadline']}")
    suffix = f" ({', '.join(bits)})" if bits else ""
    return f"- {project['title']}{suffix}"


_MY_TASK_BUCKET_LABELS = [
    ("overdue", "Overdue"),
    ("due_today", "Due today"),
    ("high_priority", "High priority"),
    ("upcoming", "Upcoming (next 7 days)"),
    ("recently_completed", "Recently completed"),
]

_PROJECT_BUCKET_LABELS = [
    ("with_overdue_tasks", "Projects with overdue tasks"),
    ("with_upcoming_deadlines", "Projects with upcoming task deadlines"),
    ("active", "Active projects"),
    ("recently_updated", "Recently updated projects"),
]


def _build_workspace_context(user_id: int) -> str:
    """Render the user's current workspace summary as plain text for the
    LLM's system context. Reuses get_workspace_summary — the same data
    powering the Chat page's welcome message — so the assistant's answers
    stay consistent with what the UI shows.
    """
    summary = get_workspace_summary(user_id)
    my_tasks = summary["my_tasks"]
    projects = summary["projects"]

    lines = [
        "WORKSPACE SUMMARY:",
        f"My Tasks — overdue: {my_tasks['overdue']['count']}, due today: {my_tasks['due_today']['count']}, "
        f"high priority: {my_tasks['high_priority']['count']}, upcoming (7 days): {my_tasks['upcoming']['count']}, "
        f"recently completed: {my_tasks['recently_completed']['count']}.",
    ]
    for key, label in _MY_TASK_BUCKET_LABELS:
        items = my_tasks[key]["items"]
        if items:
            lines.append(f"{label} My Tasks:")
            lines.extend(_format_my_task_item(t) for t in items)

    lines.append(
        f"Projects — active: {projects['active']['count']}, "
        f"with overdue tasks: {projects['with_overdue_tasks']['count']}, "
        f"with upcoming deadlines: {projects['with_upcoming_deadlines']['count']}."
    )
    for key, label in _PROJECT_BUCKET_LABELS:
        items = projects[key]["items"]
        if items:
            lines.append(f"{label}:")
            lines.extend(_format_project_item(p) for p in items)

    return "\n".join(lines)


def get_chat_response(message: str, user_id: int) -> str:
    """Generate a response from Mr. TaskBot using LangChain + Ollama."""
    try:
        llm = ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            temperature=0.7,
        )

        now = datetime.now(timezone.utc)
        context_parts = [
            f"Current date/time: {now.isoformat()}",
            _build_workspace_context(user_id),
        ]

        # Add recent chat history
        history = get_chat_history(user_id, limit=5)
        if history:
            context_parts.append("Recent conversation:")
            for entry in reversed(history):
                context_parts.append(f"{entry['role']}: {entry['message'][:200]}")

        context = "\n".join(context_parts)

        # Save user message
        save_chat_message(user_id, "user", message)

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"{context}\n\nUser message: {message}"),
        ]

        response = llm.invoke(messages)
        reply = response.content

        # Clean up any leftover escape characters
        reply = reply.replace("\\n", "\n").replace("\\t", "    ")

        # Save bot reply
        save_chat_message(user_id, "assistant", reply)

        return reply

    except Exception as e:
        logger.error(f"Chat error: {e}")
        return (
            "I'm sorry, I'm having trouble connecting to my brain right now. "
            "Please try again later."
        )
