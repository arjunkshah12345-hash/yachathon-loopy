#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
echo ""
echo "Circular installed."
echo ""
echo "  source .venv/bin/activate"
echo "  circular serve"
echo "  circular doctor"
echo "  circular run --demo"
echo ""
echo "Or: ./scripts/circular.sh serve"
