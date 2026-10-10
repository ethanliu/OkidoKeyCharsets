#!/usr/bin/env uv run
#
# cin-tables
# https://github.com/chinese-opendesktop/cin-tables.git
#

import shutil
from ..config import RAWDATA_DIR, TABLE_DIR
from ..lib.util import run_git_pull, compare_file_age

def pull():
    print("🤝 Upstream pull...")
    response = run_git_pull("cin-tables")
    print(response)

def update():
    print("⚙️ Updating CIN tables...")

    source_dir = RAWDATA_DIR / "cin-tables"
    dest_dir = TABLE_DIR

    targets = [
        ("dayi3.cin", "dayi3.cin"),
        ("freenewcj.cin", "freenewcj.cin"),
        ("zhengma.cin", "zhengma.cin"),
    ]

    for dest, src in targets:
        report_path = source_dir / src
        local_path = dest_dir / dest
        age_result = compare_file_age(str(report_path), str(local_path))
        if age_result == "report":
            shutil.copy2(report_path, local_path)
            print(f"✅ [{dest}] update")
        else:
            print(f"✅ [{dest}] no update")

