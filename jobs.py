import argparse
import json

import producer
import worker
from queue_store import connect, queue_name


def recover(redis, queue):
    # ponytail: manual crash recovery, add per-worker leases for automatic recovery.
    count = 0
    while redis.lmove(f"{queue}:processing", queue, src="LEFT", dest="RIGHT") is not None:
        count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description="Inspect or run the Redis job queue")
    commands = parser.add_subparsers(dest="command", required=True)
    producer.add_arguments(commands.add_parser("produce"))
    commands.add_parser("consume")
    commands.add_parser("status")
    commands.add_parser("recover", help="Requeue in-flight jobs after stopping all workers")
    commands.add_parser("results")
    commands.add_parser("failures")
    args = parser.parse_args()

    if args.command == "produce":
        return producer.run(args)
    if args.command == "consume":
        return worker.run(once=True)

    with connect() as redis:
        queue = queue_name()
        if args.command == "recover":
            print(f"Requeued {recover(redis, queue)} job(s)")
        elif args.command == "status":
            print(json.dumps({
                "ready": redis.llen(queue),
                "processing": redis.llen(f"{queue}:processing"),
                "completed": redis.llen(f"{queue}:completed"),
                "failed": redis.llen(f"{queue}:failed"),
            }))
        else:
            suffix = "completed" if args.command == "results" else "failed"
            for entry in redis.lrange(f"{queue}:{suffix}", 0, 9):
                print(entry)


if __name__ == "__main__":
    main()
