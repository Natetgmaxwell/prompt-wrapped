#!/usr/bin/env bash
# One-shot pipeline: logs -> site/index.html
set -euo pipefail
cd "$(dirname "$0")"
python3 normalize.py
python3 automation_filter.py
python3 analyze.py
python3 write_md.py
python3 topics_build.py
python3 data_pack.py
python3 theme_build.py
python3 build/build.py
echo "Done -> site/index.html"
