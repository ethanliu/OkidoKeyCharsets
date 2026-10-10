#!/usr/bin/env uv run
#
# helper
#

import subprocess
import re
# from itertools import islice
from pathlib import Path
from tqdm import tqdm
from ..config import RAWDATA_DIR

def run_git_pull(target_dir):
    repo_path = RAWDATA_DIR / target_dir

    try:
        # check=True raises CalledProcessError automatically on non-zero exit code
        result = subprocess.run(
            ["git", "pull", "--rebase", "--autostash"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()

    except subprocess.CalledProcessError as e:
        print(f"Git command failed in {repo_path}:\n{e.stderr}")
    except FileNotFoundError:
        print(f"Directory does not exist: {repo_path}")


def compare_file_age(report_file_path: str, local_file_path: str) -> str:
    file_report = Path(report_file_path)
    file_local = Path(local_file_path)

    if not file_report.exists():
        # print(report_file_path)
        # print(file_report)
        return "report_file_missing"
    if not file_local.exists():
        # print(local_file_path)
        # print(file_local)
        return "local_file_missing"

    # Get modification timestamps (seconds since epoch)
    mtime_report = file_report.stat().st_mtime
    mtime_local = file_local.stat().st_mtime

    if mtime_local > mtime_report:
        return "local"
    elif mtime_report > mtime_local:
        return "report"
    else:
        # return "identical_mtime"
        return "same"

def whitespace(text):
    replacement = r"\1 \2"
    pattern1 = r"([\u4e00-\u9fa5\u3040-\u30FF])([a-z0-9@#&;=_\[\(])"
    pattern2 = r"([a-z0-9#!~&;=_\]\,\.\:\?\)])([\u4e00-\u9fa5\u3040-\u30FF])"

    text = re.sub(pattern1, replacement, text, flags=re.UNICODE|re.IGNORECASE)
    text = re.sub(pattern2, replacement, text, flags=re.UNICODE|re.IGNORECASE)
    text = trim(text)
    return text

def trim(str, needle = None, space = False):
    # _str = str(str)
    if not str:
        return ""
    _str = str
    if needle:
        # _str = re.sub(r'(?m)^ *' + needle + '.*\n?', '', _str)
        # Remove everything from needle to the end of the string (including needle)
        idx = _str.find(needle)
        if idx != -1:
            _str = _str[:idx]
    if space:
        _str = whitespace(_str)
    return _str.strip()

def list_unique(rows):
    return list(dict.fromkeys(filter(None, rows)))

def chunks(reader, size = 10240*32):
    chunk = []
    data = enumerate(reader)
    # if max > 0:
    #     data = islice(data, max)
    for i, line in data:
        if (i % size == 0 and i > 0):
            yield chunk
            # del chunk[:]
            chunk = []
        chunk.append(line)
    if chunk:
        yield chunk


def track_progress(source, desc: str = "", total = None):
    # format = "{desc}: {percentage:3.0f}%|{bar}|"
    # format = "{percentage:3.0f}% | {bar:20} | {n_fmt}/{total_fmt}"
    format = "⏳ {percentage:3.0f}% |{bar:25}| {desc}"
    return tqdm(
        source,
        desc=desc,
        total=total,
        ascii=True,
        unit_scale=True,
        # leave=False,
        bar_format=format
    )


def track_print(args):
    tqdm.write(args)
