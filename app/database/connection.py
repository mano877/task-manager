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