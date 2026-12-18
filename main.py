#!/usr/bin/env python3
"""Write one beginner perfume recipe to /output/entry.txt.

The recipe is a small 30 g batch inspired by the publicly known notes
of Black Opium. Running this script validates the text (at most 1000
characters, no control characters), writes it plus a trailing newline
as UTF-8 to /output/entry.txt with mode 0644, reads it back to verify,
and prints it. Set ENTRY_OUTPUT_DIR to redirect the output directory
for local testing; if /output is not writable it falls back to
./output.
"""

import os
import sys
import unicodedata

RECIPE = """Midnight Coffee Vanilla - 30 g beginner batch, inspired by Black Opium's public notes.
Weigh into a clean glass bottle on a 0.01 g scale, base first:
Base: vanilla absolute 10% in alcohol 3.0 g, patchouli oil 0.9 g, cedarwood oil 0.6 g.
Heart: jasmine absolute 10% 2.4 g, orange blossom absolute 10% 1.8 g, coffee CO2 extract 1.2 g.
Top: pear aroma blend 0.6 g, pink pepper oil 0.3 g.
Add perfumer's alcohol 19.2 g (total 30.0 g). Cap and shake 1 minute until clear; if cloudy, rest overnight and shake again.
Macerate sealed in a cool dark cupboard 4 weeks, shaking gently weekly; coffee and vanilla round out, pepper softens. Rest 1 more week, filter through a coffee filter into a spray bottle, cure 3 days before first wear.
Safety: patch-test one dab on the inner elbow, wait 24 hours, stop if redness or itching occurs. Keep off broken skin and away from eyes, never ingest, keep from flames (flammable), and check each supplier's IFRA skin-use limit before wearing."""

MAX_CHARS = 1000
# The eight publicly known notes the recipe must cover, and the batch
# total the listed grams must add up to.
REQUIRED_NOTES = (
    "coffee",
    "vanilla",
    "jasmine",
    "orange blossom",
    "pear",
    "pink pepper",
    "patchouli",
    "cedar",
)
BATCH_GRAMS = 30.0
DEFAULT_OUTPUT_DIR = "/output"
FALLBACK_OUTPUT_DIR = os.path.join(".", "output")
OUTPUT_FILENAME = "entry.txt"
OUTPUT_MODE = 0o644


def validate(text):
    """Raise ValueError unless *text* is a clean recipe <= 1000 chars."""
    if not text:
        raise ValueError("recipe must not be empty")
    if text != text.strip():
        raise ValueError("recipe must not have leading/trailing whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(
            "recipe is %d chars, over the %d-char limit" % (len(text), MAX_CHARS)
        )
    for char in text:
        if char != "\n" and unicodedata.category(char) == "Cc":
            raise ValueError("recipe must not contain control characters")
    lowered = text.lower()
    missing = [note for note in REQUIRED_NOTES if note not in lowered]
    if missing:
        raise ValueError("recipe is missing notes: %s" % ", ".join(missing))
    return text


def verify_output(path, text):
    """Read the file back and confirm its bytes and permission bits."""
    with open(path, "rb") as handle:
        actual = handle.read()
    expected = (text + "\n").encode("utf-8")
    if actual != expected:
        raise IOError("written entry does not match the intended recipe")
    mode = os.stat(path).st_mode & 0o777
    if mode != OUTPUT_MODE:
        raise IOError("entry mode is %04o, expected %04o" % (mode, OUTPUT_MODE))


def write_entry(output_dir, text):
    """Write *text* + newline into output_dir/entry.txt at mode 0644."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, OUTPUT_FILENAME)
    data = (text + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, OUTPUT_MODE)
    try:
        os.fchmod(fd, OUTPUT_MODE)
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            view = view[written:]
    finally:
        os.close(fd)
    os.chmod(path, OUTPUT_MODE)
    return path


def main():
    text = validate(RECIPE)
    output_dir = os.environ.get("ENTRY_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    try:
        path = write_entry(output_dir, text)
    except PermissionError:
        path = write_entry(FALLBACK_OUTPUT_DIR, text)
    verify_output(path, text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
