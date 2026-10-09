#!/usr/bin/env uv run
#
# array30
# https://github.com/
#

import glob
import re
import shutil
from pathlib import Path
from tqdm import tqdm
from ..config import RAWDATA_DIR, TABLE_DIR, TMP_DIR
from ..lib.util import run_git_pull, compare_file_age, chunks, trim
from ..lib.cintable import CinTable, Block

TEXT_SHORT_SPECIAL = "此表格包含簡碼 (%shortcode) 及特別碼 (%special)"
TEXT_PHRASE = "及行列輸入法官方收錄 6 萬詞的詞庫檔"

def pull():
    """Pulls upstream repositories (handled via git submodule or git pull helper)."""
    print("🤝 Upstream pull for Array30...")
    response = run_git_pull("array30")
    print(response)

    if response != "Already up to date.":
        print("do clean up...")
        # TODO: remove db files or use flag for update and db

    #     print("🧹 Clearing Array30 generated files...")
    # for f in TABLE_DIR.glob("array30-OkidoKey*.cin"):
    #     f.unlink()[cite: 2]

    # phrase_csv = TMP_DIR / "array30-phrase.csv"
    # if phrase_csv.exists():
    #     phrase_csv.unlink()[cite: 2]


    # check files
    # files_map: dict[str, str] = {
    #     "array30-OkidoKey-regular.cin": "array30-OkidoKey.cin",
    #     "array30-OkidoKey-big.cin": "array30-OkidoKey-big.cin",
    # }

    # for [repo_path, local_path] in files_map.items():
    #     result = compare_file_age(RAWDATA_DIR / "array30" / "OkidoKey" / repo_path, TABLE_DIR / local_path)
    #     print(result)

def update():
    """Patches raw Array30 tables and phrases into TABLE_DIR (replaces Makefile build/update)."""
    print("⚙️ Updating Array30 CIN tables and phrases...")

    # update_required = False

    # 1. Initial Raw Copies
    openvanilla_dir = RAWDATA_DIR / "array30" / "OpenVanilla"
    # spec_dir = RAWDATA_DIR / "array30" / "array30_spec"

    for cin_file in openvanilla_dir.glob("*.cin"):
        age_result = compare_file_age(str(cin_file), str(TABLE_DIR / cin_file.name))
        if age_result == "report":
            # update_required = True
            shutil.copy2(cin_file, TABLE_DIR / cin_file.name)
            print(f"Update: {cin_file.name}")

    patch_regular()
    # patch_phrase()

    print("✅ Array30 updated successfully.")


def get_latest_match(pattern: str) -> Path | None:
    """Helper equivalent to $(lastword $^) in Makefiles to fetch latest file matching pattern."""
    matches = sorted(glob.glob(pattern))
    return Path(matches[-1]) if matches else None


def extract_chardef_block(cin_path: Path, new_keyword: str) -> str:
    """Extracts content between %chardef begin and %chardef end, renaming the block."""
    if not cin_path.exists():
        return ""

    content = cin_path.read_text(encoding="utf-8")
    match = re.search(r"%chardef begin(.*?)%chardef end", content, re.DOTALL)
    if not match:
        return ""

    return match.group(1).replace("chardef", new_keyword)


