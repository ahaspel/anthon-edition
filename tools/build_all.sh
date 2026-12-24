#!/bin/bash
# Build the Anthon from its supplied pages: import them, detect every article,
# then assemble and export the corpus.  Run from the repository root:
#   nohup bash tools/build_all.sh > build_NAME.log 2>&1 &
set -euo pipefail

# UTF-8 for every Python step's output: the log is a file, which Windows opens
# as cp1252.
export PYTHONIOENCODING=utf-8

START=$(date +%s)
elapsed() { local s=$(( $(date +%s) - START )); printf "%d:%02d" $((s / 60)) $((s % 60)); }

echo "=== Anthon build started $(date '+%Y-%m-%d %H:%M:%S')"
uv run --no-sync python -m wikikit.db.check_connection
uv run --no-sync wikikit init-db

echo "=== Clearing built articles [$(elapsed)]"
uv run --no-sync python -m wikikit.db.truncate_all --keep-source-pages

echo "=== Importing pages [$(elapsed)]"
uv run --no-sync python -m wikikit.pipeline.import_wikisource_pages --volume 1 --overwrite

uv run --no-sync python tools/build_hyphen_map.py

echo "=== Detecting articles [$(elapsed)]"
uv run --no-sync wikikit detect-boundaries 1

uv run --no-sync python tools/page_maps.py

echo "=== Assembling + exporting [$(elapsed)]"
uv run --no-sync wikikit corpus-export

echo "=== Post-export: math, cross-references, render [$(elapsed)]"
uv run --no-sync python -m wikikit.pipeline.post_export

echo "=== Anthon build finished [$(elapsed)] $(date '+%Y-%m-%d %H:%M:%S')"
