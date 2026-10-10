#!/usr/bin/env uv run
#
# ghcm
# https://github.com/zeylei/ghcm
#

import os
from ..config import RAWDATA_DIR, TABLE_DIR, QUEUE_DIR
from ..lib.util import run_git_pull
from ..processors.rime2cin import yaml2cin

def pull():
    print("🤝 Upstream pull for ghcm...")
    response = run_git_pull("ghcm")
    print(response)

    if response != "Already up to date.":
        print("🧹 Clearing ghcm generated files...")
        (TABLE_DIR / "ghcm.cin").unlink()
        (QUEUE_DIR / "table" / "ghcm.cin.db").unlink()
        # for f in (QUEUE_DIR / "table").glob("ghcm*.cin.db"):
        #     f.unlink()

def update():
    print("⚙️ Updating ghcm CIN tables...")

    source_path = str(RAWDATA_DIR / "ghcm" / "SM.dict.yaml")
    dest_path = str(TABLE_DIR / "ghcm.cin")
    header_path = str(RAWDATA_DIR / "misc" / "ghcm-header.cin")

    if os.path.exists(dest_path):
        print("File exists and alreadly up to date")
        return

    yaml2cin(source_path, dest_path, header_path)

	# @$(BIN_DIR)/rime2cin.py -i $(RAWDATA_DIR)/ghcm/SM.dict.yaml -o $(TABLE_DIR)/ghcm.cin -x $(MISC_DIR)/ghcm-header.cin

    print("✅ ghcm updated successfully.")

