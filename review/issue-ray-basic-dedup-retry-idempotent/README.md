# Issue ray-basic-dedup-retry-idempotent — Ray exact deduplication after worker termination — execution record

[Verbatim handoff](handoff.md)

## Branches and commits

| Role | Ref | Commit |
| --- | --- | --- |
| Pure PR | `fix/ray-basic-dedup-retry-idempotent` | `093cdde6866f5b48bc86e640cb1079d1f77aaf85` |
| Review | `review/ray-basic-dedup-retry-idempotent` | `git log -1 --format=%H -- review/issue-ray-basic-dedup-retry-idempotent/` on this branch |
| Upstream baseline | `upstream/main` | `84cebb667bbdf770efe56dece268ee2f2c2b1c14` |
| Upstream PR | Not opened in this round | — |

## Environment

One Compute Engine VM, `dj-vm-bench`, in `us-central1-a` on 2026-12-24. Ubuntu 24.04.5 LTS, e2-standard-16, AMD EPYC 7B12, 16 vCPUs, 64 GB RAM, 100 GB pd-ssd, 32 GiB /dev/shm. CPython 3.11.18, Ray 2.52.0, PyArrow 22.0.0, pandas 2.3.3, datasets 5.0.1, pylance 15.0.0, Redis server 7.0.15, redis 8.2.1. [Environment, package versions and import paths](results/environment.txt).

## Commands run

The shared runner covered both pairs in sequence. The files under `scripts/` are relative to the VM home directory. The baseline came from a shallow fetch. The candidate commits came from this local bundle command.

```bash
git bundle create changes.bundle fix/ray-basic-dedup-retry-idempotent fix/ray-lazy-arrow-column-passthrough ^upstream/main
```

The VM received the bundle, launchers, checksum file and repros. The following commands ran on the VM.

```bash
bash setup.sh >setup.log 2>&1
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq redis-server libgl1 >apt.log 2>&1
redis-cli ping
bash install.sh >install.log 2>&1
bash checks.sh
mkdir -p build-cache
mv dj-base/build dj-base/data_juicer/ops/deduplicator/{minhash*.so,tokenize*.so,tokenize.c} build-cache/
bash test.sh && bash bench.sh
```

[Hooks](scripts/checks.sh) used the paths in [files.txt](results/dedup/files.txt). [Tests](scripts/test.sh) used `python -m pytest -x -v`. [Benchmarks](scripts/bench.sh) ran with the working directory and `PYTHONPATH` set to the tested checkout. [Run order, arguments and SHAs](results/dedup/order.log). Run `python3 scripts/collect.py dedup` from this directory to recompute the rows.

## Results

Each pair ran baseline then candidate. Each metric uses three independent script invocations per tree. Numeric ranges span those three outputs. Categorical fields show counts. Raw filenames use `r1`, `r2` and `r3`. Each JSON line also appears in the corresponding combined stdout and stderr log.

`kill` and `healthy` used the actor backend. `redis` used a separate copy selecting the local Redis database 15. Each `wall` invocation ran one warm-up and five timed operations. The table aggregates the three per-invocation medians, with all 15 timings in the JSON `all` arrays.

