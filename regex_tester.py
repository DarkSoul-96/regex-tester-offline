#!/usr/bin/env python3
"""Test regular expressions locally — never paste sensitive text into a website.

Built with AI assistance under Mohamed's (Dark Soul) supervision and review.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_TEXT_CHARS = 1_000_000

FLAG_MAP = {
    "i": re.IGNORECASE,
    "m": re.MULTILINE,
    "s": re.DOTALL,
    "x": re.VERBOSE,
    "a": re.ASCII,
}


def parse_flags(flags: str) -> int:
    """Turn a flag string like 'im' into re flag bits; reject unknown flags."""
    value = 0
    for ch in flags:
        if ch not in FLAG_MAP:
            raise ValueError(
                f"unknown flag {ch!r}; supported flags: {''.join(sorted(FLAG_MAP))}"
            )
        value |= FLAG_MAP[ch]
    return value


def compile_pattern(pattern: str, flags: str = "") -> re.Pattern[str]:
    try:
        return re.compile(pattern, parse_flags(flags))
    except re.error as exc:
        raise ValueError(f"invalid regex: {exc}") from exc


def find_matches(pattern: str, text: str, flags: str = "") -> list[dict]:
    """Return every match with span, groups and named groups."""
    if len(text) > MAX_TEXT_CHARS:
        raise ValueError(f"text too large (>{MAX_TEXT_CHARS} characters)")
    compiled = compile_pattern(pattern, flags)
    results = []
    for match in compiled.finditer(text):
        results.append(
            {
                "match": match.group(0),
                "start": match.start(),
                "end": match.end(),
                "groups": list(match.groups()),
                "named_groups": match.groupdict(),
            }
        )
    return results


def replace(pattern: str, replacement: str, text: str, flags: str = "") -> tuple[str, int]:
    """Preview a substitution; returns (new_text, number_of_replacements)."""
    if len(text) > MAX_TEXT_CHARS:
        raise ValueError(f"text too large (>{MAX_TEXT_CHARS} characters)")
    compiled = compile_pattern(pattern, flags)
    return compiled.subn(replacement, text)


def explain_flags(flags: str) -> list[str]:
    names = {
        "i": "i = ignore case | تجاهل حالة الأحرف",
        "m": "m = multiline (^/$ match line boundaries) | متعدد الأسطر",
        "s": "s = dot matches newline too | النقطة تشمل السطر الجديد",
        "x": "x = verbose (ignore whitespace in pattern) | تجاهل المسافات في النمط",
        "a": "a = ASCII-only matching | مطابقة ASCII فقط",
    }
    return [names[ch] for ch in flags if ch in names]


def read_text(args: argparse.Namespace) -> str:
    if args.file:
        return Path(args.file).read_text(encoding="utf-8")
    if args.text is not None:
        return args.text
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise ValueError("provide text, --file, or pipe text via stdin")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Test a regex offline: matches, groups and replace preview. "
        "اختبر تعبيرًا نمطيًا أوفلاين: المطابقات والمجموعات ومعاينة الاستبدال."
    )
    parser.add_argument("pattern", help="regular expression, e.g. r'\\d{4}-\\d{2}-\\d{2}'")
    parser.add_argument("text", nargs="?", help="text to test (or use --file / stdin)")
    parser.add_argument("--file", help="read text from this UTF-8 file")
    parser.add_argument("--flags", default="", help="any of: i m s x a")
    parser.add_argument("--replace", metavar="REPL", help="preview replacing matches with REPL (\\1, \\g<name> work)")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON output")
    args = parser.parse_args(argv)

    try:
        text = read_text(args)
        matches = find_matches(args.pattern, text, args.flags)
        replaced = None
        if args.replace is not None:
            replaced, count = replace(args.pattern, args.replace, text, args.flags)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        payload: dict = {"pattern": args.pattern, "flags": args.flags,
                         "match_count": len(matches), "matches": matches}
        if replaced is not None:
            payload["replaced_text"] = replaced
            payload["replacements"] = count
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for line in explain_flags(args.flags):
            print(line)
        print(f"{len(matches)} match(es) | مطابقة")
        for i, m in enumerate(matches, 1):
            print(f"[{i}] {m['match']!r} at {m['start']}:{m['end']}")
            if m["groups"]:
                print(f"    groups: {m['groups']}")
            if m["named_groups"]:
                print(f"    named: {m['named_groups']}")
        if replaced is not None:
            print(f"\nreplace preview ({count} replacement(s)) | معاينة الاستبدال:")
            print(replaced)
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
