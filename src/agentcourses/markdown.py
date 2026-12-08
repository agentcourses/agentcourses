"""Read the parts of a Markdown file that the format gives meaning to."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

import yaml as legacy_yaml
from markdown_it import MarkdownIt
from ruamel.yaml import YAML, YAMLError
from ruamel.yaml.nodes import ScalarNode
from ruamel.yaml.resolver import VersionedResolver
from ruamel.yaml.tag import Tag
from ruamel.yaml.tokens import AliasToken, AnchorToken, DirectiveToken, TagToken

_PARSER = MarkdownIt("commonmark")
_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_CORE_SCALARS = [
    ("null", re.compile(r"null|Null|NULL|~|")),
    ("bool", re.compile(r"true|True|TRUE|false|False|FALSE")),
    ("int", re.compile(r"[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+")),
    ("float", re.compile(r"[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?"
                         r"|[-+]?\.(inf|Inf|INF)|\.(nan|NaN|NAN)")),
]


class FrontmatterError(ValueError):
    """The file has no frontmatter, or it is not a YAML mapping."""


class CoreResolver(VersionedResolver):
    def resolve(self, kind, value, implicit):
        if kind is ScalarNode and implicit[0]:
            for name, pattern in _CORE_SCALARS:
                if pattern.fullmatch(value):
                    return Tag(suffix=f"tag:yaml.org,2002:{name}")
            implicit = (False, implicit[1])
        return super().resolve(kind, value, implicit)


def load_yaml(text: str, *, legacy: bool = False):
    if legacy:
        try:
            return legacy_yaml.safe_load(text)
        except (legacy_yaml.YAMLError, ValueError, TypeError, OverflowError, RecursionError) as error:
            raise FrontmatterError(f"invalid YAML: {error}") from error

    yaml = YAML(typ="safe", pure=True)
    yaml.version = (1, 2)
    yaml.Resolver = CoreResolver
    yaml.allow_duplicate_keys = False
    try:
        if any(isinstance(token, (AliasToken, AnchorToken, DirectiveToken, TagToken)) for token in yaml.scan(text)):
            raise FrontmatterError("YAML aliases, anchors, directives and explicit tags are not allowed")
        data = yaml.load(text)
        _check_json(data)
    except FrontmatterError:
        raise
    except (YAMLError, ValueError, TypeError, OverflowError, RecursionError) as error:
        raise FrontmatterError(f"invalid YAML: {error}") from error
    return data


def _declares_legacy_format(text: str) -> bool:
    try:
        document = legacy_yaml.compose(text, Loader=legacy_yaml.SafeLoader)
    except (legacy_yaml.YAMLError, ValueError, OverflowError, RecursionError):
        return False
    if not isinstance(document, legacy_yaml.MappingNode):
        return False
    versions = [
        value for key, value in document.value
        if isinstance(key, legacy_yaml.ScalarNode) and key.tag == "tag:yaml.org,2002:str" and key.value == "spec"
    ]
    return (
        len(versions) == 1
        and versions[0].tag == "tag:yaml.org,2002:str"
        and versions[0].value == "0.1"
    )


def _check_json(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise FrontmatterError("YAML mapping keys must be strings")
            _check_json(item)
    elif isinstance(value, list):
        for item in value:
            _check_json(item)
    elif not (
        value is None or isinstance(value, (str, bool, int))
        or isinstance(value, float) and math.isfinite(value)
    ):
        raise FrontmatterError("YAML values must be JSON-compatible")


@dataclass
class Block:
    """A heading, paragraph or list. Code blocks are dropped, so headings inside them never count."""

    kind: str
    line: int
    level: int = 0
    text: str = ""
    links: list[str] = field(default_factory=list)
    items: list[list[Block]] = field(default_factory=list)


def split_frontmatter(text: str, *, legacy: bool | None = False) -> tuple[dict, str, int]:
    """Return the frontmatter mapping, the body and the body's first line number."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("the file must start with a --- line")
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            yaml_text = "".join(lines[1:index])
            use_legacy = _declares_legacy_format(yaml_text) if legacy is None else legacy
            data = load_yaml(yaml_text, legacy=use_legacy)
            if not isinstance(data, dict):
                raise FrontmatterError("the frontmatter must be a YAML mapping")
            return data, "".join(lines[index + 1 :]), index + 2
    raise FrontmatterError("the frontmatter has no closing --- line")


def parse(body: str, first_line: int = 1) -> list[Block]:
    tokens = _PARSER.parse(body)
    blocks, _ = _blocks(tokens, 0, None, first_line - 1)
    return blocks


def links(body: str) -> list[str]:
    """Every link target in the body, outside code."""
    found = []
    for token in _PARSER.parse(body):
        for child in token.children or []:
            if child.type == "link_open":
                found.append(str(child.attrGet("href")))
    return found


def is_relative(href: str) -> bool:
    return not href.startswith("#") and not _SCHEME.match(href)


def sections(blocks: list[Block]) -> tuple[dict[str, list[Block]], list[tuple[str, int]]]:
    """Split top-level blocks by level-two heading. Also return every level-two heading in order."""
    found: dict[str, list[Block]] = {}
    order: list[tuple[str, int]] = []
    current: list[Block] | None = None
    for block in blocks:
        if block.kind == "heading" and block.level <= 2:
            current = None
            if block.level == 2:
                order.append((block.text, block.line))
                current = found.setdefault(block.text, [])
        elif current is not None:
            current.append(block)
    return found, order


def item_links(item: list[Block]) -> list[str]:
    """Links written directly in a list item, not in any list nested inside it."""
    return [href for block in item if block.kind == "paragraph" for href in block.links]


def _blocks(tokens, index, close, offset):
    out: list[Block] = []
    while index < len(tokens):
        token = tokens[index]
        line = token.map[0] + 1 + offset if token.map else 0
        if close and token.type == close:
            return out, index + 1
        if token.type == "heading_open":
            out.append(Block("heading", line, level=int(token.tag[1]), text=tokens[index + 1].content.strip()))
            index += 3
        elif token.type == "paragraph_open":
            inline = tokens[index + 1]
            hrefs = [str(c.attrGet("href")) for c in inline.children or [] if c.type == "link_open"]
            out.append(Block("paragraph", line, text=inline.content, links=hrefs))
            index += 3
        elif token.type in ("bullet_list_open", "ordered_list_open"):
            items, index = _items(tokens, index + 1, token.type.replace("_open", "_close"), offset)
            out.append(Block("list", line, items=items, level=1 if token.type.startswith("ordered") else 0))
        elif token.type == "blockquote_open":
            _, index = _blocks(tokens, index + 1, "blockquote_close", offset)
        else:
            index += 1
    return out, index


def _items(tokens, index, close, offset):
    items = []
    while tokens[index].type != close:
        if tokens[index].type == "list_item_open":
            item, index = _blocks(tokens, index + 1, "list_item_close", offset)
            items.append(item)
        else:
            index += 1
    return items, index + 1
