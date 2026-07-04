import json
from typing import Any, Optional

import redis as redis_lib

from app.config import settings
from app.utils.logger import logger

_redis_client: Optional[redis_lib.Redis] = None

CACHE_TTL = 300  # 5 minutes


def get_redis() -> redis_lib.Redis:
    """Get or create the Redis client singleton."""
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis_lib.Redis.from_url(
                settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=2,
            )
            _redis_client.ping()
            logger.info("Connected to Redis")
        except Exception as e:
            logger.warning(f"Redis connection failed (caching disabled): {e}")
            _redis_client = None  # type: ignore
    return _redis_client  # type: ignore


def cache_get(key: str) -> Any | None:
    """Get a value from cache."""
    client = get_redis()
    if client is None:
        return None
    try:
        data = client.get(key)
        return json.loads(data) if data else None
    except Exception as e:
        logger.warning(f"Cache GET error: {e}")
        return None


def cache_set(key: str, value: Any, ttl: int = CACHE_TTL) -> None:
    """Set a value in cache with TTL."""
    client = get_redis()
    if client is None:
        return
    try:
        client.setex(key, ttl, json.dumps(value, default=str))
    except Exception as e:
        logger.warning(f"Cache SET error: {e}")


def cache_delete(key: str) -> None:
    """Delete a key from cache."""
    client = get_redis()
    if client is None:
        return
    try:
        client.delete(key)
    except Exception as e:
        logger.warning(f"Cache DELETE error: {e}")


def cache_clear_pattern(pattern: str) -> None:
    """Delete all keys matching a pattern."""
    client = get_redis()
    if client is None:
        return
    try:
        for key in client.scan_iter(match=pattern):
            client.delete(key)
    except Exception as e:
        logger.warning(f"Cache CLEAR error: {e}")
