#!/usr/bin/env uv run
#
# version: 0.1.0
# autor: Ethan Liu
#
# CIN Table Parser
#
import sys
import os
import re
from tqdm import tqdm
from enum import Enum
from .util import trim, chunks, whitespace

_verbose = False


class Block(Enum):
    Keyname = "%keyname"
    Chardef = "%chardef"
    Shortcode = "%shortcode"
    Special = "%special"


class CinTable:
    defined_tags = [
        '%gen_inp',
        '%encoding',
        '%name',
        '%endkey',
        '%selkey',
        '%cname',
        '%ename',
        '%tcname',
        '%scname',
        '%locale',
    ]

    def __init__(self, path, blocks):
        self.path = path
        self.blocks = blocks or [Block.Chardef, Block.Special, Block.Shortcode]

        self._duplicate_chardef = []
        self._unknown_tags = []
        self._description = ""
        self._meta = {}
        self._keyname = {}
        self._chardef = []
        self._extra = {
            'shortcode': [],
            'special': [],
        }

        if path:
            self._parse()


# -------------------------------------------------------------------------
    # Properties with Getters and Setters
    # -------------------------------------------------------------------------
    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        if not isinstance(value, str):
            raise TypeError("description must be a string")
        self._description = value

    @property
    def meta(self) -> dict:
        return self._meta

    @meta.setter
    def meta(self, value: dict):
        if not isinstance(value, dict):
            raise TypeError("meta must be a dict")
        self._meta = value

    @property
    def keyname(self) -> dict:
        return self._keyname

    @keyname.setter
    def keyname(self, value: dict):
        if not isinstance(value, dict):
            raise TypeError("keyname must be a dict")
        self._keyname = value

    @property
    def chardef(self) -> list:
        return self._chardef

    @chardef.setter
    def chardef(self, value: list):
        if not isinstance(value, list):
            raise TypeError("chardef must be a list")
        self._chardef = value

    @property
    def extra(self) -> dict:
        return self._extra

    @extra.setter
    def extra(self, value: dict):
        if not isinstance(value, dict):
            raise TypeError("extra must be a dict")
        self._extra = value

    @property
    def unknown_tags(self) -> list:
        return self._unknown_tags

    @unknown_tags.setter
    def unknown_tags(self, value: list):
        self._unknown_tags = list(value)

    @property
    def duplicate_chardef(self) -> list:
        return self._duplicate_chardef

    @duplicate_chardef.setter
    def duplicate_chardef(self, value: list):
        self._duplicate_chardef = list(value)

    # -------------------------------------------------------------------------
    # Public Interface Methods
    # -------------------------------------------------------------------------
    def get_name(self) -> str:
        tags = ["cname", "tcname", "scname", "name"]
        for tag in tags:
            if self._meta.get(tag) is not None:
                return self._meta[tag]
        return "Noname"


    # TODO: from csv? cin? string? list?
    def add_chardef(self, content: str, block = None):
        for chunk in chunks(content.splitlines(), size=50000, max=0):
            for line in tqdm(chunk, unit='MB', unit_scale=True, ascii=True):
                line = trim(line.lstrip('#').rstrip('#'))
                if not line:
                    continue
                items = re.split(r'[\s\t]{1}', line, 1)

                key = trim(items[0]).lower()
                value = trim((items[1:2] or ('', ''))[0])

                if not (key and value):
                    continue

                if block:
                    self._extra[block].append([key, value])
                else:
                    self._chardef.append([key, value])


    def _get_name_tag_set(self, tag: str):
        hantset = ["cname", "tcname"]
        enset = ["name", "ename"]
        hansset = ["scname"]
        if tag in enset:
            return enset
        elif tag in hantset:
            return hantset
        return hansset

    def update_name(self, value: str, tag: str):
        # self._meta[tag] = value
        tags = self._get_name_tag_set(tag)
        for tag in tags:
            if self._meta.get(tag) is not None:
                self._meta[tag] = value
        pass

    def output(self, path):

        description = "\n".join([f"# {x}" for x in self._description.splitlines()])
        meta = "\n".join([f"%{k}\t{v}" for k, v in self._meta.items()])
        chardef = "\n".join([f"{k}\t{v}" for k, v in self._chardef])

        content = (
            description + "\n"
            + meta
            + "\n%keyname begin\n"
            + "\n".join(self._keyname)
            + "\n%keyname end"
            + "\n%chardef begin\n"
            + chardef
            + "\n%chardef end"
        )

        for [name, block] in self._extra.items():
            if not block:
                continue
            chardef = "\n".join([f"{k}\t{v}" for k, v in block])
            content += (
                f"\n%{name} begin\n"
                + chardef
                + f"\n%chardef end"
            )

        # print(path)
        path.write_text(content, encoding="utf-8")

    # -------------------------------------------------------------------------
    # Private / Internal Methods
    # -------------------------------------------------------------------------
    def _file_exists(self) -> bool:
        return bool(self.path and os.path.exists(self.path))

    def _vprint(self, message: str, verbose=True):
        if verbose:
            print(message)

    def _log(self, msg: str, stop=False):
        self._vprint(msg, _verbose)
        if stop:
            tqdm.write(msg)
            sys.exit()

    def _remove_duplicate_chardef(self):
        unique = []
        duplicate = []
        for item in tqdm(self._chardef, unit='MB', unit_scale=True, ascii=True, desc="[CIN]"):
            if item not in unique:
                unique.append(item)
            else:
                duplicate.append(item)
        self._chardef = unique
        self._duplicate_chardef = duplicate

    def _validate(self):
        self._remove_duplicate_chardef()

    def _parse(self):
        if not self._file_exists():
            self._log("File not exists", stop=True)

        filename = os.path.basename(self.path)
        with open(self.path, "r") as fp:
            current_block: Block | None = None
            ignore_block_name = None
            accept_comments = True
            stop = False
            disable = False if len(self.blocks) > 0 else True

            for chunk in chunks(fp.readlines(), size=50000, max=0):
                if stop:
                    break
                for line in tqdm(chunk, desc=f"{filename}", unit='MB', unit_scale=True, ascii=True, disable=disable):
                    if stop:
                        break

                    line = trim(line)
                    if not line:
                        continue

                    if line.startswith('#'):
                        line = trim(line.lstrip('#').rstrip('#'))
                        if accept_comments:
                            self._description += f"{line}\n"
                        continue

                    line = trim(line, '#')
                    items = re.split(r'[\s\t]{1}', line, 1)

                    key = trim(items[0]).lower()
                    value = trim((items[1:2] or ('', ''))[0])

                    if accept_comments and (value == "begin" or len(self._meta) > 0):
                        accept_comments = False

                    try:
                        _block = Block(key)
                        if current_block == _block and value == "end":
                            current_block = None
                            ignore_block_name = None
                            self._log(f"end of block: {key}")
                        else:
                            current_block = _block
                            ignore_block_name = None
                            self._log(f"beginning of block: {key}")
                        continue
                    except Exception:
                        pass

                    if not current_block:
                        if ignore_block_name:
                            self._log(f"Ignore block: {ignore_block_name}")
                            continue
                        if key.startswith('%') and (value == 'begin' or value == 'end'):
                            ignore_block_name = key
                            self._log(f"[?] Unknown block: {key}")
                            self._unknown_tags.append(key)
                            continue

                        if key not in self.defined_tags:
                            self._log(f"[?] Unknown tag: {key} {value}")
                            self._unknown_tags.append(key)
                            continue

                        self._meta[key[1:]] = value
                        continue

                    if current_block == Block.Keyname:
                        self._log(f"-> keyname: {key} {value}")
                        self._keyname[key] = value
                    else:
                        if disable:
                            stop = True
                            break
                        if current_block and current_block not in self.blocks:
                            continue
                        if current_block == Block.Chardef and current_block in self.blocks and value:
                            self._chardef.append([key, value])
                        elif current_block == Block.Special and current_block in self.blocks and value:
                            self._extra['special'].append([key, value])
                        elif current_block == Block.Shortcode and current_block in self.blocks and value:
                            self._extra['shortcode'].append([key, value])

        self._description = re.sub(r'([-=]{3,})\n', '---\n', self._description)
        self._description = trim(whitespace(self._description), space=True)

    def __str__(self):
        return f"""Name: {self.get_name()}
Info: {self._meta}
Unknown Tags: {self._unknown_tags}
Total Keyname: {len(self._keyname)}
Total Chardef: {len(self._chardef)}
Total Duplicate Chardef: {len(self._duplicate_chardef)}"""
