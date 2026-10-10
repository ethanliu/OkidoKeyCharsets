#!/usr/bin/env uv run
#
# ghcm
# https://github.com/zeylei/ghcm
#

from ..config import RAWDATA_DIR, TABLE_DIR, QUEUE_DIR
from ..lib.util import run_git_pull
from ..processors.rime2cin import yaml2cin

def pull():
    print("🤝 Upstream pull for ghcm...")
    response = run_git_pull("ghcm")
    print(response)

    if response != "Already up to date.":
        print("🧹 Clearing ghcm generated files...")
        for f in (QUEUE_DIR / "table").glob("ghcm*.cin.db"):
            f.unlink()

def update():
    print("⚙️ Updating ghcm CIN tables...")

    source_name = RAWDATA_DIR / "ghcm" / "SM.dict.yaml"
    dest_name = TABLE_DIR / "ghcm.cin"
    header_name = RAWDATA_DIR / "misc" / "ghcm-header.cin"

    yaml2cin(source_name, dest_name, header_name)

	# @$(BIN_DIR)/rime2cin.py -i $(RAWDATA_DIR)/ghcm/SM.dict.yaml -o $(TABLE_DIR)/ghcm.cin -x $(MISC_DIR)/ghcm-header.cin

    print("✅ ghcm updated successfully.")

