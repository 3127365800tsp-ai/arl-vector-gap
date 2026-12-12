#!/usr/bin/env bash
# Reproduce the finding from scratch.
#
# Fetches the exact file the finding was made against (pinned commit, not
# "latest"), runs the checker, and prints the coverage numbers. Nothing is
# cached and nothing is trusted from this repository.
#
# Requires: bash, curl, python3 (3.7+).

set -euo pipefail

COMMIT="fa603c37b635c8838e7178292c7f74ea848cb70b"
URL="https://raw.githubusercontent.com/armanalabsai/arlcoin.io/${COMMIT}/spec/arl-evidence/v0.2.0/vectors.json"
OUT="vectors.json"

if [ ! -f "$OUT" ]; then
  echo "fetching pinned vectors.json ..."
  curl -fsSL "$URL" -o "$OUT"
fi

echo "file: $OUT"
echo "bytes: $(wc -c < "$OUT" | tr -d ' ')"
echo "sha256: $(python3 -c "import hashlib,sys;print(hashlib.sha256(open('$OUT','rb').read()).hexdigest())")"
echo
echo "commit examined: $COMMIT"
echo "expected byte count: 85098"
echo
echo "--- running the checker ---"
python3 arl_vector_gap.py "$OUT"

echo
echo "If your numbers differ from FINDING-arl-evidence-2.md, open an issue"
echo "with the output. That difference is the interesting part."
