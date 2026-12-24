#!/usr/bin/env bash
set -euo pipefail
source "$HOME/dj-venv/bin/activate"
cd "$HOME"
sha256sum -c scripts.sha256
# A separate copy selects the live local backend. The actor probes use the original.
sed 's/Faulty(num_proc=2,dedup_set_num=2)/Faulty(num_proc=2,dedup_set_num=2,backend="redis",redis_address="redis:\/\/127.0.0.1:6379\/15")/' repros/1_dedup_worker_kill.py > repros/redis_kill.py
grep 'backend="redis"' repros/redis_kill.py
probe() {
    local case_id=$1
    shift
    local stem="$out/r$round-$tree-$case_id"
    echo "$(date -u -Iseconds) $stem $(git rev-parse HEAD) $*" | tee -a "$out/order.log"
    PYTHONPATH="$PWD" python "$HOME/repros/$@" > "$stem.log" 2>&1
    python - "$stem" "$tree" <<'PY'
import sys, json
stem, tree = sys.argv[1:]
records = [s for s in open(stem+'.log') if s.startswith('{"tree":')]
assert len(records)==1 and json.loads(records[0])['tree']=='dj-'+tree, records
print(records[0].rstrip())
open(stem+'.jsonl','x').writelines(records)
PY
}
for suite in dedup arrow; do
    out="$HOME/results/$suite"
    for round in 1 2 3; do
        for tree in base "$suite"; do
            cd "$HOME/dj-$tree"
            git diff --exit-code HEAD
            if [[ "$suite" == dedup ]]; then
                probe kill 1_dedup_worker_kill.py kill
                probe healthy 1_dedup_worker_kill.py healthy
                probe wall 1_dedup_healthy_wall.py
                redis-cli -n 15 ping >> "$out/order.log"
                probe redis redis_kill.py kill
                redis-cli -n 15 dbsize >> "$out/order.log"
            else
                for shape in emb blob; do
                    for op in mapper filter; do
                        probe "$shape-$op" 3_untouched_columns.py "$shape" "$op"
                    done
                done
                probe lance 3_lance_vector_index.py
            fi
        done
    done
done
