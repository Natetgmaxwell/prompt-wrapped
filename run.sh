#!/usr/bin/env bash
# Prompt Wrapped — one command: your agent logs -> a Wrapped-style year in review.
#   curl -fsSL https://wrapped.nateterrence.net/run.sh | bash
# Env: PROMPT_WRAPPED_DIR (default ~/prompt-wrapped), WRAPPED_STATE_DB, WRAPPED_CORPUS
set -euo pipefail
DEST="${PROMPT_WRAPPED_DIR:-$HOME/prompt-wrapped}"
SRC="$DEST/src"; WORK="$DEST/work"

if ! command -v python3 >/dev/null 2>&1; then echo "python3 is required"; exit 1; fi

echo "== Prompt Wrapped: fetching the pipeline into $DEST"
mkdir -p "$SRC"
if [ -d "$SRC/.git" ]; then git -C "$SRC" pull -q --ff-only 2>/dev/null || true
else curl -fsSL https://codeload.github.com/Natetgmaxwell/prompt-wrapped/tar.gz/refs/heads/main | tar -xz -C "$SRC" --strip-components=1
fi

if [ ! -f "${WRAPPED_STATE_DB:-$HOME/.hermes/state.db}" ] && [ ! -d "${WRAPPED_CORPUS:-$HOME/.gbrain/session-corpus}" ]; then
  echo "No Hermes state.db and no gbrain session-corpus found."
  echo "Set WRAPPED_STATE_DB=/path/to/state.db and/or WRAPPED_CORPUS=/path/to/transcripts,"
  echo "or give AGENT.md to your agent (https://wrapped.nateterrence.net/AGENT.md) to adapt the input."
  exit 1
fi

bash "$SRC/setup.sh" "$WORK" >/dev/null
cd "$WORK"
echo "== normalising logs"
python3 normalize.py >/dev/null
echo "== pruning automated turns"
python3 automation_filter.py >/dev/null
echo "== analysing"
python3 analyze.py >/dev/null
python3 write_md.py >/dev/null 2>&1 || true
python3 topics_build.py >/dev/null
if [ -f auto_cards.py ]; then python3 auto_cards.py >/dev/null 2>&1 || true; fi
python3 data_pack.py >/dev/null 2>&1 | tail -2
python3 theme_build.py >/dev/null 2>&1 | tail -1
python3 build/build.py
echo
echo "Done. Open: $WORK/site/index.html"
echo "Tell your agent to read $WORK/../AGENT.md if you want it to polish the copy to your numbers."
