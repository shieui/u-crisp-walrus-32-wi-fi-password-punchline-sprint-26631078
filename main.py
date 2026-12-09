#!/usr/bin/env python3
"""Wi-Fi Password Punchline Sprint entry.

Writes one one-line Wi-Fi password punchline to /output/entry.txt
(or $MAKEFUN_OUTPUT_DIR/entry.txt when that variable is set).
Pure Python standard library, deterministic: the same text every run.
The entry text is validated against the gate (1-140 chars, one line,
no surrounding whitespace) and the written file is read back and
checked byte-for-byte before the program exits.
"""

import os
import sys

ENTRY = (
    "Our Wi-Fi password is 32 random characters. I framed it above the "
    "router \u2014 and I still photograph it every time a guest asks."
)

MAX_CHARS = 140


def _validate(text: str) -> None:
    """Fail loudly on any entry text that would fail the gate."""
    if not isinstance(text, str):
        raise TypeError("entry must be a str, got %s" % type(text).__name__)
    if not text.strip():
        raise ValueError("entry must not be blank or whitespace only")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(
            "entry is %d chars, over the %d-char gate" % (len(text), MAX_CHARS)
        )
    text.encode("utf-8")  # raises UnicodeEncodeError on unencodable text


def _output_dir() -> str:
    """Honor MAKEFUN_OUTPUT_DIR when set, else the standard /output."""
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip() or "/output"
    if not os.path.isabs(out):
        raise ValueError("MAKEFUN_OUTPUT_DIR must be an absolute path: %r" % out)
    return out


def main() -> int:
    _validate(ENTRY)
    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    payload = ENTRY.encode("utf-8")
    with open(path, "wb") as f:
        f.write(payload)
    # Read back and verify byte identity before exiting.
    with open(path, "rb") as f:
        written = f.read()
    if written != payload:
        print("ERROR: wrote %d bytes but read back %d" % (len(payload), len(written)),
              file=sys.stderr)
        return 1
    if written.decode("utf-8") != ENTRY:
        print("ERROR: read-back text differs from entry", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
