import os
from uuid import uuid4

from jobs import recover
from producer import enqueue
from queue_store import PAYLOAD_PREFIX, connect
from worker import work_one


def main():
    if "REDIS_URL" not in os.environ:
        raise SystemExit("Set REDIS_URL explicitly to a test Redis instance")

    queue = f"scratch:smoke:{uuid4().hex}"
    with connect() as redis:
        try:
            first, _ = enqueue(redis, queue, "uppercase", "hello")
            second, _ = enqueue(redis, queue, "word-count", "two words")
            for _ in range(2):
                assert redis.lmove(queue, f"{queue}:processing", src="RIGHT", dest="LEFT")
            redis.lpush(queue, "legacy job")
            assert recover(redis, queue) == 2
            assert work_one(redis, queue, timeout=1) == {
                "id": first, "task": "uppercase", "result": "HELLO"
            }
            assert work_one(redis, queue, timeout=1) == {
                "id": second, "task": "word-count", "result": 2
            }
            assert work_one(redis, queue, timeout=1) == {
                "id": None, "task": "echo", "result": "legacy job"
            }
            redis.lpush(queue, PAYLOAD_PREFIX + "{")
            assert "error" in work_one(redis, queue, timeout=1)
            assert redis.llen(f"{queue}:completed") == 3
            assert redis.llen(f"{queue}:failed") == 1
            assert redis.llen(f"{queue}:processing") == 0
        finally:
            redis.delete(queue, *(f"{queue}:{suffix}" for suffix in (
                "processing", "completed", "failed"
            )))
    print("Queue smoke test passed")


if __name__ == "__main__":
    main()
