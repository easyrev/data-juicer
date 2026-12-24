# Issue ray-lazy-arrow-column-passthrough — Arrow column types after batched operations — execution record

[Verbatim handoff](handoff.md)

## Branches and commits

| Role | Ref | Commit |
| --- | --- | --- |
| Pure PR | `fix/ray-lazy-arrow-column-passthrough` | `594175b18999005a05c0495744d09126cbefa3ce` |
| Review | `review/ray-lazy-arrow-column-passthrough` | `git log -1 --format=%H -- review/issue-ray-lazy-arrow-column-passthrough/` on this branch |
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

[Hooks](scripts/checks.sh) used the paths in [files.txt](results/arrow/files.txt). [Tests](scripts/test.sh) used `python -m pytest -x -v`. [Benchmarks](scripts/bench.sh) ran with the working directory and `PYTHONPATH` set to the tested checkout. [Run order, arguments and SHAs](results/arrow/order.log). Run `python3 scripts/collect.py arrow` from this directory to recompute the rows.

## Results

Each pair ran baseline then candidate. Each metric uses three independent script invocations per tree. Numeric ranges span those three outputs. Categorical fields show counts. Raw filenames use `r1`, `r2` and `r3`. Each JSON line also appears in the corresponding combined stdout and stderr log.

The four column probes used `object_store_memory=2_200_000_000`. The Lance probe recorded dataset size before calling `create_index`.

