# VNotes traffic generator (learning warmup)

Sends normal user traffic to VNotes so an API security sensor can learn the API.
Each consumer is a new account with its own public client IP (`X-Forwarded-For`),
User-Agent and Bearer token.

## Steps

1. Install the dependency:

   ```
   pip install requests
   ```

2. Run 10 consumers as a test:

   ```
   python3 vnotes_warmup.py --base-url http://notes.cropseyit.com --consumers 10
   ```

   Expected output (counts vary):

   ```
   warmup.login: {'ok': 10}
   warmup.me: {200: 10}
   warmup.note_create: {201: 14}
   warmup.note_get: {200: 10}
   warmup.note_list: {200: 10}
   warmup.public_recent: {200: 10}
   warmup.public_recent_anon: {200: 10}
   warmup.register: {201: 10}
   warmup.stats: {200: 10}
   ```

3. Run the full paced warmup (5000 consumers, 100 every 3 minutes, about 2.5 hours):

   ```
   ./run_learning_paced.sh 5000
   ```

4. Watch progress:

   ```
   tail -f logs/learning_paced.log
   ```

Point it only at your own lab instance. Set `VNOTES_BASE_URL` to use another host.

## Ongoing learning

`run_learning_slice.sh` sends a small batch of new consumers (default 25, set
`LEARN_CONSUMERS` to change). Run it from cron so the API keeps learning:

```
10,40 * * * * /home/mcropsey/vnotes/traffic-gen/run_learning_slice.sh
```

Log: `logs/learning_slice.log`.
