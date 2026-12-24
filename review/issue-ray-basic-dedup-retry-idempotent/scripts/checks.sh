#!/usr/bin/env bash
set -euo pipefail
source "$HOME/dj-venv/bin/activate"
cd "$HOME"
mkdir -p results/{dedup,arrow}
for tree in dedup arrow; do
    cd "$HOME/dj-$tree"
    out="$HOME/results/$tree"
    git diff --name-only HEAD^ HEAD > "$out/files.txt"
    mapfile -t files < "$out/files.txt"
    git diff --exit-code HEAD
    echo "$(date -u -Iseconds) pre-commit $tree $(git rev-parse HEAD)"
    pre-commit run --files "${files[@]}" > "$out/pre-commit.log" 2>&1
    git diff --exit-code HEAD
    tail -12 "$out/pre-commit.log"
done
