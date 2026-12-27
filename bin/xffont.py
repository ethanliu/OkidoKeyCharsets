#!/usr/bin/env uv run

# /// script
# dependencies = [
#     "fontforge",
# ]
# ///

import fontforge

def combine_fonts(font_mapping: list[tuple[str, str]], output_path: str):
    """Combines specific characters from different fonts into a single output font.

    :param font_mapping: List of tuples -> [("path/to/font1.ttf", "ABC123"),
    ("path/to/font2.ttf", "XYZ")]
    :param output_path: Path where the merged font will be saved.
    """
    # Create a new, blank font target
    merged_font = fontforge.font()
    merged_font.fontname = "CombinedCustomFont"
    merged_font.fullname = "Combined Custom Font"
    merged_font.familyname = "Combined Custom Font"

    for font_path, characters in font_mapping:
        source_font = fontforge.open(font_path)

        for char in set(characters):
            codepoint = ord(char)

            # Check if glyph exists in the source font
            if codepoint in source_font:
                # Copy glyph from source
                source_font.selection.select(codepoint)
                source_font.copy()

                # Paste into the merged font target
                merged_font.selection.select(codepoint)
                merged_font.paste()

        source_font.close()

    # Generate the combined font output file
    merged_font.generate(output_path)
    merged_font.close()
    print(f"Merged font saved to {output_path}")


if __name__ == "__main__":
    # Works with .ttf or .otf
    input_font = "rawdata/BpmfZihiKaiStd/BpmfZihiKaiStd-Regular.ttf"
    output_font = "build/Frankie-Kai-Regular.ttf"

    # --- Example Usage ---
    mapping = [
        ("rawdata/BpmfZihiKaiStd/BpmfZihiKaiStd-Regular.ttf", "ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙㄧㄨㄩㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦ"),
        ("rawdata/edukai-5.1_20251208.ttf", "˙ˊˇˋ;-.,"),
        ("rawdata/edukai-5.1_20251208.ttf", "˫˪ㄅ̇ㄉ̇ㄍ̇ㄏ̇ㄫㄬㆠㆡㆫㆤㆢㆣㆥㆱㆭㆲㆧㆩㆮㆨㆯㆬㆦㆰㆪ"),
    ]

    combine_fonts(mapping, output_font)
