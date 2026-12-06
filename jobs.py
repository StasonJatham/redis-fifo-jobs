import argparse
import os

from dotenv import load_dotenv
from redis import Redis

load_dotenv()

parser = argparse.ArgumentParser()
commands = parser.add_subparsers(dest="command", required=True)
commands.add_parser("produce").add_argument("job")
commands.add_parser("consume")
args = parser.parse_args()

with Redis.from_url(os.environ["REDIS_URL"], decode_responses=True) as redis:
    if args.command == "produce":
        print(f"Queue length: {redis.lpush('scratch:jobs', args.job)}")
    else:
        job = redis.brpop("scratch:jobs", timeout=10)
        print(job[1] if job else "No job received")
