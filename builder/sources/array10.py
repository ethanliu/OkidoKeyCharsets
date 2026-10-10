#!/usr/bin/env uv run
#
# array10
# https://github.com/gontera/array10
#

import glob
import shutil
from pathlib import Path
from ..config import RAWDATA_DIR, TABLE_DIR, QUEUE_DIR
from ..lib.util import run_git_pull

TEXT_SHORT_SPECIAL = "此表格包含簡碼 (%shortcode) 及特別碼 (%special)"
TEXT_PHRASE = "及行列輸入法官方收錄 6 萬詞的詞庫檔"

def pull():
    print("🤝 Upstream pull for Array10...")
    response = run_git_pull("array10")
    print(response)

    if response != "Already up to date.":
        print("🧹 Clearing Array10 generated files...")
        for f in (QUEUE_DIR / "table").glob("array10*.cin.db"):
            f.unlink()

def update():
    print("⚙️ Updating Array10 CIN tables...")

    openvanilla_dir = RAWDATA_DIR / "array10" / "OpenVanilla"

    base_a = get_latest_match(str(openvanilla_dir / "array10a*.cin"))
    base_b = get_latest_match(str(openvanilla_dir / "array10b*.cin"))
    base_c = get_latest_match(str(openvanilla_dir / "array10c*.cin"))

    targets = [
        ("array10a.cin", base_a),
        ("array10b.cin", base_b),
        ("array10c.cin", base_c),
    ]

    for dest_name, base_src in targets:
        if not base_src:
            continue
        shutil.copy2(base_src, TABLE_DIR / dest_name)
        print(f"Update: {dest_name}")

	# @echo "Patching array10..."
	# @$(eval file := $(wildcard $(RAWDATA_DIR)/array10/OpenVanilla/array10a*.cin))
	# @cp ${file} $(TABLE_DIR)/array10a.cin
	# @$(eval file := $(wildcard $(RAWDATA_DIR)/array10/OpenVanilla/array10b*.cin))
	# @cp ${file} $(TABLE_DIR)/array10b.cin
	# @$(eval file := $(wildcard $(RAWDATA_DIR)/array10/OpenVanilla/array10c*.cin))
	# @cp ${file} $(TABLE_DIR)/array10c.cin

    print("✅ Array10 updated successfully.")


def get_latest_match(pattern: str) -> Path | None:
    """Helper equivalent to $(lastword $^) in Makefiles to fetch latest file matching pattern."""
    matches = sorted(glob.glob(pattern))
    return Path(matches[-1]) if matches else None

