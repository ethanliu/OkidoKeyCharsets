#!/usr/bin/env uv run
#
# emoji
#
#

import glob
import urllib3
import os
import shutil
from pathlib import Path
from ..config import RAWDATA_DIR, TABLE_DIR, QUEUE_DIR



COMMON_WORDS_LIST = ['skin tone', '膚色', '肤色']

DB_PATH = ''
EMOJI_VS = "0000FE0F"
ZWJ = "0000200D"

# 0001F3FB	Type 1–2 (Pale/Fair)	1
# 0001F3FC	Type 3 (Cream White)	2
# 0001F3FD	Type 4 (Moderate Brown)	3
# 0001F3FE	Type 5 (Dark Brown)	4
# 0001F3FF	Type 6 (Deeply Pigmented)	5

SKIN_TONE_MAP = {
    "0001F3FB": 1, "0001F3FC": 2, "0001F3FD": 3, "0001F3FE": 4, "0001F3FF": 5
}

def pull():
    print("🤝 Upstream pull...")

    # 	@$(BIN_DIR)/emojidb.py --run -d $(RAWDATA_DIR)/emoji -o $(BUILD_DIR)/emoji.db
	# @$(BIN_DIR)/emojidb.py --test -o $(BUILD_DIR)/emoji.db

    files = {
        "emoji-test.txt": "https://www.unicode.org/Public/17.0.0/emoji/emoji-test.txt",
        "annotations_en.json": "https://github.com/unicode-org/cldr-json/raw/main/cldr-json/cldr-annotations-full/annotations/en/annotations.json",
        "annotations_hant.json": "https://github.com/unicode-org/cldr-json/raw/main/cldr-json/cldr-annotations-full/annotations/zh-Hant/annotations.json",
        "annotations_hans.json": "https://github.com/unicode-org/cldr-json/raw/main/cldr-json/cldr-annotations-full/annotations/zh/annotations.json",
    }

    emoji_dir = RAWDATA_DIR / "emoji"

    os.makedirs(emoji_dir, exist_ok=True)
    pool = urllib3.PoolManager()
    for filename, url in files.items():
        path = os.path.join(emoji_dir, filename)
        print(f"Download: {path}")
        try:
            with pool.request('GET', url, preload_content=False) as res, open(path, 'wb') as f:
                shutil.copyfileobj(res, f)
            res.release_conn()
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            if os.path.exists(path):
                os.remove(path)
    print("Update finished")


def update():
    print("⚙️ Updating...")