| Metric | Build | Tested commit | Runs | Median | Min–max | Handoff criterion | Raw data |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pre-commit | candidate | `594175b18` | 1 | exit 0 | — | Step 2, touched files | [hooks](results/arrow/pre-commit.log) |
| pytest | candidate | `594175b18` | 1 | exit 0, 208 items, 145 subtests, 1 warnings, 28.97 s | — | Step 2, regression suites | [pytest](results/arrow/pytest.log) |
| emb-mapper · `wall_s` | baseline | `84cebb667` | 3 | `2.85` | 2.83–2.86 | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `wall_s` | candidate | `594175b18` | 3 | `0.84` | 0.82–0.84 | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `udf_s` | baseline | `84cebb667` | 3 | `3.71` | 3.69–3.73 | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `udf_s` | candidate | `594175b18` | 3 | `0.05` | 0.04–0.05 | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `peak_worker_heap_mib` | baseline | `84cebb667` | 3 | `184.52` | 184.29–184.57 | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `peak_worker_heap_mib` | candidate | `594175b18` | 3 | `141.17` | 141.12–141.27 | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `in_mib` | baseline | `84cebb667` | 3 | `47.2` | 47.2–47.2 | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `in_mib` | candidate | `594175b18` | 3 | `47.2` | 47.2–47.2 | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `out_mib` | baseline | `84cebb667` | 3 | `94.1` | 94.1–94.1 | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `out_mib` | candidate | `594175b18` | 3 | `47.2` | 47.2–47.2 | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `type_in` | baseline | `84cebb667` | 3 | `fixed_size_list<item: float>[768] × 3` | — | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `type_in` | candidate | `594175b18` | 3 | `fixed_size_list<item: float>[768] × 3` | — | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `type_out` | baseline | `84cebb667` | 3 | `list<item: double> × 3` | — | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `type_out` | candidate | `594175b18` | 3 | `fixed_size_list<item: float>[768] × 3` | — | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-mapper · `rows` | baseline | `84cebb667` | 3 | `16000` | 16000–16000 | Step 2, emb-mapper | [r1](results/arrow/r1-base-emb-mapper.jsonl) [r2](results/arrow/r2-base-emb-mapper.jsonl) [r3](results/arrow/r3-base-emb-mapper.jsonl) |
| emb-mapper · `rows` | candidate | `594175b18` | 3 | `16000` | 16000–16000 | Step 2, emb-mapper | [r1](results/arrow/r1-arrow-emb-mapper.jsonl) [r2](results/arrow/r2-arrow-emb-mapper.jsonl) [r3](results/arrow/r3-arrow-emb-mapper.jsonl) |
| emb-filter · `wall_s` | baseline | `84cebb667` | 3 | `5.55` | 5.49–5.57 | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `wall_s` | candidate | `594175b18` | 3 | `1.0` | 0.98–1.01 | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `udf_s` | baseline | `84cebb667` | 3 | `4.05` | 4.03–4.07 | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `udf_s` | candidate | `594175b18` | 3 | `0.26` | 0.26–0.27 | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `peak_worker_heap_mib` | baseline | `84cebb667` | 3 | `186.43` | 186.39–186.48 | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `peak_worker_heap_mib` | candidate | `594175b18` | 3 | `147.1` | 147.05–147.11 | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `in_mib` | baseline | `84cebb667` | 3 | `47.2` | 47.2–47.2 | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `in_mib` | candidate | `594175b18` | 3 | `47.2` | 47.2–47.2 | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `out_mib` | baseline | `84cebb667` | 3 | `94.2` | 94.2–94.2 | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `out_mib` | candidate | `594175b18` | 3 | `47.3` | 47.3–47.3 | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `type_in` | baseline | `84cebb667` | 3 | `fixed_size_list<item: float>[768] × 3` | — | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `type_in` | candidate | `594175b18` | 3 | `fixed_size_list<item: float>[768] × 3` | — | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `type_out` | baseline | `84cebb667` | 3 | `list<item: double> × 3` | — | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `type_out` | candidate | `594175b18` | 3 | `fixed_size_list<item: float>[768] × 3` | — | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| emb-filter · `rows` | baseline | `84cebb667` | 3 | `16000` | 16000–16000 | Step 2, emb-filter | [r1](results/arrow/r1-base-emb-filter.jsonl) [r2](results/arrow/r2-base-emb-filter.jsonl) [r3](results/arrow/r3-base-emb-filter.jsonl) |
| emb-filter · `rows` | candidate | `594175b18` | 3 | `16000` | 16000–16000 | Step 2, emb-filter | [r1](results/arrow/r1-arrow-emb-filter.jsonl) [r2](results/arrow/r2-arrow-emb-filter.jsonl) [r3](results/arrow/r3-arrow-emb-filter.jsonl) |
| blob-mapper · `wall_s` | baseline | `84cebb667` | 3 | `0.55` | 0.54–0.59 | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `wall_s` | candidate | `594175b18` | 3 | `0.16` | 0.15–0.16 | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `udf_s` | baseline | `84cebb667` | 3 | `0.78` | 0.77–0.82 | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `udf_s` | candidate | `594175b18` | 3 | `0.01` | 0.01–0.01 | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `peak_worker_heap_mib` | baseline | `84cebb667` | 3 | `558.76` | 558.7–558.79 | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `peak_worker_heap_mib` | candidate | `594175b18` | 3 | `141.37` | 141.34–141.51 | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `in_mib` | baseline | `84cebb667` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `in_mib` | candidate | `594175b18` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `out_mib` | baseline | `84cebb667` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `out_mib` | candidate | `594175b18` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `type_in` | baseline | `84cebb667` | 3 | `list<item: binary> × 3` | — | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `type_in` | candidate | `594175b18` | 3 | `list<item: binary> × 3` | — | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `type_out` | baseline | `84cebb667` | 3 | `list<item: binary> × 3` | — | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `type_out` | candidate | `594175b18` | 3 | `list<item: binary> × 3` | — | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-mapper · `rows` | baseline | `84cebb667` | 3 | `768` | 768–768 | Step 2, blob-mapper | [r1](results/arrow/r1-base-blob-mapper.jsonl) [r2](results/arrow/r2-base-blob-mapper.jsonl) [r3](results/arrow/r3-base-blob-mapper.jsonl) |
| blob-mapper · `rows` | candidate | `594175b18` | 3 | `768` | 768–768 | Step 2, blob-mapper | [r1](results/arrow/r1-arrow-blob-mapper.jsonl) [r2](results/arrow/r2-arrow-blob-mapper.jsonl) [r3](results/arrow/r3-arrow-blob-mapper.jsonl) |
| blob-filter · `wall_s` | baseline | `84cebb667` | 3 | `0.84` | 0.82–0.85 | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `wall_s` | candidate | `594175b18` | 3 | `0.44` | 0.44–0.46 | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `udf_s` | baseline | `84cebb667` | 3 | `0.99` | 0.96–0.99 | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `udf_s` | candidate | `594175b18` | 3 | `0.23` | 0.23–0.24 | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `peak_worker_heap_mib` | baseline | `84cebb667` | 3 | `561.15` | 561.09–561.21 | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `peak_worker_heap_mib` | candidate | `594175b18` | 3 | `337.18` | 337.04–337.18 | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `in_mib` | baseline | `84cebb667` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `in_mib` | candidate | `594175b18` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `out_mib` | baseline | `84cebb667` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `out_mib` | candidate | `594175b18` | 3 | `192.0` | 192.0–192.0 | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `type_in` | baseline | `84cebb667` | 3 | `list<item: binary> × 3` | — | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `type_in` | candidate | `594175b18` | 3 | `list<item: binary> × 3` | — | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `type_out` | baseline | `84cebb667` | 3 | `list<item: binary> × 3` | — | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `type_out` | candidate | `594175b18` | 3 | `list<item: binary> × 3` | — | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| blob-filter · `rows` | baseline | `84cebb667` | 3 | `768` | 768–768 | Step 2, blob-filter | [r1](results/arrow/r1-base-blob-filter.jsonl) [r2](results/arrow/r2-base-blob-filter.jsonl) [r3](results/arrow/r3-base-blob-filter.jsonl) |
| blob-filter · `rows` | candidate | `594175b18` | 3 | `768` | 768–768 | Step 2, blob-filter | [r1](results/arrow/r1-arrow-blob-filter.jsonl) [r2](results/arrow/r2-arrow-blob-filter.jsonl) [r3](results/arrow/r3-arrow-blob-filter.jsonl) |
| lance · `emb_type` | baseline | `84cebb667` | 3 | `list<item: double> × 3` | — | Step 2, lance | [r1](results/arrow/r1-base-lance.jsonl) [r2](results/arrow/r2-base-lance.jsonl) [r3](results/arrow/r3-base-lance.jsonl) |
| lance · `emb_type` | candidate | `594175b18` | 3 | `fixed_size_list<item: float>[64] × 3` | — | Step 2, lance | [r1](results/arrow/r1-arrow-lance.jsonl) [r2](results/arrow/r2-arrow-lance.jsonl) [r3](results/arrow/r3-arrow-lance.jsonl) |
| lance · `bytes_mib` | baseline | `84cebb667` | 3 | `1.93` | 1.93–1.93 | Step 2, lance | [r1](results/arrow/r1-base-lance.jsonl) [r2](results/arrow/r2-base-lance.jsonl) [r3](results/arrow/r3-base-lance.jsonl) |
| lance · `bytes_mib` | candidate | `594175b18` | 3 | `0.98` | 0.98–0.98 | Step 2, lance | [r1](results/arrow/r1-arrow-lance.jsonl) [r2](results/arrow/r2-arrow-lance.jsonl) [r3](results/arrow/r3-arrow-lance.jsonl) |
| lance · `index` | baseline | `84cebb667` | 3 | `TypeError: Vector column emb must be FixedSizeListArray 1-dimensional FixedShapeTensorArray, got list<item: double> × 3` | — | Step 2, lance | [r1](results/arrow/r1-base-lance.jsonl) [r2](results/arrow/r2-base-lance.jsonl) [r3](results/arrow/r3-base-lance.jsonl) |
| lance · `index` | candidate | `594175b18` | 3 | `ok × 3` | — | Step 2, lance | [r1](results/arrow/r1-arrow-lance.jsonl) [r2](results/arrow/r2-arrow-lance.jsonl) [r3](results/arrow/r3-arrow-lance.jsonl) |

## Deviations from the handoff

- Direct SSH closed during connection setup. File transfer and remote execution used IAP. The VM had no attached service account.
- The first editable install stopped at a missing C++ compiler. The second invocation used build-essential. The image and video fixtures used imagededup, CPU torch and torchvision, libgl1 and av. Generated extension files were moved outside the baseline checkout before pytest and benchmarking.
- The two candidates shared a single Git object store on the VM. The four supplied probes retained their original SHA-256 digests.

## Anomalies (observed, not explained)

- [Test log](results/arrow/pytest.log) records the Ray accelerator visibility warning.
- Ray logged object store capacity warnings during the column probes. The baseline Lance script returned a JSON record with a TypeError from index creation.

## Not done

- No upstream PR or upstream comment in this round.

## Files

| Path | Purpose | sha256 (substantial collections only) |
| --- | --- | --- |
| `handoff.md` | Verbatim task | [manifest](SHA256SUMS) |
| `scripts/` | Launchers, repros, input digests and aggregation | [manifest](SHA256SUMS) |
| `results/` | Setup logs, shared series log, import paths, tests, invocation order, raw output and JSON lines | [manifest](SHA256SUMS) |
