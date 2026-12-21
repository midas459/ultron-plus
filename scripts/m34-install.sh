#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m pip install -e .
python -m unittest discover -s tests -v
python -m ultron_plus.plugins list
echo
echo "ULTRON PLUS M34 foundation installed."
echo "Start dashboard with: python -m ultron_plus.m34_server"
echo "Then open: http://127.0.0.1:8765"
