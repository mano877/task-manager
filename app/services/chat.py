from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from app.config import settings
from app.database.connection import execute_query, execute_insert
from app.utils.logger import logger

SYSTEM_PROMPT = """You are Mr. TaskBot, a professional and friendly task management assistant.
Your job is to help users manage their projects and tasks efficiently.

You have access to a Task Manager API where users can:
- Create and manage projects
- Create and manage tasks with deadlines
- Track task completion status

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


def get_chat_response(message: str, user_id: int) -> str:
    """Generate a response from Mr. TaskBot using LangChain + Ollama."""
    try:
        llm = ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            temperature=0.7,
        )

        # Get user task and project details
        task_result = execute_query(
            "SELECT COUNT(*) AS count FROM tasks WHERE user_id = %s", (user_id,)
        )
        task_count = task_result[0]["count"] if task_result else 0
        project_result = execute_query(
            "SELECT COUNT(*) AS count FROM projects WHERE user_id = %s", (user_id,)
        )
        project_count = project_result[0]["count"] if project_result else 0

        # Get actual task details for accurate responses
        tasks = execute_query(
            """SELECT title, completed, deadline FROM tasks 
               WHERE user_id = %s ORDER BY created_at DESC LIMIT 20""",
            (user_id,),
        )

        # Build context with real data
        context_parts = [
            f"User stats: {project_count} projects, {task_count} tasks."
        ]

        if tasks:
            context_parts.append("User's actual tasks:")
            for t in tasks:
                status = "completed" if t["completed"] else "pending"
                deadline = t["deadline"] if t["deadline"] else "no deadline"
                context_parts.append(f"- {t['title']} ({status}, due: {deadline})")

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