#!/usr/bin/env bash
# Ongoing sensor learning for VNotes: a small batch of NEW consumers every run
# (cron :10/:40), so the API keeps learning.
# Usage: ./run_learning_slice.sh [consumers]   (default ${LEARN_CONSUMERS:-25})
set -u
cd "$(dirname "$(readlink -f "$0")")"
N="${1:-${LEARN_CONSUMERS:-25}}"
BASE_URL="${VNOTES_BASE_URL:-http://notes-mikec.cropseyit.com:30000}"
mkdir -p logs
{ echo "$(date '+%F %T') learning slice: $N new consumers -> $BASE_URL"
  python3 vnotes_warmup.py --base-url "$BASE_URL" --consumers "$N" --threads 4 2>&1; } >> logs/learning_slice.log
