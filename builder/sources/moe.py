#!/usr/bin/env uv run
# /// script
# dependencies = ["pandas"]
# ///
#
# moe
#

import re
import pandas as pd
# import csv
from pathlib import Path
from ..config import RAWDATA_DIR, LEXICON_DIR, TMP_DIR
from ..spiders.moe_spider import run_spider
from ..lib.util import track_progress, list_unique, trim, track_print
from ..processors.bpmf import bpmf_to_pinyin

MOE_SRC_DIR = RAWDATA_DIR / "moe"

ZHUYIN_PRONOUNCE_PATTERN = r"[（\(][變|一|ㄧ|二|三|四|五|六|語音|讀音|又音|\d]+[）\)]|<br>"
SPACE_PATTERN = r"[\u3000|\s|，|；]+"

TYPO_MAPPING = {
    "一": "ㄧ",
}

TYPO_MAPPING_CACHE = '|'.join(map(re.escape, TYPO_MAPPING.keys()))


def pull():
    print("🤝 Checking moe version...")
    run_spider(MOE_SRC_DIR)

def update():
    process_idioms()
    process_revised()
    process_concised()

    print("✅ MOE dictionaries updated successfully.")

def extract_version(filepath: Path, prefix: str, ext: str) -> str:
    """
    Extracts version string from filenames like 'dict_revised_20230629.xlsx'.
    """
    match = re.search(rf"{prefix}_(.*)\.{ext}$", filepath.name)
    return match.group(1) if match else "unknown"


def update_lexicon_version(txt_filename: str, version: str):
    """
    Replaces the version header in text files safely without shell sed.
    """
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


def process_revised():
    """Converts the revised dictionary (.xlsx)."""
    matches = sorted(MOE_SRC_DIR.glob("dict_revised_*.xlsx"))
    if not matches:
        print("⚠️ No dict_revised_*.xlsx found.")
        return

    excel_file = matches[-1]
    version = extract_version(excel_file, "dict_revised", "xlsx")
    print(f"📖 Processing MOE Revised version: {version}...")

    # Update version header
    update_lexicon_version("moe-revised.csv.txt", version)

    # Read excel file and select specific columns: 字詞名, 注音一式
    df = pd.read_excel(excel_file, engine="openpyxl")
    filtered_df = df[["字詞名", "注音一式"]]

    # Save to intermediate CSV for moe2csv processing
    tmp_csv = TMP_DIR / "tmp_revised.csv"
    filtered_df.to_csv(tmp_csv, index=False, encoding="utf-8")

    convert_to_lexicon_csv(tmp_csv, output_path=LEXICON_DIR / "moe-revised.csv")

    if tmp_csv.exists():
        tmp_csv.unlink()


def process_idioms():
    """
    Converts the idioms dictionary (.xlsx or .xls).
    Handles both modern .xlsx via openpyxl and legacy .xls via xlrd/pandas.
    """
    xlsx_matches = sorted(MOE_SRC_DIR.glob("dict_idioms_*.xlsx"))
    xls_matches = sorted(MOE_SRC_DIR.glob("dict_idioms_*.xls"))

    if xlsx_matches:
        excel_file = xlsx_matches[-1]
        version = extract_version(excel_file, "dict_idioms", "xlsx")
        engine = "openpyxl"
    elif xls_matches:
        excel_file = xls_matches[-1]
        version = extract_version(excel_file, "dict_idioms", "xls")
        engine = "xlrd"
    else:
        print("⚠️ No dict_idioms Excel file found.")
        return

    print(f"📖 Processing MOE Idioms version: {version}...")
    update_lexicon_version("moe-idioms.csv.txt", version)

    # Read excel file and select columns: 成語, 注音
    df = pd.read_excel(excel_file, engine=engine)
    filtered_df = df[["成語", "注音"]]

    tmp_csv = TMP_DIR / "tmp_idioms.csv"
    filtered_df.to_csv(tmp_csv, index=False, encoding="utf-8")

    convert_to_lexicon_csv(tmp_csv, output_path=LEXICON_DIR / "moe-idioms.csv")

    if tmp_csv.exists():
        tmp_csv.unlink()


