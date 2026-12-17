#!/usr/bin/env bash
# Fetch the JSPLIB benchmark collection (instance files + instances.json)
# at the commit used for the paper.
set -euo pipefail
DEST="${1:-external/jsplib}"
COMMIT=eea2b60dd7e2f5c907ff7302662c61812eb7efdf
git clone https://github.com/tamy0612/JSPLIB "$DEST"
git -C "$DEST" checkout "$COMMIT"
echo "JSPLIB ready in $DEST"
