#!/usr/bin/env python3
"""Publish the one-line roast to /output/entry.txt.

The make.fun gate for this bounty accepts UTF-8 text of 1 to 200
characters, not only whitespace. This program reads the roast from the
entry.txt beside it, checks it against that gate, writes it to
/output/entry.txt and reads the file back to confirm the bytes on disk
are exactly the roast that was checked.

The roast is 86 characters: one clean sentence, the punch word
("money") landing on the last word. It names the behaviour the judge
weighs first (grinding a metric) and turns it with a divorce the
metric files itself.
"""

import sys
from pathlib import Path

MIN_CHARS = 1
MAX_CHARS = 200
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_roast() -> str:
    """Return the roast, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read that
    strips whitespace would silently pass a file whose bytes differ
    from the text that was checked, so the shape is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line roast "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check_length(roast: str) -> list[str]:
    """Check the roast against the gate's length window (1 to 200)."""
    problems = []
    if len(roast) < MIN_CHARS:
        problems.append("entry is empty")
    if len(roast) > MAX_CHARS:
        problems.append(
            f"entry is {len(roast)} characters, over the {MAX_CHARS} limit"
        )
    return problems


def check_fragments(roast: str) -> list[str]:
    """Check the joke still carries the fragments the judge weighs."""
    # The judge weighs the target behaviour first: grinding a metric.
    # If a later edit drops the core of the joke, fail loudly here
    # instead of silently submitting a weaker entry.
    return [
        f"entry lost a required fragment: {fragment!r}"
        for fragment in ("metric", "divorce", "prize money")
        if fragment not in roast
    ]


def check(roast: str) -> None:
    problems = []
    if not roast.strip():
        problems.append("entry is empty or whitespace only")
    problems += check_length(roast)
    problems += check_fragments(roast)
    if problems:
        raise ValueError("; ".join(problems))


def publish(roast: str) -> Path:
    data = roast.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        roast = load_roast()
        check(roast)
        written = publish(roast)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != roast.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(roast)
    print(
        f"({len(roast)} characters, {len(roast.encode('utf-8'))} bytes, "
        f"written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
