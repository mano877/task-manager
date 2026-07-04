import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.database.connection import init_db
from app.routers import auth, chat, projects, stats, tasks
from app.routers.tasks import project_task_router
from app.services.reminder import check_upcoming_deadlines
from app.utils.logger import logger


REMINDER_INTERVAL_SECONDS = 3600  # Check deadlines every hour


async def reminder_loop():
    """Background task that periodically checks upcoming deadlines."""
    while True:
        try:
            check_upcoming_deadlines()
        except Exception as e:
            logger.error(f"Reminder check failed: {e}")
        await asyncio.sleep(REMINDER_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    logger.info(f"{settings.app_name} v{settings.app_version} starting up...")

    # Initialize database tables
    try:
        init_db()
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")

    # Start background reminder task
    reminder_task = asyncio.create_task(reminder_loop())
    logger.info(f"Background reminder task started (every {REMINDER_INTERVAL_SECONDS}s)")

    yield

    # Cancel background task on shutdown
    reminder_task.cancel()
    try:
        await reminder_task
    except asyncio.CancelledError:
        pass

    logger.info(f"{settings.app_name} shutting down...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A professional task management API powered by AI — Mr. TaskBot at your service!",
    lifespan=lifespan,
)

# Rate limit error handler
app.state.limiter = auth.limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Include routers
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(project_task_router)
app.include_router(stats.router)
app.include_router(chat.router)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
    }


@app.get("/health", tags=["Health"])
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

