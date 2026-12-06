import os
from pathlib import Path

from dotenv import load_dotenv
from redis import Redis

TASKS = ("echo", "uppercase", "word-count")
PAYLOAD_PREFIX = "scratch-job-v1:"


def connect():
    load_dotenv(Path(__file__).with_name(".env"))
    return Redis.from_url(
        os.environ["REDIS_URL"],
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=15,
    )


def queue_name():
    return os.environ.get("REDIS_QUEUE", "scratch:jobs")
