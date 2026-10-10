#!/usr/bin/env uv run
#
# cli
#

import argparse
import sys
from .sources import array10, array30, cedict, moe

# Registry mapping source names to their respective module handlers[cite: 3, 6]
SOURCES = {
    "array10": array10,
    "array30": array30,
    "cedict": cedict,
    "moe": moe,
}

def dispatch(command: str, target: str):
    """Executes the requested action (pull, update, clear) on targets."""
    targets = list(SOURCES.keys()) if target == "all" else [target]

    for name in targets:
        module = SOURCES.get(name)
        if not module:
            print(f"❌ Unknown source: {name}")
            continue

        action = getattr(module, command, None)
        if callable(action):
            action()
        else:
            print(f"⚠️ Source '{name}' does not implement action '{command}'")


def main():
    parser = argparse.ArgumentParser(description="OkidoKey Asset Build Pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    choices = list(SOURCES.keys()) + ["all"]

    # Action subcommands
    pull_parser = subparsers.add_parser("pull", help="Pull upstream data")
    pull_parser.add_argument("target", nargs="?", default="all", choices=choices)

    update_parser = subparsers.add_parser("update", help="Update/patch local resources")
    update_parser.add_argument("target", nargs="?", default="all", choices=choices)

    clear_parser = subparsers.add_parser("clear", help="Clean up generated output")
    clear_parser.add_argument("target", nargs="?", default="all", choices=choices)

    args = parser.parse_args()
    dispatch(args.command, args.target)


if __name__ == "__main__":
    main()