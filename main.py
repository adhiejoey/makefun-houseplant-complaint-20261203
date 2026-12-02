#!/usr/bin/env python3
"""Publish the houseplant's one-line complaint.

The complaint lives in entry.txt next to this file. This script
reads it, checks it against the bounty gate -- UTF-8 text of 1 to
140 characters, exactly one line, no leading or trailing
whitespace, and no more than twenty words -- and copies it byte
for byte into the grader's output directory (MAKEFUN_OUTPUT_DIR,
or /output when that is unset).

Standard library only.
"""

import os
import sys
from pathlib import Path

# The bounty caps a complaint at one hundred and forty characters.
CHAR_LIMIT = 140

# The complaint is a single line, so it gets a word cap as well.
WORD_LIMIT = 20


def complain(message):
    """Report a problem on stderr and hand back a failing status."""
    print(f"houseplant: {message}", file=sys.stderr)
    return 1


def read_complaint(folder):
    """Return (raw bytes, decoded text) for entry.txt, or (None, None)."""
    path = folder / "entry.txt"
    try:
        blob = path.read_bytes()
    except OSError as exc:
        complain(f"cannot read {path}: {exc}")
        return None, None
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError as exc:
        complain(f"entry.txt is not valid UTF-8: {exc}")
        return None, None
    return blob, text


def check_complaint(text):
    """Check the complaint against the gate; 0 means it passes."""
    if text.strip() == "":
        return complain("complaint is empty or only whitespace")
    if len(text) > CHAR_LIMIT:
        return complain(
            f"complaint is {len(text)} characters, over the "
            f"{CHAR_LIMIT}-character limit"
        )
    if text != text.strip():
        return complain("complaint must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        return complain("complaint must be exactly one line")
    if "\t" in text:
        return complain("complaint must not contain tab characters")
    if text[-1] not in ".!?":
        return complain("complaint must end with sentence punctuation")
    word_count = len(text.split())
    if word_count > WORD_LIMIT:
        return complain(
            f"complaint is {word_count} words, over the "
            f"{WORD_LIMIT}-word limit"
        )
    return 0


def hand_over(blob, text):
    """Copy the complaint bytes into the output directory, then verify."""
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_bytes(blob)
    except OSError as exc:
        return complain(f"cannot write output: {exc}")
    if target.read_bytes() != blob:
        return complain("output file does not match entry.txt")
    print(f"houseplant: wrote {len(text.split())}-word complaint to {target}")
    return 0


def run():
    folder = Path(__file__).resolve().parent
    blob, text = read_complaint(folder)
    if blob is None:
        return 1
    if check_complaint(text) != 0:
        return 1
    return hand_over(blob, text)


if __name__ == "__main__":
    raise SystemExit(run())
