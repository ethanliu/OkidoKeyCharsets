#!/usr/bin/env uv run

# /// script
# dependencies = [
#     "fonttools",
#     "brotli", # Required if saving as .woff2
# ]
# ///

import os
from fontTools.merge import Merger
from fontTools.subset import Options, Subsetter, load_font, save_font
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem

def create_subset(input_path: str, output_path: str, text_to_keep: str):
    """Creates a temporary subset font."""
    options = Options()
    options.layout_features = ["*"]

    font = load_font(input_path, options)
    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes=[ord(c) for c in set(text_to_keep)])
    subsetter.subset(font)

    save_font(font, output_path, options)


def merge_font_subsets(
    subsets_info: list[tuple[str, str]],
    final_output_path: str,
    target_upm: int = 2048,
):
    """Subsets, normalizes UPM, and merges multiple fonts into one."""
    temp_files = []

    try:
        # Step 1: Subset each font
        for idx, (font_path, text) in enumerate(subsets_info):
            temp_name = f"temp_subset_{idx}.ttf"
            create_subset(font_path, temp_name, text)

            # Step 2: Normalize unitsPerEm (UPM) across all fonts
            font = TTFont(temp_name)
            current_upm = font["head"].unitsPerEm

            if current_upm != target_upm:
                # Scale glyph outlines and metrics to match target_upm
                scale_upem(font, target_upm)
                font.save(temp_name)

            temp_files.append(temp_name)

        # Step 3: Merge the normalized subsets
        merger = Merger()
        merged_font = merger.merge(temp_files)

        # Save final result
        merged_font.save(final_output_path)
        print(
            f"Successfully merged fonts into {final_output_path} (UPM: {target_upm})"
        )

    finally:
        # Clean up temporary subset files
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                os.remove(temp_file)

if __name__ == "__main__":
    output_font = "build/FrankieKeyboard-Kai.ttf"

    subsets = [
        ("rawdata/fonts/TW-Kai-98_1.ttf", "ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙㄧㄨㄩㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦ"),
        ("rawdata/fonts/edukai-5.1_20251208.ttf", "˙ˊˇˋ;-.,"),
        ("rawdata/fonts/BabelStoneHan.ttf", "˫˪ㄫㄬㆠㆡㆫㆤㆢㆣㆥㆱㆭㆲㆧㆩㆮㆨㆯㆬㆦㆰㆪ"),
        # ("rawdata/fonts/BpmfZihiKaiStd/BpmfZihiKaiStd-Regular.ttf", "ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙㄧㄨㄩㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦ"),
        # ("rawdata/fonts/edukai-5.1_20251208.ttf", "˙ˊˇˋ;-.,"),
        # ("rawdata/fonts/edukai-5.1_20251208.ttf", "˙ˊˇˋ;-.,"),
        # ("rawdata/fonts/edukai-5.1_20251208.ttf", "˫˪ㄅ̇ㄉ̇ㄍ̇ㄏ̇ㄫㄬㆠㆡㆫㆤㆢㆣㆥㆱㆭㆲㆧㆩㆮㆨㆯㆬㆦㆰㆪ"),
    ]

    merge_font_subsets(subsets, output_font)
