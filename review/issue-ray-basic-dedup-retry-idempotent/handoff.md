Act as the implementation sub-agent for this task.

Question: Can you run the complete 3-pair baseline-vs-candidate verification and benchmark suite on an ephemeral GCP Linux VM (`e2-standard-16`) for the two finalized pure commits (`093cdde6866f5b48bc86e640cb1079d1f77aaf85` and `594175b18999005a05c0495744d09126cbefa3ce` against `upstream/main` `84cebb667bbdf770efe56dece268ee2f2c2b1c14`), rebuild both `$issue-branches` review branches with raw evidence, publish/update `origin`, clean up superseded branches, and destroy the GCP VM?

First, read `/Users/salamanca/.agents/skills/issue-branches/SKILL.md` and follow every rule in it strictly.

Local Git State & Inputs:
- Main repo: `/Users/salamanca/workspace/personal/data-juicer` (`upstream/main` = `84cebb667bbdf770efe56dece268ee2f2c2b1c14`).
- Pure branch 1 (already finalized, do NOT alter code unless a test fails — if any test fails, stop and report):
  - Worktree: `/Users/salamanca/.t3/worktrees/data-juicer/t3-7f980036-45e1c9f65b8302df`
  - Branch: `fix/ray-basic-dedup-retry-idempotent` @ `093cdde6866f5b48bc86e640cb1079d1f77aaf85`
  - Paired review branch to rebuild: `review/ray-basic-dedup-retry-idempotent` (review dir: `review/issue-ray-basic-dedup-retry-idempotent/`)
- Pure branch 2 (already finalized, do NOT alter code unless a test fails — if any test fails, stop and report):
  - Worktree: `/Users/salamanca/.t3/worktrees/data-juicer/t3-a43f0ce7-6620d48fccbdabc4`
  - Branch: `fix/ray-lazy-arrow-column-passthrough` @ `594175b18999005a05c0495744d09126cbefa3ce`
  - Paired review branch to rebuild: `review/ray-lazy-arrow-column-passthrough` (review dir: `review/issue-ray-lazy-arrow-column-passthrough/`)
- Unmodified repro scripts (run UNMODIFIED on GCP Linux so `object_store_memory=2_200_000_000` works natively without macOS 2GB limits):
  `/Users/salamanca/.t3/userdata/providers/antigravity/ac0a3dfd6dddb20962cecff6ee5fe65e19d3923be20e52c5ab52ff877f7e4c32/antigravity-acp/brain/2f80660d-0ab8-47aa-a106-d227b3c786ad/scratch/dj-pr-repros/dj-pr-repros`

Execution Steps & Traps to Avoid:
1. **GCP VM Lifecycle**:
   - Create an ephemeral VM `dj-vm-bench` (`gcloud compute instances create dj-vm-bench --zone=us-central1-a --machine-type=e2-standard-16 --boot-disk-size=100GB --boot-disk-type=pd-ssd --image-family=ubuntu-2404-lts-amd64 --image-project=ubuntu-os-cloud`). Do NOT touch existing stopped VMs (`rlinf-vm-3`, `vla-eval-l4-coord`).
   - Note: `gcloud compute scp` does NOT accept `--ssh-flag`; when streaming tar archives from macOS, set `COPYFILE_DISABLE=1` (and delete `._*` on Linux) so macOS resource-fork files do not break `build-op-doc`.
   - Set up Python 3.11 via `uv venv ~/dj-venv`, install Data-Juicer dependencies + `"ray[default]==2.52.0" "pyarrow==22.0.0" "pandas<3" pytest bitarray pylance scipy redis pre-commit`, then `uv pip uninstall py-data-juicer` so `cd <tree> && PYTHONPATH=<tree>` deterministically imports the tested tree (`~/dj-base` @ `84cebb667`, `~/dj-dedup` @ `093cdde68`, `~/dj-arrow` @ `594175b18`).
   - Always delete `dj-vm-bench` (`gcloud compute instances delete dj-vm-bench --zone=us-central1-a --quiet`) before finishing (even if stopping on an error) and verify `gcloud compute disks list` returns 0 items.

