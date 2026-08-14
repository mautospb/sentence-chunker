"""Sentence-aware overlapping text chunker."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Sequence

_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")


def split_sentences(text: str) -> list[str]:
    """Split text into trimmed sentences using a punctuation heuristic."""
    if not text.strip():
        return []
    parts = _SENTENCE_BREAK.split(text.strip())
    return [part.strip() for part in parts if part.strip()]


def _validate(size: int, overlap: int) -> None:
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0:
        raise ValueError("overlap must be non-negative")
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")


def _suffix_start(sentences: Sequence[str], start: int, end: int, overlap: int) -> int:
    """Return the first sentence index for the overlap suffix."""
    if overlap <= 0:
        return end
    next_start = end
    length = 0
    cursor = end - 1
    while cursor >= start:
        addition = len(sentences[cursor]) + (1 if cursor < end - 1 else 0)
        if length + addition > overlap:
            break
        length += addition
        next_start = cursor
        cursor -= 1
    if next_start <= start:
        return end
    return next_start


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    """Pack sentences into overlapping chunks no larger than size when possible."""
    _validate(size, overlap)
    sentences = split_sentences(text)
    if not sentences:
        return []

    chunks: list[str] = []
    start = 0
    total = len(sentences)
    while start < total:
        end = start
        length = 0
        while end < total:
            sentence = sentences[end]
            addition = len(sentence) + (1 if end > start else 0)
            if end > start and length + addition > size:
                break
            length += addition
            end += 1
        chunks.append(" ".join(sentences[start:end]))
        if end >= total:
            break
        start = _suffix_start(sentences, start, end, overlap)
        if start >= end:
            start = end
    return chunks


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        prog="chunker",
        description="Split text into overlapping chunks on sentence boundaries.",
    )
    parser.add_argument("path", type=Path, help="UTF-8 text file, or - for stdin")
    parser.add_argument("--size", type=int, default=1200, help="maximum chunk characters")
    parser.add_argument("--overlap", type=int, default=150, help="target overlap characters")
    parser.add_argument("--json", action="store_true", help="print a JSON array")
    return parser


def read_text(path: Path) -> str:
    """Read UTF-8 text from a path or stdin when path is '-'."""
    if str(path) == "-":
        return sys.stdin.read()
    return path.read_text(encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        text = read_text(args.path)
        chunks = chunk_text(text, args.size, args.overlap)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(chunks, ensure_ascii=False, indent=2))
    else:
        for number, chunk in enumerate(chunks, start=1):
            print(f"--- chunk {number} ---")
            print(chunk)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
