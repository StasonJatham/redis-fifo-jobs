import argparse
import json

from queue_store import PAYLOAD_PREFIX, connect, queue_name

FINISH_JOB = """
if redis.call('LPOS', KEYS[1], ARGV[1]) then
    redis.call('LPUSH', KEYS[2], ARGV[2])
    return redis.call('LREM', KEYS[1], 1, ARGV[1])
end
return 0
"""


def process(raw):
    if not raw.startswith(PAYLOAD_PREFIX):
        return {"id": None, "task": "echo", "result": raw}

    job = json.loads(raw[len(PAYLOAD_PREFIX):])
    if not isinstance(job, dict) or not all(
        isinstance(job.get(field), str) for field in ("id", "task", "text")
    ):
        raise ValueError("Invalid job fields")

    task, result = job["task"], job["text"]
    if task == "uppercase":
        result = result.upper()
    elif task == "word-count":
        result = len(result.split())
    elif task != "echo":
        raise ValueError("Unknown task")
    return {"id": job["id"], "task": task, "result": result}


def work_one(redis, queue, timeout=10):
    processing = f"{queue}:processing"
    raw = redis.blmove(queue, processing, timeout, src="RIGHT", dest="LEFT")
    if raw is None:
        return None

    destination = f"{queue}:completed"
    try:
        result = process(raw)
    except ValueError as error:
        destination = f"{queue}:failed"
        result = {"error": str(error), "payload": raw}
    if not redis.eval(FINISH_JOB, 2, processing, destination, raw, json.dumps(result)):
        raise RuntimeError("Claim is missing from the processing list")
    return result


def run(once=False):
    with connect() as redis:
        queue = queue_name()
        try:
            while True:
                result = work_one(redis, queue)
                if result is not None:
                    print(json.dumps(result), flush=True)
                elif once:
                    print("No job received")
                if once:
                    return
        except KeyboardInterrupt:
            return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the FIFO job worker")
    parser.add_argument("--once", action="store_true", help="Wait for a single job")
    run(parser.parse_args().once)