def patch_regular():
    okidokey_dir = RAWDATA_DIR / "array30" / "OkidoKey"

    base_regular = get_latest_match(str(okidokey_dir / "array30-OkidoKey-regular*.cin"))
    base_big = get_latest_match(str(okidokey_dir / "array30-OkidoKey-big*.cin"))

    special_block = extract_chardef_block(TABLE_DIR / "array-special.cin", "special")
    shortcode_block = extract_chardef_block(TABLE_DIR / "array-shortcode.cin", "shortcode")

    targets = [
        ("array30-OkidoKey.cin", base_regular),
        ("array30-OkidoKey-big.cin", base_big),
    ]

    for dest_name, base_src in targets:
        if not base_src:
            continue

        table = CinTable(base_src, None)
        table.description += f"\n\n{TEXT_SHORT_SPECIAL}"
        table.add_chardef(special_block, 'special')
        table.add_chardef(shortcode_block, 'shortcode')
        table.output(TABLE_DIR / dest_name)

        # lines = base_src.read_text(encoding="utf-8").splitlines()
        # lines.insert(5, TEXT_SHORT_SPECIAL)

        # content = "\n".join(lines) + "\n" + shortcode_block + "\n" + special_block + "\n"
        # (TABLE_DIR / dest_name).write_text(content, encoding="utf-8")
        # print(f"Update: {dest_name}")

def patch_phrase():
    okidokey_dir = RAWDATA_DIR / "array30" / "OkidoKey"
    base_regular = get_latest_match(str(okidokey_dir / "array30-OkidoKey-regular*.cin"))
    base_big = get_latest_match(str(okidokey_dir / "array30-OkidoKey-big*.cin"))

    special_block = extract_chardef_block(TABLE_DIR / "array-special.cin", "special")
    shortcode_block = extract_chardef_block(TABLE_DIR / "array-shortcode.cin", "shortcode")

    processed_phrase_str = prepare_phrases()

    if not processed_phrase_str:
        return

    phrase_targets = [
        ("array30-OkidoKey-phrase.cin", base_regular, "array30-phrase", "行列30(詞庫版)"),
        ("array30-OkidoKey-big-phrase.cin", base_big, "array30-big-phrase", "行列30-大字集(詞庫版)"),
    ]

    for dest_name, base_src, new_ename, new_cname in phrase_targets:
        if not base_src:
            continue

        table = CinTable(base_src, None)
        table.description += f"\n\n{TEXT_SHORT_SPECIAL} {TEXT_PHRASE}"
        table.update_name(new_ename, "ename")
        table.update_name(new_cname, "cname")
        table.add_chardef(processed_phrase_str)
        table.add_chardef(special_block, 'special')
        table.add_chardef(shortcode_block, 'shortcode')
        table.output(TABLE_DIR / dest_name)


        # lines = base_src.read_text(encoding="utf-8").splitlines()
        # lines.insert(5, TEXT_SHORT_SPECIAL)
        # lines.insert(7, TEXT_PHRASE)

        # content = "\n".join(lines)
        # content = re.sub(rf"^%ename {old_ename}", f"%ename {new_ename}", content, flags=re.MULTILINE)
        # content = re.sub(rf"^%cname {old_cname}", f"%cname {new_cname}", content, flags=re.MULTILINE)
        # content = re.sub(r"^%chardef end", " ", content, flags=re.MULTILINE)

        # final_output = (
        #     content + "\n" +
        #     "# Begin of phrase\n\n" +
        #     processed_phrase_str + "\n\n" +
        #     "# End of phrase\n%chardef end\n\n" +
        #     shortcode_block + "\n" +
        #     special_block + "\n"
        # )

        # (TABLE_DIR / dest_name).write_text(final_output, encoding="utf-8")
        # print(f"Update: {dest_name}")

def prepare_phrases():
    phrase_src = get_latest_match(str(RAWDATA_DIR / "array30" / "array30_spec" / "array30-phrase*.txt"))
    if not (phrase_src and phrase_src.exists()):
        return

    phrase_lines = []
    with open(phrase_src) as fp:
        for chunk in chunks(fp, max = 0):
            for row in tqdm(chunk, desc = "array30-phrase", unit = 'MB', unit_scale = True, ascii = True):
                row = trim(row, "#")
                if row == "":
                    continue
                phrase_lines.append(row)

    processed_phrase_str = "\n".join(phrase_lines)
    # (TMP_DIR / "array30-phrase.csv").write_text(processed_phrase_str, encoding="utf-8")
    return str(processed_phrase_str)
