from __future__ import annotations

from .tasks import enqueue_daily_discovery


def enqueue_discovery_once() -> None:
    queued = enqueue_daily_discovery()
    print(f"Scout: {queued} jobs de discovery enfileirados.")


if __name__ == "__main__":
    enqueue_discovery_once()
