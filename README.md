# Redis job queue

I’m playing around with Redis lists for a FIFO job queue. A producer submits text
jobs, and a worker can echo the text, uppercase it, or count its words.

Install with `python -m pip install -r requirements.txt`. For a local run, start
Redis 6.2 or newer and set `export REDIS_URL=redis://localhost:6379/0`. The scripts
read `.env` when the variable is absent from the shell.

```sh
python producer.py --task uppercase "first task"
python producer.py --task word-count "a second task"
python worker.py
```

From another terminal, with the same `REDIS_URL`, run `python jobs.py status` for
queue counts and `python jobs.py results` for the ten latest results.
`python worker.py --once` handles a single job or exits after ten seconds
with an empty queue. The original `python jobs.py produce "hello"` and
`python jobs.py consume` commands still work.

The worker claims jobs in FIFO order using `BLMOVE`. Each claim goes onto a
processing list until the worker stores a result or records an invalid job.
Use `python jobs.py failures` to see the latest invalid jobs. If a worker
crashes, stop all workers, run `python jobs.py recover` to return unfinished
jobs to the front of the queue, then restart the workers. Multiple workers can
finish in a different order than they claimed jobs. Results and failures are
retained in Redis.

Run `REDIS_URL=redis://localhost:6379/0 python smoke_test.py` against a local
Redis instance to check FIFO order, recovery, and failure handling.
