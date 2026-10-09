#!/usr/bin/env uv run
#
# helper
#

import sys
import subprocess
import re
from itertools import islice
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

def chunks(reader, size = 100000, max = 0):
    chunk = []
    data = enumerate(reader)
    if max > 0:
        data = islice(data, max)
    for i, line in data:
        if (i % size == 0 and i > 0):
            yield chunk
            # del chunk[:]
            chunk = []
        chunk.append(line)
    yield chunk


# def track_progress(source, desc: str = "", unit: str = "line"):
#     """
#     Streams items without buffering entire file in memory.
#     Supports file paths, open file handles, or generators.
#     """
#     label = desc.strip() if desc and desc.strip() else "Processing"

#     return tqdm(
#         source,
#         desc=label,
#         unit=unit,
#         leave=False,
#         bar_format="{l_bar}{bar:20}| {n_fmt} {unit}s [{elapsed}, {rate_fmt}]"
#     )

# def streamline_chunks(file_path: Path, desc: str | None = None, chunk_bytes: int = 1024 * 64):
#     """
#     Streams lines from disk with minimal memory usage while rendering a single,
#     fixed-width progress bar directly to sys.stdout. Guaranteed zero line jumps.
#     """
#     path = Path(file_path)
#     total_bytes = path.stat().st_size
#     label = (desc or path.name)[:25].ljust(25)  # Strictly lock label to 25 chars

#     processed_bytes = 0

#     with open(path, "r", encoding="utf-8", errors="ignore") as fp:
#         buffer = ""
#         while chunk := fp.read(chunk_bytes):
#             processed_bytes += len(chunk.encode("utf-8"))

#             # Calculate percentage & fill blocks
#             pct = int((processed_bytes / total_bytes) * 100) if total_bytes > 0 else 100
#             filled = int(20 * pct / 100)
#             bar = "#" * filled + " " * (20 - filled)

#             # \r resets cursor to start of current line; end="" prevents newlines
#             sys.stdout.write(f"\r{label} {pct:3d}% |{bar}|")
#             sys.stdout.flush()

#             buffer += chunk
#             lines = buffer.split("\n")
#             buffer = lines.pop()

#             for line in lines:
#                 yield line

#         if buffer:
#             yield buffer

#     # Lock in final 100% state and append a single newline when file finishes
#     sys.stdout.write(f"\r{label} 100% |####################|\n")
#     sys.stdout.flush()




# # from __future__ import annotations


# from typing import BinaryIO, Generator, Iterable, TextIO, Union


# def chunked(
#     iterable: Iterable,
#     size: int = 50_000,
# ) -> Generator[list, None, None]:
#     """Yield successive chunks (lists) from any iterable."""
#     chunk = []
#     for item in iterable:
#         chunk.append(item)
#         if len(chunk) >= size:
#             yield chunk
#             chunk = []
#     if chunk:
#         yield chunk


# def lines_with_progress(
#     source: Union[str, Path, TextIO],
#     pbar: tqdm,
#     chunk_size: int = 50_000,
# ) -> Generator[str, None, None]:
#     """
#     Yield lines from a text file (or file-like) while advancing a single
#     shared progress bar.  The bar is updated by the number of lines
#     actually yielded (works correctly for the last shorter chunk).
#     """
#     if isinstance(source, (str, Path)):
#         with open(source, "r", encoding="utf-8", errors="replace") as fp:
#             yield from _yield_lines(fp, pbar, chunk_size)
#     else:
#         yield from _yield_lines(source, pbar, chunk_size)


# def _yield_lines(fp: TextIO, pbar: tqdm, chunk_size: int) -> Generator[str, None, None]:
#     for chunk in chunked(fp, chunk_size):
#         for line in chunk:
#             yield line
#         pbar.update(len(chunk))


# # ---------------------------------------------------------------------------
# # Optional convenience: create a simple bar
# # ---------------------------------------------------------------------------

# def make_line_pbar(
#     total: int | None = None,
#     desc: str | None = None,
#     disable: bool = False,
#     **kwargs,
# ) -> tqdm:
#     """Create a tqdm instance suitable for line-oriented work."""
#     return tqdm(
#         total=total,
#         desc=desc,
#         unit="lines",
#         ascii=True,
#         disable=disable,
#         **kwargs,
#     )