#!/usr/bin/env bash
# Arrange the gist files into the folder layout the pipeline expects.
# Usage: bash setup.sh [target-dir]   (default: ./wrapped)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-./wrapped}"
mkdir -p "$DEST/build" "$DEST/engine" "$DEST/site"
for f in normalize.py clean.py automation_filter.py analyze.py write_md.py build_meta.py topics_build.py data_pack.py theme_build.py auto_cards.py top_prompts_build.py pattern_cards.example.json titles.example.json themes_source.json; do
  [ -f "$HERE/$f" ] && cp "$HERE/$f" "$DEST/"
done
cp "$HERE/build.py" "$DEST/build/build.py"
cp "$HERE/template.html" "$DEST/build/template.html"
cp "$HERE/engine.js" "$DEST/engine/engine.js"
echo "Setup done in $DEST — next: python3 normalize.py (needs your ~/.hermes + ~/.gbrain logs)"
