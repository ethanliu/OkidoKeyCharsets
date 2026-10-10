#!/usr/bin/env uv run
#
# McBopomofo
# https://github.com/openvanilla/McBopomofo
#

import glob
import shutil
import csv
import re
from pathlib import Path
from ..config import RAWDATA_DIR, TABLE_DIR, QUEUE_DIR, LEXICON_DIR, TMP_DIR
from ..lib.util import run_git_pull, chunks, trim, track_progress, track_print, whitespace
from ..processors.bpmf import bpmf_to_pinyin

BPMF_MAPPING = {}

def pull():
    print("🤝 Upstream pull for McBopomofo...")
    response = run_git_pull("McBopomofo")
    print(response)

    if response != "Already up to date.":
        print("🧹 Clearing McBopomofo generated files...")
        (QUEUE_DIR / "lexicon" / "mcbopomofo.csv.db").unlink()

def update():
    print("⚙️ Updating McBopomofo...")

	# @$(BIN_DIR)/mcbpmf2csv.py -i $(RAWDATA_DIR)/McBopomofo/Source -o $(LEXICON_DIR)/mcbopomofo.csv

    bpmf_data_path = (RAWDATA_DIR / "McBopomofo" / "Source" / "Data")
    bpmf_base_path = (bpmf_data_path / "BPMFBase.txt")
    bpmf_mapping_path = (bpmf_data_path / "BPMFMappings.txt")
    phrase_path = (bpmf_data_path / "phrase.occ")

    dest_path = (TMP_DIR / "mcbopomofo.csv")

    prepare_base_mapping(bpmf_base_path)
    prepare_mapping(bpmf_mapping_path)
    patch(phrase_path, dest_path)
    update_version()

    print("✅ McBopomofo updated successfully.")


def prepare_base_mapping(input_path):
    global BPMF_MAPPING

    _mapping = {}
    delimiter = " "

    with open(input_path) as fp:
        first_line = fp.readline()
        fp.seek(0)

        if "\t" in first_line:
            delimiter = "\t"

        reader = csv.reader(fp, delimiter = delimiter)
        for chunk in chunks(reader):
            for row in track_progress(chunk):
                phrase = trim(row[0] or '')
                # bpmf = " ".join(row[1])
                pinyin = trim(row[2])
                tone = pinyin[-1]
                if not tone in "12345":
                    pinyin = f"{pinyin}1"

                if not phrase or not pinyin:
                    track_print(f"[mcbpmf] mismatch {phrase} {pinyin}")
                    continue

                # simply overwrite since it will be removed later
                _mapping[phrase] = pinyin

    BPMF_MAPPING = BPMF_MAPPING | _mapping

def prepare_mapping(input_path):
    global BPMF_MAPPING

    _mapping = {}
    delimiter = " "

    with open(input_path) as fp:
        first_line = fp.readline()
        fp.seek(0)

        if "\t" in first_line:
            delimiter = "\t"

        reader = csv.reader(fp, delimiter = delimiter)
        for chunk in chunks(reader):
            for row in track_progress(chunk):
                phrase = trim(row[0] or '')
                bpmf = " ".join(row[1:])
                if not phrase or not bpmf:
                    continue

                pinyin = ""
                try:
                    pinyin = re.split(" ", trim(bpmf))
                    pinyin = " ".join([bpmf_to_pinyin(item) for item in pinyin])
                except Exception as e:
                    pinyin = ""

				# keep the latest phrase/bpmf pair, not good idea but no rules for that
                # print(f"{phrase} => {bpmf} {pinyin}")
                _mapping[phrase] = pinyin

    BPMF_MAPPING = BPMF_MAPPING | _mapping


def patch(input_path, output_path):
    global BPMF_MAPPING

    contents = ""
    delimiter = " "

    with open(input_path) as fp:
        first_line = fp.readline()
        fp.seek(0)

        if "\t" in first_line:
            delimiter = "\t"

        reader = csv.reader(fp, delimiter = delimiter)
        for chunk in chunks(reader):
            for row in track_progress(chunk):
                phrase = whitespace(row[0] or '')
                if not phrase:
                    continue

                weight = (row[1:2] or ('0', ''))[0]
                phrase_pinyin = BPMF_MAPPING.get(phrase) or None

                if phrase_pinyin == phrase or phrase_pinyin == None:
                    phrase_pinyin = ''

                contents += f"{phrase}\t{weight}\t{phrase_pinyin}\n"
                # for quick exam
                # exam(phrase, phrase_pinyin)

    Path(output_path).write_text(contents, encoding="utf-8")

def update_version():
    info_path = RAWDATA_DIR / "McBopomofo" / "Source" / "McBopomofo-Info.plist"
    meta_path = LEXICON_DIR / "mcbopomofo.csv.txt"
    contents = info_path.read_text()

    pattern = r"CFBundleShortVersionString</key>[\n\s]+<string>(.*)</string>"
    result = re.findall(pattern, contents, re.MULTILINE)
    version = result[0] or None

    if version:
        print(f"Patching version: {version}")

        contents = meta_path.read_text()
        contents = re.sub(r'本詞庫來源版本：(.*)\n', f"本詞庫來源版本：{version}\n", contents)
        meta_path.write_text(contents, encoding="utf-8")
