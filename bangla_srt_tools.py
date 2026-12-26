"""Small tools for cleaning and fixing Bangla .srt subtitles.

Original, dependency-free utilities for video makers: shift subtitle
timing when audio and captions drift apart, convert English digits
in caption text to Bangla digits, strip HTML formatting tags, and
renumber cues after editing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = [
    "Cue", "clean_cues", "main", "merge_cues", "parse_srt",
    "render_srt", "shift_cues", "split_long_lines",
]
__version__ = "0.3.0"

_BANGLA_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
_TAG_RE = re.compile(r"<[^>]+>")
# Accept the timestamp shapes real tools emit: 1- or 2-digit hours
# and either a comma (SRT) or a dot before the milliseconds.
_TIME_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*"
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})"
)


@dataclass
class Cue:
    start_ms: int
    end_ms: int
    text: str


def _to_ms(hours: str, minutes: str, seconds: str, millis: str) -> int:
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def _format_ms(ms: int) -> str:
    ms = max(0, ms)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    seconds, millis = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def parse_srt(content: str) -> list[Cue]:
    """Parse .srt text into cues. Raises ValueError on bad timing."""
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", content.strip().lstrip("\ufeff"))
    for block in blocks:
        if not block.strip():
            continue
        lines = block.strip().splitlines()
        if lines and lines[0].strip().isdigit():
            lines = lines[1:]
        if not lines:
            continue
        match = _TIME_RE.search(lines[0])
        if not match:
            raise ValueError(f"invalid subtitle timing line: {lines[0]!r}")
        start = _to_ms(*match.groups()[:4])
        end = _to_ms(*match.groups()[4:])
        if end < start:
            raise ValueError(
                f"subtitle cue ends before it starts: {lines[0]!r}")
        cues.append(Cue(start, end, "\n".join(lines[1:]).strip()))
    return cues


def render_srt(cues: list[Cue]) -> str:
    """Render cues back to .srt text, renumbered from 1."""
    blocks = [
        f"{index}\n{_format_ms(cue.start_ms)} --> {_format_ms(cue.end_ms)}\n{cue.text}"
        for index, cue in enumerate(cues, start=1)
    ]
    return "\n\n".join(blocks) + "\n"


def shift_cues(cues: list[Cue], offset_ms: int) -> list[Cue]:
    """Move every cue by ``offset_ms`` (negative = earlier).

    Cues are clamped so no timestamp goes below zero.
    """
    return [
        Cue(max(0, cue.start_ms + offset_ms), max(0, cue.end_ms + offset_ms), cue.text)
        for cue in cues
    ]


def clean_cues(
    cues: list[Cue], *, bangla_digits: bool = True, strip_tags: bool = True
) -> list[Cue]:
    """Clean caption text: strip HTML tags and/or use Bangla digits.

    Timestamps are never changed, only the visible caption text.
    """
    cleaned = []
    for cue in cues:
        text = cue.text
        if strip_tags:
            text = _TAG_RE.sub("", text)
        if bangla_digits:
            text = text.translate(_BANGLA_DIGITS)
        cleaned.append(Cue(cue.start_ms, cue.end_ms, text.strip()))
    return [cue for cue in cleaned if cue.text]

def merge_cues(*cue_lists: list[Cue]) -> list[Cue]:
    """Merge several cue lists into one, sorted by start time."""
    merged = [cue for cues in cue_lists for cue in cues]
    return sorted(merged, key=lambda cue: (cue.start_ms, cue.end_ms))


def split_long_lines(cues: list[Cue], max_chars: int = 42) -> list[Cue]:
    """Wrap long caption lines for vertical video / small screens.

    Lines longer than ``max_chars`` are wrapped at word boundaries;
    timing is unchanged.
    """
    import textwrap

    if max_chars < 1:
        raise ValueError("max_chars must be at least 1")
    result = []
    for cue in cues:
        lines: list[str] = []
        for line in cue.text.splitlines():
            lines.extend(textwrap.wrap(line, width=max_chars) or [""])
        result.append(Cue(cue.start_ms, cue.end_ms, "\n".join(lines)))
    return result


def main(argv: list[str] | None = None) -> int:
    """CLI: ``bangla-srt-tools input.srt -o output.srt --shift 1.5``."""
    import argparse
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(
        prog="bangla-srt-tools",
        description="Clean and fix Bangla .srt subtitles.",
    )
    parser.add_argument("input", help="input .srt file")
    parser.add_argument("-o", "--output", help="output .srt file (default: stdout)")
    parser.add_argument(
        "--shift", type=float, default=0.0,
        help="shift all cues by this many seconds (negative = earlier)",
    )
    parser.add_argument(
        "--merge", metavar="FILE",
        help="merge another .srt file into the output, sorted by time",
    )
    parser.add_argument(
        "--split", type=int, metavar="CHARS",
        help="wrap caption lines longer than CHARS characters",
    )
    parser.add_argument(
        "--version", action="version",
        version=f"bangla-srt-tools {__version__}",
    )
    parser.add_argument(
        "--keep-english-digits", action="store_true",
        help="do not convert caption digits to Bangla digits",
    )
    parser.add_argument(
        "--keep-tags", action="store_true",
        help="do not strip HTML formatting tags from captions",
    )
    args = parser.parse_args(argv)
    try:
        cues = parse_srt(Path(args.input).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    cues = clean_cues(
        cues,
        bangla_digits=not args.keep_english_digits,
        strip_tags=not args.keep_tags,
    )
    if args.merge:
        try:
            extra = parse_srt(Path(args.merge).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        cues = merge_cues(cues, clean_cues(
            extra,
            bangla_digits=not args.keep_english_digits,
            strip_tags=not args.keep_tags,
        ))
    if args.split is not None:
        if args.split < 1:
            parser.error("--split must be at least 1")
        cues = split_long_lines(cues, args.split)
    if args.shift:
        cues = shift_cues(cues, round(args.shift * 1000))
    output = render_srt(cues)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
