#!/usr/bin/env bash
# Loopy one-line installer — https://loopy.yachts
set -euo pipefail

REPO="${LOOPY_REPO:-https://github.com/arjunkshah/loopy.git}"
DIR="${LOOPY_DIR:-loopy}"

echo "→ Cloning Loopy…"
git clone --depth 1 "$REPO" "$DIR"
cd "$DIR"

echo "→ Bootstrapping…"
./bootstrap.sh

echo ""
echo "✓ Loopy installed in $(pwd)"
echo ""
echo "  source .venv/bin/activate"
echo "  loopy serve          # → http://127.0.0.1:8787"
echo "  loopy run --demo     # try without API keys"
echo "  loopy doctor         # verify setup (43 agents, Composio, keys)"
echo ""
