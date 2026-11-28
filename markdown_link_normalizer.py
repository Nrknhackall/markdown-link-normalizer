"""Normalize local destinations in Markdown inline links and images."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

_LINK = re.compile(r"(?P<prefix>!?\[[^\]\n]*\]\()(?P<dest><[^>\n]*>|[^\s)]+)(?P<suffix>\))")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def normalize_destination(destination: str) -> str:
    """Normalize a local Markdown URL path while preserving its suffix."""
    wrapped = destination.startswith("<") and destination.endswith(">")
    value = destination[1:-1] if wrapped else destination
    parts = urlsplit(value)
    if parts.scheme or parts.netloc or value.startswith("/"):
        return destination
    path = parts.path.replace("\\", "/")
    segments = [segment for segment in path.split("/") if segment != "."]
    path = "/".join(segments)
    if path.startswith("../") or path == "..":
        path = "../" + "/".join(segment for segment in path[3:].split("/") if segment != ".") if path.startswith("../") else path
    normalized = path + (("?" + parts.query) if parts.query else "") + (("#" + parts.fragment) if parts.fragment else "")
    return f"<{normalized}>" if wrapped else normalized


def _normalize_prose(line: str) -> str:
    """Normalize links outside inline code spans."""
    chunks = re.split(r"(`+[^`]*`+)", line)
    for index in range(0, len(chunks), 2):
        chunks[index] = _LINK.sub(
            lambda match: match.group("prefix") + normalize_destination(match.group("dest")) + match.group("suffix"),
            chunks[index],
        )
    return "".join(chunks)


def normalize_markdown(text: str) -> str:
    """Normalize local inline-link paths; leave fenced code and labels intact."""
    output: list[str] = []
    fence_char: str | None = None
    fence_size = 0
    for line in text.splitlines(keepends=True):
        match = _FENCE.match(line)
        if fence_char is not None:
            output.append(line)
            if match and match.group(1)[0] == fence_char and len(match.group(1)) >= fence_size:
                fence_char = None
            continue
        if match:
            fence_char = match.group(1)[0]
            fence_size = len(match.group(1))
            output.append(line)
            continue
        output.append(_normalize_prose(line))
    return "".join(output)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Normalize local destinations in Markdown inline links and images.")
    parser.add_argument("file", help="UTF-8 Markdown file, or - for standard input")
    args = parser.parse_args(argv)
    try:
        text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"markdown-link-normalizer: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(normalize_markdown(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
