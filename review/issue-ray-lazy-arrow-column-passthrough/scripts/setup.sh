set -euo pipefail
cd "$HOME"
sha256sum -c scripts.sha256
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv venv --python 3.11 ~/dj-venv
source ~/dj-venv/bin/activate
git init dj-base
cd dj-base
git fetch --depth=1 https://github.com/datajuicer/data-juicer.git 84cebb667bbdf770efe56dece268ee2f2c2b1c14
git checkout --detach FETCH_HEAD
git fetch ../changes.bundle 'refs/heads/fix/*:refs/heads/fix/*'
git worktree add --detach ../dj-dedup 093cdde6866f5b48bc86e640cb1079d1f77aaf85
git worktree add --detach ../dj-arrow 594175b18999005a05c0495744d09126cbefa3ce
uv pip install -e . "ray[default]==2.52.0" "pyarrow==22.0.0" "pandas<3" pytest bitarray pylance scipy redis pre-commit av==13.1.0
uv pip uninstall py-data-juicer
