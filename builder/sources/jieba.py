#!/usr/bin/env uv run
#
# jeiba
# https://github.com/fxsjy/jieba
#

import csv
import os
from pypinyin import lazy_pinyin, Style
from pathlib import Path
from ..config import RAWDATA_DIR, LEXICON_DIR, QUEUE_DIR
from ..lib.util import run_git_pull, chunks, whitespace, track_progress
from ..processors.rime2cin import yaml2cin

def pull():
    print("🤝 Upstream pull for jieba...")
    response = run_git_pull("jieba")
    print(response)

    if response != "Already up to date.":
        (LEXICON_DIR / "jeiba.csv").unlink()
        (QUEUE_DIR / "lexicon" / "jeiba.csv.db").unlink()

def update():
    print("⚙️ Updating jieba...")

	# @echo "Patching jieba..."
	# @$(BIN_DIR)/jieba2csv.py -i $(RAWDATA_DIR)/jieba/jieba/dict.txt -o ${LEXICON_DIR}/jieba.csv

    source_path = str(RAWDATA_DIR / "jieba" / "jieba" / "dict.txt")
    dest_path = str(LEXICON_DIR / "jieba.csv")

    if os.path.exists(dest_path):
        print("File exists and alreadly up to date")
        return

    patch_jieba(source_path, dest_path)

    print("✅ jieba updated successfully.")


def patch_jieba(input_path: str, output_path: str):
    contents = ""
    with open(input_path) as fp:
        reader = csv.reader(fp, delimiter = ' ')
        for chunk in chunks(reader):
            for row in track_progress(chunk):
                phrase = whitespace(row[0] or '')
                weight = row[1] or 0
                pinyin = get_pinyin(phrase)

                if pinyin == phrase or pinyin == None:
                    pinyin = ''

                contents += f"{phrase}\t{weight}\t{pinyin}\n"

    Path(output_path).write_text(contents, encoding="utf-8")

def get_pinyin(phrase: str):
    result = " ".join(lazy_pinyin(phrase, strict=False, errors='default', style=Style.TONE3, neutral_tone_with_five=True))
    return result