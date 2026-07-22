from __future__ import annotations

import os

from redis import Redis
from rq import Queue


def redis_connection() -> Redis:
    return Redis.from_url(os.getenv("SCOUT_REDIS_URL", "redis://localhost:6379/0"))


def discovery_queue() -> Queue:
    return Queue("scout-discovery", connection=redis_connection(), default_timeout=900)
