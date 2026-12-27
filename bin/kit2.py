#!/usr/bin/env uv run

# from __future__ import annotations
import sys, os
import argparse
import json
import tomllib
from pathlib import Path
from typing import Any
from datetime import datetime

FUNCTION_KEYS = [
    "shift",
    "del",
    "delete",
    "next",
    "globe",
    "space",
    "spacer",
    "return",
    "enter",
    "tab",
    "capslock",
    "esc",
    "escape",
    "dismiss",
]

def infer_key_type(key_id: str) -> str:
    # return KEY_TYPE_MAP.get(key_id.lower(), "character")
    if key_id in FUNCTION_KEYS:
        return key_id
    else:
        return "character"

def make_key_id(token: str, key_type: str, counts: dict[str, int]) -> str:
    if key_type == "character":
        return token
    counts[token] = counts.get(token, 0) + 1
    return f"{token}{counts[token]}"

def load_callouts_config(callouts_path: Path) -> dict[str, Any]:
    if not callouts_path.exists():
        return {"callouts": {}, "flicks": {}}

    try:
        data = tomllib.loads(callouts_path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        print(f"TOML error: {e}")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(0)

    callout_sets = data.get("callouts", {})
    flick_sets = data.get("flicks", {})

    return {
        "version": data.get("version"),
        "callouts": callout_sets,
        "flicks": flick_sets,
    }


def convert_directory(input_dir: Path, callouts_file: Path, output_file: Path) -> None:
    callouts_cfg = load_callouts_config(callouts_file)

    default_callouts: dict[str, Any] = callouts_cfg["callouts"]
    flick_sets: dict[str, Any] = callouts_cfg["flicks"]

    # layouts_out: list[dict[str, Any]] = []
    layouts_out = {}

    for toml_path in sorted(input_dir.glob("*.toml")):
        if toml_path.resolve() == callouts_file.resolve():
            continue

        try:
            doc = tomllib.loads(toml_path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as e:
            print(f"TOML error: {toml_path}\n{e}")
            sys.exit(0)
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(0)

        file_keycaps: dict[str, str] = doc.get("keycaps", {}) or {}

        # charset = doc.get("charsets", []) or []
        # print(charset)
        # sys.exit(0)

        charsets = doc.get("charsets") or {}
        for name, charset in charsets.items():
            # print(name)
            charset_category = charset.get("category", "compact")
            charset_label = charset.get("label", "")
            charset_layout = charset.get("layout", [])
            charset_keycaps = charset.get("keycaps", {}) or {}
            charset_callouts: dict[str, list[str]] = charset.get("callouts", {}) or {}
            charset_flicks = charset.get("flicks", {}) or {}

            # print(charset_flicks)
            user_default_callout_set = charset.get("default-callout") or "qwerty"
            use_default_callouts: dict[str, str] = default_callouts.get(user_default_callout_set) or {}
            # print(name, user_default_callout_set)
            # print(use_default_callouts)

            key_counts: dict[str, int] = {}
            rows_out = []

            for raw_row in charset_layout:
                row_specs = []
                for token in raw_row:
                    # print(token)
                    key_type = infer_key_type(token)
                    key_id = make_key_id(token, key_type, key_counts)
                    options = charset_callouts.get(token) or use_default_callouts.get(token) or []
                    flicks = charset_flicks.get(token) or {}
                    flick_up = flicks.get("up")
                    flick_down = flicks.get("down")
                    keyspect = {
                        "id": key_id,
                        "label": charset_keycaps.get(token) or file_keycaps.get(token) or token,
                        "type": key_type,
                        "options": options,
                        "flickDown": flick_down,
                        "flickUp": flick_up,
                    }
                    row_specs.append(keyspect)
                rows_out.append(row_specs)

            charset_out = {
                "label": charset_label,
                "category": charset_category,
                "rows": rows_out,
            }
            layouts_out[name] = charset_out

            # sys.exit(0)
        # print(layouts_out)

    payload = {
        "version": (datetime.now()).strftime(f'%Y%m%d%H%M%S'),
        "layouts": layouts_out,
    }

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile charset TOML files into JSON.")
    parser.add_argument("input_dir", type=Path, help="Folder containing charset .toml files")
    parser.add_argument(
        "--callouts",
        type=Path,
        default=None,
        help="Path to callouts.toml (defaults to <input_dir>/callouts.toml)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("layouts.json"),
        help="Output JSON file path",
    )
    args = parser.parse_args()

    callouts_path = args.callouts or (args.input_dir / "callouts.toml")
    convert_directory(args.input_dir, callouts_path, args.output)


if __name__ == "__main__":
    main()