2. **Tests, Pre-Commit, and 3 Alternating Paired Runs on `dj-vm-bench`**:
   - Run `pre-commit` on touched files and full relevant `pytest` suites on `dj-vm-bench` for both `093cdde68` (`test_ray_basic_deduplicator.py`, `test_ray_document_deduplicator.py`, `test_ray_image_deduplicator.py`, `test_ray_video_deduplicator.py`) and `594175b18` (`test_base_op.py`, `test_python_file_mapper.py`, `test_python_lambda_mapper.py`, `test_ray_dataset.py`, `test_mapper_fusion.py`, `test_drop_text_contract.py`), capturing raw `.log` files.
   - Run **3 alternating paired runs** (`84cebb667` then candidate, repeated 3 times) on `dj-vm-bench` and copy all raw `.jsonl` / `.log` outputs + `environment.txt` back:
     - For `dedup` (`84cebb667` vs `093cdde68`): `1_dedup_worker_kill.py kill` (plus `healthy` control) and `1_dedup_healthy_wall.py` (plus live `redis-server` worker-kill check if helpful).
     - For `arrow` (`84cebb667` vs `594175b18`): `3_untouched_columns.py emb mapper`, `3_untouched_columns.py emb filter`, `3_untouched_columns.py blob mapper`, `3_untouched_columns.py blob filter`, and `3_lance_vector_index.py`.

3. **Rebuild `$issue-branches` Review Branches & Run Checks**:
   - In each worktree, rebuild `review/ray-basic-dedup-retry-idempotent` (on top of `093cdde68`) and `review/ray-lazy-arrow-column-passthrough` (on top of `594175b18`) so each review branch is the exact pure commit + 1 commit touching ONLY `review/issue-<slug>/` (`handoff.md` recording the round's handoff verbatim, `README.md` from `assets/README.template.md` stating current-round facts/medians/min-max ranges ONLY with zero evaluative words like `pass`/`fail`/`significant`/`roughly flat`/`as expected`, `results/...`, and `scripts/...`).
   - Do NOT put any `#<n>`, `GH-<n>`, GitHub URLs, or `@<login>` in any commit message.
   - Run `check_separation.sh` on both pairs and `check_commit_refs.sh upstream/main ...` across all 4 branches.

4. **Authorized `origin` Publication & Branch Cleanup** (explicitly authorized by the user in this conversation; NEVER push to `upstream` and NEVER open/comment on upstream PRs):
   - Push `fix/ray-lazy-arrow-column-passthrough` and `review/ray-lazy-arrow-column-passthrough` to `origin`.
   - Force-push (`--force-with-lease`) `fix/ray-basic-dedup-retry-idempotent` and `review/ray-basic-dedup-retry-idempotent` to `origin`.
   - Verify via `gh pr list --repo datajuicer/data-juicer --author easyrev --state open` that none of the obsolete branch names has an open PR, then delete obsolete remote branches `perf/1031-ray-lazy-arrow-column-passthrough` and `review/1031-ray-lazy-arrow-column-passthrough` on `origin`, and delete obsolete local branches `perf/1031-ray-lazy-arrow-column-passthrough`, `review/1031-ray-lazy-arrow-column-passthrough`, `perf/ray-lazy-arrow-column-passthrough`, `t3/pr-1-retry-safe-idempotent-claims-in`, `t3/pr-3-ray-lazybatch-zero-copy-arrow`.
   - Compare `git ls-remote origin` with local SHAs for all 4 published branches and run `check_separation.sh` on the `origin/...` remote refs.

Done when:
1. `dj-vm-bench` and its boot disk are deleted (`gcloud compute disks list` shows 0 disks).
2. All 4 target branches (`fix/ray-basic-dedup-retry-idempotent`, `review/ray-basic-dedup-retry-idempotent`, `fix/ray-lazy-arrow-column-passthrough`, `review/ray-lazy-arrow-column-passthrough`) are published to `origin`, match local SHAs, and pass both `check_separation.sh` (local & `origin`) and `check_commit_refs.sh`.
3. Obsolete `1031` / `perf/ray-lazy-*` / `t3/pr-*` helper branches are cleaned up without touching any open PR branch.
4. Your summary includes the `$issue-branches` Final Report and the complete 3-pair median + min–max benchmark comparison tables for both PRs ready to hand to the PR-body writer.