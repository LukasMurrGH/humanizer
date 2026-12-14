#!/usr/bin/env python3
"""Count German AI-writing signals in text files so rewrites can be compared with human samples.

Usage: python3 tests/german_patterns.py draft.md rewrite.md human.md

The counts are signals for comparing groups of texts, not proof that one text is AI-written.
"""

from __future__ import annotations

import re
import statistics
import sys
from pathlib import Path

PATTERNS = {
    "Erstens/Zweitens": r"\b(?:Erstens|Zweitens|Drittens)\b",
    "label paragraphs": r"(?m)^\s*[A-ZÄÖÜ][\wäöüß-]+(?: [\wäöüß-]+)?:\s",
    "announced structure": r"im Überblick|folgende[nr]? (?:Tipps|Punkte)|verdienen besondere Aufmerksamkeit|Diese Tipps|lautet:",
    "closing tribute": r"leistet [^.]* Beitrag|Grundlage für weitere|Wer diese [^.]* beachtet|profitieren",
    "not only … but": r"nicht nur\b[^.]*\bsondern",
    "sentence-initial connector": r"(?:^|[.!?]\s+)(?:Darüber hinaus|Des Weiteren|Zudem|Ferner|Nichtsdestotrotz)\b",
    "English quote marks": r"[\"“”]",
}
ABBREVIATIONS = r"\b(?:z|u|d|bzw|ca|etc|usw|Nr|Str|vgl|ggf|bspw|evtl|inkl|Dr|Prof)\.(?:\s?[a-zä]\.)?"


def sentences(text: str) -> list[str]:
    flat = re.sub(ABBREVIATIONS, "ABK", re.sub(r"\s+", " ", text))
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ„\"»0-9])", flat)
    return [part for part in parts if len(part.split()) > 1]


def measure(path: Path) -> dict[str, float]:
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    words = max(len(re.findall(r"[A-Za-zÄÖÜäöüß]+", text)), 1)
    lengths = [len(sentence.split()) for sentence in sentences(text)] or [0]
    result = {name: len(re.findall(pattern, text)) for name, pattern in PATTERNS.items()}
    result["words per sentence"] = round(statistics.mean(lengths), 1)
    result["colons per 1000 words"] = round(1000 * len(re.findall(r":(?!//)", text)) / words, 1)
    paragraphs = [part for part in re.split(r"\n\s*\n", text.strip()) if len(part.split()) > 5]
    sizes = [len(part.split()) for part in paragraphs] or [0]
    result["paragraph length spread"] = round(statistics.pstdev(sizes) / max(statistics.mean(sizes), 1), 2)
    result["imperative paragraph openings"] = sum(bool(re.match(r"\s*\w+en Sie\b", part)) for part in paragraphs)
    return result


def main(paths: list[str]) -> None:
    if not paths:
        raise SystemExit(__doc__)
    rows = {path: measure(Path(path)) for path in paths}
    columns = list(next(iter(rows.values())))
    print("| File | " + " | ".join(columns) + " |")
    print("|---" * (len(columns) + 1) + "|")
    for path, row in rows.items():
        print(f"| {Path(path).name} | " + " | ".join(str(row[column]) for column in columns) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
