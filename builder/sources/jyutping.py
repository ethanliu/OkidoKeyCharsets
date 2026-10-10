#!/usr/bin/env uv run
#
# jyutping
# https://github.com/rime/rime-cantonese
#

import glob
import shutil
import os
import re
import pandas as pd
from pathlib import Path
from ..config import RAWDATA_DIR, TABLE_DIR, QUEUE_DIR, LEXICON_DIR, TMP_DIR
from ..lib.util import run_git_pull
from ..processors.rime2cin import yaml2cin

def pull():
    print("🤝 Upstream pull for jyutping...")
    response = run_git_pull("rime-cantonese")
    print(response)

    if response != "Already up to date.":
        print("🧹 Clearing jyutping generated files...")
        (QUEUE_DIR / "table" / "jyut6ping3.cin.db").unlink()
        (QUEUE_DIR / "table" / "jyut6ping3-toneless.cin.db").unlink()
        (QUEUE_DIR / "lexicon" / "jyutping.csv.db").unlink()

def update():
    print("⚙️ Updating jyutping...")

	# @echo "Patching jyutping..."
	# @$(BIN_DIR)/jyutping-rime.py -i $(RAWDATA_DIR)/rime-cantonese/jyut6ping3.chars.dict.yaml -o $(TABLE_DIR)/jyut6ping3.cin -t tone --header $(MISC_DIR)/jyut6ping3-header.cin
	# @$(BIN_DIR)/jyutping-rime.py -i $(RAWDATA_DIR)/rime-cantonese/jyut6ping3.chars.dict.yaml -o $(TABLE_DIR)/jyut6ping3-toneless.cin -t toneless --header $(MISC_DIR)/jyut6ping3-toneless-header.cin
	# @echo "Patching jyutping phrase..."
	# @$(BIN_DIR)/jyutping-rime.py -i $(RAWDATA_DIR)/rime-cantonese/jyut6ping3.words.dict.yaml -o $(LEXICON_DIR)/jyutping.csv -t phrase --header $(LEXICON_DIR)/jyutping.csv.txt

    patch_regular()
    patch_toneless()
    patch_phrase()

    print("✅ jyutping updated successfully.")

def patch_regular():
    source_path = str(RAWDATA_DIR / "rime-cantonese" / "jyut6ping3.chars.dict.yaml")
    dest_path = str(TABLE_DIR / "jyut6ping3.cin")
    header_path = str(RAWDATA_DIR / "misc" / "jyut6ping3-header.cin")

    if os.path.exists(dest_path):
        print("File exists and alreadly up to date")
        return

    yaml2cin(source_path, dest_path, header_path)

def patch_toneless():
    source_path = str(RAWDATA_DIR / "rime-cantonese" / "jyut6ping3.chars.dict.yaml")
    dest_path = str(TABLE_DIR / "jyut6ping3-toneless.cin")
    header_path = str(RAWDATA_DIR / "misc" / "jyut6ping3-toneless-header.cin")

    if os.path.exists(dest_path):
        print("File exists and alreadly up to date")
        return

    yaml2cin(source_path, dest_path, header_path)

def patch_phrase():
    source_path = str(RAWDATA_DIR / "rime-cantonese" / "jyut6ping3.words.dict.yaml")
    tmp_path = str(TMP_DIR / "tmp.jyutping.csv")
    dest_path = str(LEXICON_DIR / "jyutping.csv")

    if os.path.exists(dest_path):
        print("File exists and alreadly up to date")
        return

    version = yaml2cin(source_path, tmp_path)

    print(f"📖 Processing version: {version}...")

    df = pd.read_csv(tmp_path, delimiter="\t", header=None)

    cols = list(df.columns)
    cols[0], cols[1] = cols[1], cols[0]
    df = df[cols]

    df.insert(loc=1, value=0, column='weight')
    df.to_csv(dest_path, index=False, header=False)

    update_lexicon_version("jyutping.csv.txt", version)

    if os.path.exists(tmp_path):
        Path(tmp_path).unlink()

def update_lexicon_version(txt_filename: str, version: str):
    target_path = LEXICON_DIR / txt_filename
    if target_path.exists():
        content = target_path.read_text(encoding="utf-8")
        updated = re.sub(
            r"^本詞庫來源版本：.*",
            f"本詞庫來源版本：{version}",
            content,
            flags=re.MULTILINE
        )
        target_path.write_text(updated, encoding="utf-8")
