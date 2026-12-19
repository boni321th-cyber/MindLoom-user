"""Run the dedicated Redis lesson worker: python -m src.job_worker."""
from __future__ import annotations

import os

from redis import Redis
from rq import Queue, Worker
from rq.serializers import JSONSerializer

from src.job_queue import ASSESSMENT_QUEUE_NAME, QUEUE_NAME


def main() -> None:
    url = os.getenv("MINDLOOM_REDIS_URL", "").strip()
    if not url:
        raise SystemExit("MINDLOOM_REDIS_URL is required for the lesson worker.")
    connection = Redis.from_url(
        url, decode_responses=False, socket_connect_timeout=2,
        socket_timeout=2, health_check_interval=30,
    )
    connection.ping()
    queues = [
        Queue(name, connection=connection, serializer=JSONSerializer)
        for name in (QUEUE_NAME, ASSESSMENT_QUEUE_NAME)
    ]
    worker = Worker(queues, connection=connection, serializer=JSONSerializer)
    worker.work(with_scheduler=False, dequeue_strategy="round_robin")


if __name__ == "__main__":
    main()
