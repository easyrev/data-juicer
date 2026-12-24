set -euo pipefail
sudo DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=120 install -y -qq build-essential
export PATH="$HOME/.local/bin:$PATH"
source ~/dj-venv/bin/activate
cd ~/dj-base
uv pip install -e . "ray[default]==2.52.0" "pyarrow==22.0.0" "pandas<3" pytest bitarray pylance scipy redis pre-commit av==13.1.0
uv pip uninstall py-data-juicer
uv pip install torch==2.8.0 torchvision==0.23.0 --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match --default-index https://pypi.org/simple --constraint <(printf 'torch==2.8.0+cpu\ntorchvision==0.23.0+cpu\n')
uv pip install imagededup
uv pip check
python -c "import av, imagededup.methods, redis, lance, ray, pandas, pyarrow; print(ray.__version__, pyarrow.__version__, pandas.__version__)"