| Metric | Build | Tested commit | Runs | Median | Min–max | Handoff criterion | Raw data |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pre-commit | candidate | `093cdde68` | 1 | exit 0 | — | Step 2, touched files | [hooks](results/dedup/pre-commit.log) |
| pytest | candidate | `093cdde68` | 1 | exit 0, 44 items, 5 subtests, 2 warnings, 66.41 s | — | Step 2, regression suites | [pytest](results/dedup/pytest.log) |
| kill · `rows_in` | baseline | `84cebb667` | 3 | `20000` | 20000–20000 | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `rows_in` | candidate | `093cdde68` | 3 | `20000` | 20000–20000 | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| kill · `distinct_expected` | baseline | `84cebb667` | 3 | `10000` | 10000–10000 | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `distinct_expected` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| kill · `rows_kept` | baseline | `84cebb667` | 3 | `9000` | 9000–9000 | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `rows_kept` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| kill · `distinct_kept` | baseline | `84cebb667` | 3 | `9000` | 9000–9000 | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `distinct_kept` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| kill · `docs_lost` | baseline | `84cebb667` | 3 | `1000` | 1000–1000 | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `docs_lost` | candidate | `093cdde68` | 3 | `0` | 0–0 | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| kill · `dups_kept` | baseline | `84cebb667` | 3 | `0` | 0–0 | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `dups_kept` | candidate | `093cdde68` | 3 | `0` | 0–0 | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| kill · `killed` | baseline | `84cebb667` | 3 | `True × 3` | — | Step 2, kill | [r1](results/dedup/r1-base-kill.jsonl) [r2](results/dedup/r2-base-kill.jsonl) [r3](results/dedup/r3-base-kill.jsonl) |
| kill · `killed` | candidate | `093cdde68` | 3 | `True × 3` | — | Step 2, kill | [r1](results/dedup/r1-dedup-kill.jsonl) [r2](results/dedup/r2-dedup-kill.jsonl) [r3](results/dedup/r3-dedup-kill.jsonl) |
| healthy · `rows_in` | baseline | `84cebb667` | 3 | `20000` | 20000–20000 | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `rows_in` | candidate | `093cdde68` | 3 | `20000` | 20000–20000 | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| healthy · `distinct_expected` | baseline | `84cebb667` | 3 | `10000` | 10000–10000 | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `distinct_expected` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| healthy · `rows_kept` | baseline | `84cebb667` | 3 | `10000` | 10000–10000 | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `rows_kept` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| healthy · `distinct_kept` | baseline | `84cebb667` | 3 | `10000` | 10000–10000 | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `distinct_kept` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| healthy · `docs_lost` | baseline | `84cebb667` | 3 | `0` | 0–0 | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `docs_lost` | candidate | `093cdde68` | 3 | `0` | 0–0 | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| healthy · `dups_kept` | baseline | `84cebb667` | 3 | `0` | 0–0 | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `dups_kept` | candidate | `093cdde68` | 3 | `0` | 0–0 | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| healthy · `killed` | baseline | `84cebb667` | 3 | `False × 3` | — | Step 2, healthy | [r1](results/dedup/r1-base-healthy.jsonl) [r2](results/dedup/r2-base-healthy.jsonl) [r3](results/dedup/r3-base-healthy.jsonl) |
| healthy · `killed` | candidate | `093cdde68` | 3 | `False × 3` | — | Step 2, healthy | [r1](results/dedup/r1-dedup-healthy.jsonl) [r2](results/dedup/r2-dedup-healthy.jsonl) [r3](results/dedup/r3-dedup-healthy.jsonl) |
| wall · `rows` | baseline | `84cebb667` | 3 | `400000` | 400000–400000 | Step 2, wall | [r1](results/dedup/r1-base-wall.jsonl) [r2](results/dedup/r2-base-wall.jsonl) [r3](results/dedup/r3-base-wall.jsonl) |
| wall · `rows` | candidate | `093cdde68` | 3 | `400000` | 400000–400000 | Step 2, wall | [r1](results/dedup/r1-dedup-wall.jsonl) [r2](results/dedup/r2-dedup-wall.jsonl) [r3](results/dedup/r3-dedup-wall.jsonl) |
| wall · `median_s` | baseline | `84cebb667` | 3 | `5.94` | 5.94–6.05 | Step 2, wall | [r1](results/dedup/r1-base-wall.jsonl) [r2](results/dedup/r2-base-wall.jsonl) [r3](results/dedup/r3-base-wall.jsonl) |
| wall · `median_s` | candidate | `093cdde68` | 3 | `5.82` | 5.76–6.0 | Step 2, wall | [r1](results/dedup/r1-dedup-wall.jsonl) [r2](results/dedup/r2-dedup-wall.jsonl) [r3](results/dedup/r3-dedup-wall.jsonl) |
| wall · `kept` | baseline | `84cebb667` | 3 | `100000` | 100000–100000 | Step 2, wall | [r1](results/dedup/r1-base-wall.jsonl) [r2](results/dedup/r2-base-wall.jsonl) [r3](results/dedup/r3-base-wall.jsonl) |
| wall · `kept` | candidate | `093cdde68` | 3 | `100000` | 100000–100000 | Step 2, wall | [r1](results/dedup/r1-dedup-wall.jsonl) [r2](results/dedup/r2-dedup-wall.jsonl) [r3](results/dedup/r3-dedup-wall.jsonl) |
| redis · `rows_in` | baseline | `84cebb667` | 3 | `20000` | 20000–20000 | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `rows_in` | candidate | `093cdde68` | 3 | `20000` | 20000–20000 | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |
| redis · `distinct_expected` | baseline | `84cebb667` | 3 | `10000` | 10000–10000 | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `distinct_expected` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |
| redis · `rows_kept` | baseline | `84cebb667` | 3 | `9000` | 9000–9000 | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `rows_kept` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |
| redis · `distinct_kept` | baseline | `84cebb667` | 3 | `9000` | 9000–9000 | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `distinct_kept` | candidate | `093cdde68` | 3 | `10000` | 10000–10000 | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |
| redis · `docs_lost` | baseline | `84cebb667` | 3 | `1000` | 1000–1000 | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `docs_lost` | candidate | `093cdde68` | 3 | `0` | 0–0 | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |
| redis · `dups_kept` | baseline | `84cebb667` | 3 | `0` | 0–0 | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `dups_kept` | candidate | `093cdde68` | 3 | `0` | 0–0 | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |
| redis · `killed` | baseline | `84cebb667` | 3 | `True × 3` | — | Step 2, redis | [r1](results/dedup/r1-base-redis.jsonl) [r2](results/dedup/r2-base-redis.jsonl) [r3](results/dedup/r3-base-redis.jsonl) |
| redis · `killed` | candidate | `093cdde68` | 3 | `True × 3` | — | Step 2, redis | [r1](results/dedup/r1-dedup-redis.jsonl) [r2](results/dedup/r2-dedup-redis.jsonl) [r3](results/dedup/r3-dedup-redis.jsonl) |

## Deviations from the handoff

- Direct SSH closed during connection setup. File transfer and remote execution used IAP. The VM had no attached service account.
- The first editable install stopped at a missing C++ compiler. The second invocation used build-essential. The image and video fixtures used imagededup, CPU torch and torchvision, libgl1 and av. Generated extension files were moved outside the baseline checkout before pytest and benchmarking.
- The two candidates shared a single Git object store on the VM. The four supplied probes retained their original SHA-256 digests.

## Anomalies (observed, not explained)

- [Test log](results/dedup/pytest.log) records the accelerator visibility warning and one input for a MapBatches concurrency limit of two. Ray reports 172 Python worker processes started.
- The worker termination probes record Ray task retries. The healthy control ran without the termination signal.
- Ray logged object store capacity warnings in the repros and worker process counts in the healthy timing logs.

## Not done

- No upstream PR or upstream comment in this round.

## Files

| Path | Purpose | sha256 (substantial collections only) |
| --- | --- | --- |
| `handoff.md` | Verbatim task | [manifest](SHA256SUMS) |
| `scripts/` | Launchers, repros, input digests and aggregation | [manifest](SHA256SUMS) |
| `results/` | Setup logs, shared series log, import paths, tests, invocation order, raw output and JSON lines | [manifest](SHA256SUMS) |
