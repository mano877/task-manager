import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import get_pool
from app.config import settings

# DATABASE_URL comes from the environment (CI sets it directly; locally it's
# read from .env by app.config.settings) — it must never be hardcoded here,
# since that would silently override whatever the environment provides.

# ── SAFETY CHECK ──────────────────────────────────────────────────────
# Refuse to run ANY test if the database URL doesn't contain "test"

if "test" not in settings.database_url:
    raise RuntimeError(
        f"\n\n🚨 DANGER: Tests are about to run against a NON-TEST database!\n"
        f"Current DATABASE_URL: {settings.database_url}\n"
        f"Database name must contain 'test' to proceed.\n"
        f"Tests aborted to protect your real data.\n"
    )

@pytest.fixture(autouse="true")
def clean_database():
    """
    Runs before each test. 
    Wipes all the data so every test starts with clean, empty database.
    Assume all tables already exists (created via , alembic upgrade head')
    """
    pool = get_pool()
    conn = pool.getconn()

    try:
        with conn.cursor() as cur: 
            cur.execute("""
            TRUNCATE TABLE chat_messages, tasks, projects, users 
            RESTART IDENTITY CASCADE;     
           """)
        conn.commit()

    finally:
        pool.putconn(conn)
        yield

@pytest.fixture  
def client():
    """ Provide a test client for making requests to API. """    
    return TestClient(app)  
