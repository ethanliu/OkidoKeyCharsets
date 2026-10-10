#!/usr/bin/env uv run
#
# cedict
# https://www.mdbg.net/chinese/dictionary?page=cc-cedict
#

import re
import os
from tqdm import tqdm
from ..config import RAWDATA_DIR, LEXICON_DIR
from ..spiders.cedict_spider import run_spider
from ..lib.util import chunks, trim, whitespace

def pull():
    print("🤝 Checking CEDICT version...")
    run_spider(download_dir=RAWDATA_DIR / "cedict")

def update():
    version_file = RAWDATA_DIR / "cedict" / "VERSION"
    version = version_file.read_text().strip() if version_file.exists() else "unknown"

    process_cedict(
        input_file=RAWDATA_DIR / "cedict" / "cedict_ts.u8",
        output_dir=LEXICON_DIR
    )

    for filename in ["cedict-hans.csv.txt", "cedict-hant.csv.txt"]:
        target_path = LEXICON_DIR / filename
        if target_path.exists():
            content = target_path.read_text(encoding="utf-8")
            updated = re.sub(r"^本詞庫來源版本：.*", f"本詞庫來源版本：{version}", content, flags=re.MULTILINE)
            target_path.write_text(updated, encoding="utf-8")


def process_cedict(input_file, output_dir):
    pattern = r'(.*) (.*) \[(.*)\] \/(.*)\/'
    # rows = [];

    hant_contents = "";
    hans_contents = "";

    with open(input_file) as fp:
        for chunk in chunks(fp, max = 0):
            for row in tqdm(chunk, desc = "CEDICT", unit = 'MB', unit_scale = True, ascii = True):
                row = trim(row, "#")
                if row == "":
                    continue
                items = [trim(x) for x in re.split(pattern, row) if x]
                counter = len(items)
                hant = whitespace(items[0]) if counter >= 1 else ''
                hans = whitespace(items[1]) if counter >= 2 else ''

                pinyin = items[2].lower() if counter >= 3 else ''
                # ü (u:) -> u
                pinyin = pinyin.replace("u:", "u")
                # hyphen, syllable
                pinyin = pinyin.replace(" - ", " ")
                # Commas are sometimes used in Chinese proverbs
                pinyin = pinyin.replace(" , ", " ")
                # Middle dots are often used for separating western names:
                pinyin = pinyin.replace("・", " ")
                # pinyin2 = strip_accents(pinyin, True)

                # glosses = [trim(x) for x in re.split(r';', items[3]) if x] if counter >= 4 else []
                # print(f"=> {row}")
                # item = {
                #     "hant": hant,
                #     "hans": hans,
                #     "pinyin": pinyin,
                #     # "pinyin2": pinyin2,
                #     "glosses": ";".join(glosses),
                # }
                # rows.append(item)
                hant_contents += f"{hant}\t0\t{pinyin}\n";
                hans_contents += f"{hans}\t0\t{pinyin}\n";
    # return rows

    (output_dir / "cedict-hant.csv").write_text(hant_contents, encoding="utf-8");
    (output_dir / "cedict-hans.csv").write_text(hans_contents, encoding="utf-8");
