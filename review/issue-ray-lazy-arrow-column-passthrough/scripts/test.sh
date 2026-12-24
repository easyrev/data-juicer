#!/usr/bin/env bash
set -euo pipefail
source "$HOME/dj-venv/bin/activate"
cd "$HOME"
sha256sum -c scripts.sha256
{
    date -u -Iseconds
    hostname
    for key in machine-type zone; do
        curl -fsS -H 'Metadata-Flavor: Google' "http://metadata.google.internal/computeMetadata/v1/instance/$key"
        echo
    done
    uname -a
    cat /etc/os-release
    lscpu
    free -h
    df -h / /dev/shm
    lsblk
    python -V
    uv --version
    git --version
    redis-server --version
    uv pip freeze
    for tree in base dedup arrow; do
        (cd "$HOME/dj-$tree"
         git rev-parse HEAD
         git status -sb
         git diff --exit-code HEAD
         PYTHONPATH="$PWD" python -c 'import data_juicer,os; print(data_juicer.__file__); assert data_juicer.__file__.startswith(os.getcwd()+"/")')
    done
    sha256sum -c scripts.sha256
} > results/environment.txt 2>&1
for tree in dedup arrow; do
    cd "$HOME/dj-$tree"
    if [[ "$tree" == dedup ]]; then
        tests=(tests/ops/deduplicator/test_ray_{basic,document,image,video}_deduplicator.py)
    else
        tests=(tests/ops/test_base_op.py tests/ops/mapper/test_python_{file,lambda}_mapper.py
               tests/core/data/test_ray_dataset.py tests/ops/test_mapper_fusion.py tests/ops/mapper/test_drop_text_contract.py)
    fi
    out="$HOME/results/$tree"
    echo "$(date -u -Iseconds) pytest $tree $(git rev-parse HEAD)"
    PYTHONPATH="$PWD" python -m pytest -x -v "${tests[@]}" > "$out/pytest.log" 2>&1
    tail -3 "$out/pytest.log"
    git diff --exit-code HEAD
done
