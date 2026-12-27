#!/usr/bin/env uv run
#
# autor: Ethan Liu
#
# convert cin table to sqlite db

import argparse
import sys, os
import csv
import random
import io

def generate_cjk_char():
    """Generates a random CJK Unified Ideograph."""
    return chr(random.randint(0x4E00, 0x9FFF))

def generate_random_string(length, chars="abcdefghijklmnopqrstuvwxyz"):
    return ''.join(random.choice(chars) for _ in range(length))

def generate_weight():
    return random.randint(0, 99999)

def generate_radical_csv(row_count = 10):
    output = io.StringIO()
    writer = csv.writer(output, quoting = csv.QUOTE_MINIMAL, delimiter="\t")

    for _ in range(row_count):
        char = generate_cjk_char()
        num = random.choice([generate_weight(), ""])
        writer.writerow([char, num])

    return output.getvalue()

def generate_phrase_csv(row_count = 10):
    output = io.StringIO()
    writer = csv.writer(output, quoting = csv.QUOTE_MINIMAL, delimiter="\t")

    for _ in range(row_count):
        phrase = "".join(generate_cjk_char() for _ in range(random.randint(2, 10)))
        num = random.choice([generate_weight(), ""])
        alpha = random.choice([generate_random_string(random.randint(1, 3)), ""])
        writer.writerow([phrase, num, alpha])

    return output.getvalue()


def generate_snippet_csv(row_count=10):
    output = io.StringIO()
    writer = csv.writer(output, quoting=csv.QUOTE_STRINGS)

    # Multi-line/tabbed content (escaped), optional number
    for _ in range(row_count):
        lines = []
        for _ in range(random.randint(1, 4)):
            line = "".join(generate_cjk_char() for _ in range(random.randint(2, 10)))
            lines.append(line)

        snippet = "\\n".join(lines)
        num = random.choice([generate_weight(), ""])
        writer.writerow([snippet, num])

    return output.getvalue()

def main():
    parser = argparse.ArgumentParser(
        description="Dummy csv generator"
    )
    parser.add_argument(
        "-t",
        "--type",
        choices = ["radical", "phrase", "snippet"],
        help=""
    )
    parser.add_argument(
        "-o",
        "--output",
        type = str,
        help=""
    )

    args = parser.parse_args()
    row_count = 50000
    content = ""

    if args.type == "radical":
        content = generate_radical_csv(row_count)
    elif args.type == "phrase":
        content = generate_phrase_csv(row_count)
    elif args.type == "snippet":
        content = generate_snippet_csv(row_count)

    if args.output:
        with open(args.output, 'w') as fp:
            fp.write(content)
            fp.close()
    else:
        print(content)


    # if os.path.exists(args.output):
    #     # print(f"Remove existing file: {args.output}")
    #     os.remove(args.output)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Interrupt by user")
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
    # except BaseException as err:
