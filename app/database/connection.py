import psycopg2
from psycopg2 import extras
from psycopg2.pool import ThreadedConnectionPool

from app.config import settings

from psycopg2.extras import RealDictCursor

from contextlib import contextmanager

_pool: ThreadedConnectionPool | None = None


def get_pool() -> ThreadedConnectionPool:
    """Get or create the connection pool singleton."""
    global _pool
    if _pool is None:
        _pool = ThreadedConnectionPool(
            minconn=2,
            maxconn=10,
            dsn=settings.database_url,
        )
    return _pool


def get_connection():
    """Get a connection from the pool."""
    pool = get_pool()
    conn = pool.getconn()
    conn.autocommit = False
    return conn


def return_connection(conn):
    """Return a connection to the pool."""
    pool = get_pool()
    pool.putconn(conn)


def execute_query(query: str, params: tuple | None = None, fetch: bool = True) -> list[dict] | None:
    """Execute a query and return results as dictionaries."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute(query, params or ())
            if fetch:
                return cur.fetchall()
            conn.commit()
            return None
    except Exception:
        conn.rollback()
        raise
    finally:
        return_connection(conn)


def execute_query_one(query: str, params: tuple | None = None) -> dict | None:
    """Execute a query and return a single row."""
    results = execute_query(query, params)
    return results[0] if results else None


def execute_insert(query: str, params: tuple | None = None) -> int | None:
    """Execute an INSERT and return the new row ID."""
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute(query, params or ())
            conn.commit()
            row = cur.fetchone()
            return row["id"] if row else None
    except Exception:
        conn.rollback()
        raise
    finally:
        return_connection(conn)

def execute_query_one(query: str, params: tuple = ()) -> Optional[dict]:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            conn.commit()  # ← add this!
            return cur.fetchone()

def execute_update(query: str, params: tuple | None = None) -> int:
    """Execute an UPDATE/DELETE and return affected row count."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params or ())
            conn.commit()
            return cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        return_connection(conn)

def execute_query_one(query: str, params: tuple = ()) -> Optional[dict]:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            conn.commit()  # ← add this!
            return cur.fetchone()


def init_db():
    """Initialize database schema — create tables if they don't exist."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(100) UNIQUE NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    hashed_password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    description TEXT DEFAULT '',
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    role VARCHAR(50) NOT NULL,
                    message TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_chat_messages_user_id
                ON chat_messages(user_id, created_at DESC);
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    description TEXT DEFAULT '',
                    completed BOOLEAN DEFAULT FALSE,
                    deadline TIMESTAMP,
                    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                );
            """)
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        return_connection(conn)

def execute_query_one(query: str, params: tuple = ()) -> Optional[dict]:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params)
            conn.commit()  # ← add this!
            return cur.fetchone()

@contextmanager
def get_db():
    """Context manager — yields a psycopg2 connection."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()