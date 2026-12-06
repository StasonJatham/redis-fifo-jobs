import argparse
import json
from uuid import uuid4

from queue_store import PAYLOAD_PREFIX, TASKS, connect, queue_name


def add_arguments(parser):
    parser.add_argument("text")
    parser.add_argument("--task", choices=TASKS, default="echo")


def enqueue(redis, queue, task, text):
    job_id = uuid4().hex
    payload = json.dumps({"id": job_id, "task": task, "text": text})
    return job_id, redis.lpush(queue, PAYLOAD_PREFIX + payload)


def run(args):
    with connect() as redis:
        job_id, length = enqueue(redis, queue_name(), args.task, args.text)
        print(f"Queued {job_id} (ready: {length})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enqueue a text job")
    add_arguments(parser)
    run(parser.parse_args())
