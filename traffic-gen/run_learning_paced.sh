#!/usr/bin/env bash
# Paced VNotes learning warmup (API security sensor consumer learning).
# Kong rate-limits each service per IP (1000/min, 20000/hour), so run
# 100 consumers every 3 min. Usage: ./run_learning_paced.sh [total] (default 5000)
# Log: logs/learning_paced.log
set -u
cd "$(dirname "$0")"
BASE_URL="${VNOTES_BASE_URL:-http://notes-mikec.cropseyit.com:30000}"
TOTAL="${1:-5000}"; CHUNK=100; PERIOD=180; ROUNDS=$(( (TOTAL + CHUNK - 1) / CHUNK ))
mkdir -p logs; LOG=logs/learning_paced.log
echo "$(date '+%F %T') start: $ROUNDS rounds x $CHUNK consumers -> $BASE_URL" >> "$LOG"
for r in $(seq 1 "$ROUNDS"); do
  t0=$(date +%s); echo "$(date '+%F %T') round $r/$ROUNDS" >> "$LOG"
  python3 vnotes_warmup.py --base-url "$BASE_URL" --consumers "$CHUNK" --threads 8 >> "$LOG" 2>&1
  left=$(( PERIOD - ($(date +%s) - t0) ))
  [ "$r" -lt "$ROUNDS" ] && [ "$left" -gt 0 ] && sleep "$left"
done
echo "$(date '+%F %T') done: $((ROUNDS * CHUNK)) consumers" >> "$LOG"