def process_concised():
    """Converts concise dictionary from .xlsx or raw .csv files."""
    xlsx_matches = sorted(MOE_SRC_DIR.glob("dict_concised_*.xlsx"))
    csv_matches = sorted(MOE_SRC_DIR.glob("dict_concised_*.csv"))

    if xlsx_matches:
        source_file = xlsx_matches[-1]
        version = extract_version(source_file, "dict_concised", "xlsx")
        df = pd.read_excel(source_file, engine="openpyxl")
    elif csv_matches:
        source_file = csv_matches[-1]
        version = extract_version(source_file, "dict_concised", "csv")
        df = pd.read_csv(source_file)
    else:
        print("⚠️ No dict_concised file found.")
        return

    print(f"📖 Processing MOE Concised version: {version}...")

    update_lexicon_version("moe-concised.csv.txt", version)

    # Select target columns
    filtered_df = df[["字詞名", "注音一式"]]

    tmp_csv = TMP_DIR / "tmp_concised.csv"
    filtered_df.to_csv(tmp_csv, index=False, encoding="utf-8")

    convert_to_lexicon_csv(tmp_csv, output_path=LEXICON_DIR / "moe-concised.csv")

    if tmp_csv.exists():
        tmp_csv.unlink()

def convert_to_lexicon_csv(input_path, output_path):
    contents = ""

    df = pd.read_csv(input_path, names=['phrase', 'bpmf'], header=0, dtype={"phrase": str, "bpmf": str}).fillna("")
    for (index, (phrase, bpmf)) in track_progress(df.iterrows(), desc="Processing lexicon bpmf", total=len(df)):
        if len(phrase) < 2 or ".gif" in phrase or ".png" in phrase or phrase.startswith("_x"):
            continue

        shortcuts = []

        try:
            # format fixes
            zhuyin = moe_fixes(bpmf, phrase)
            if zhuyin:
                zhuyin = re.sub(SPACE_PATTERN, " ", zhuyin)
                zhuyin = re.split(ZHUYIN_PRONOUNCE_PATTERN, zhuyin)
                zhuyin = list_unique(zhuyin)
                for item in zhuyin:
                    pinyin = re.split(" ", trim(item))
                    pinyin = " ".join([bpmf_to_pinyin(item) for item in pinyin])
                    shortcuts.append(pinyin)
        except Exception as e:
            track_print(f"Error occurred: {e}")
            track_print(f"  ->: {phrase} => {bpmf}")
            shortcuts = []

        shortcuts = list_unique(shortcuts)
        if shortcuts:
            for shortcut in shortcuts:
                contents += f"{phrase}\t0\t{shortcut}\n"
        else:
            contents += f"{phrase}\t0\n"

    Path(output_path).write_text(contents, encoding="utf-8")

def replace_all(match):
    return TYPO_MAPPING[match.group(0)]

# phrase only use for debug
def moe_fixes(bpmf: str, phrase: str) -> str:
    global TYPO_MAPPING_CACHE

    if not bpmf:
        track_print(f"[moe-fix] missing bpmf: {phrase} {bpmf}")
        return ""

    # result = re.sub('|'.join(map(re.escape, _INCORRECT_CHARACTER_MAPPING.keys())), lambda m: _INCORRECT_CHARACTER_MAPPING[m.group()], bpmf)
    try:
        result = re.sub(TYPO_MAPPING_CACHE, replace_all, bpmf)
        if result != bpmf:
            track_print(f"[moe-fix] {phrase} {bpmf} => {result}")
            return result
        else:
            return bpmf
    except Exception as e:
        track_print(f"Error occurred: {e}")
        track_print(f" from: {phrase} {bpmf}")
        return ""

