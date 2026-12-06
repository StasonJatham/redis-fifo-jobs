# Redis job queue

I’m playing around with Redis lists as a FIFO queue. A producer adds a string and a consumer waits for a job, prints it, and exits.

Install with `python -m pip install -r requirements.txt` and check `REDIS_URL` in `.env`. With Redis running, try `python jobs.py produce "resize photo"` and `python jobs.py consume`. The consumer waits up to ten seconds if the queue is empty.
