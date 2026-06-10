#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
echo ""
echo "Loopy installed."
echo ""
echo "  source .venv/bin/activate"
echo "  loopy serve"
echo "  loopy doctor"
echo "  loopy run --demo"
echo ""
echo "Or: ./scripts/loopy.sh serve"
