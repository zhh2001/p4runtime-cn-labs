#!/usr/bin/env bash

set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
venv_dir="$repo_root/.venv-p4net"

if [[ ! -x "$venv_dir/bin/python" ]]; then
  python3 -m venv "$venv_dir"
fi

"$venv_dir/bin/python" -m pip \
  --disable-pip-version-check \
  install -r "$repo_root/requirements-p4net.txt"

"$venv_dir/bin/python" -c 'from importlib.metadata import version; print("p4net", version("p4net"))'
