#!/usr/bin/env uv run
#
# config
#

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
BIN_DIR = BASE_DIR / "bin"
OUTPUT_DIR = BASE_DIR / "output"
QUEUE_DIR = OUTPUT_DIR / "queue"
DIST_DIR = OUTPUT_DIR / "dist"
RAWDATA_DIR = BASE_DIR / "rawdata"
TABLE_DIR = BASE_DIR / "table"
LEXICON_DIR = BASE_DIR / "lexicon"
TMP_DIR = BASE_DIR / "tmp"

# Ensure runtime directories exist
for path in [QUEUE_DIR / "table", QUEUE_DIR / "lexicon", TMP_DIR, DIST_DIR]:
    path.mkdir(parents=True, exist_ok=True)