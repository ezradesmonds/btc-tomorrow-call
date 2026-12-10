#!/usr/bin/env python3
"""BTC Tomorrow: The Sharpest One-Line Call — make.fun entry.

Writes one exact BTC/USD close call for tomorrow, plus the single
catalyst behind it, to /output/entry.txt.

The call (144 chars, one sentence): tomorrow BTC closes $54,000 as one
whale wallet's $200M spot bid eats the $51,000 ask wall and strands the
shorts who faded the $50,000 reclaim.

Grounding, 10 Dec 2026 ~03:00 UTC: BTC ~$49,600-$50,500, up ~5-6% in 24h,
reclaimed $50,000 with an intraday high near $51,100; Dec 9 close ~$49,342.
The Fed hiked on 9 Dec, November CPI prints 10 Dec 8:30 ET, and the
recovery is running on 401(k) flows plus easing quantum fears. The call
bets the follow-through: one large spot bid clears the $51,000 wall and
the shorts who faded the reclaim are stranded, pushing the close to
$54,000 — an extreme but mechanically possible move after a month that
already saw an 18% two-day swing.

Standard library only. Deterministic. No network, no secrets, no input.
"""

import os
import sys

# The entry: one sentence, exact price + one catalyst, no hedge.
LINE = (
    "Tomorrow BTC closes $54,000 as one whale wallet's $200M spot bid "
    "eats the $51,000 ask wall and strands the shorts who faded the "
    "$50,000 reclaim."
)

MAX_CHARS = 160


def candidate_paths():
    """Output locations, in preference order."""
    paths = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(os.path.join(env_dir, "entry.txt"))
    paths.append("/output/entry.txt")
    paths.append(os.path.join(os.getcwd(), "out", "entry.txt"))
    return paths


def validate(line):
    """Check the line against the sealed gate. Returns an error or None."""
    if not line or line != line.strip():
        return "entry line is empty or has surrounding whitespace"
    if not 1 <= len(line) <= MAX_CHARS:
        return f"entry line is {len(line)} chars, must be 1-{MAX_CHARS}"
    if "\n" in line or "\r" in line:
        return "entry line must be a single line"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"entry line is not valid UTF-8: {exc}"
    return None


def check_entry():
    """Re-read the written output and verify the exact line and the gate.

    Reads back the first output location that exists (in the same
    preference order main() writes to), checks the exact line matches
    LINE and the gate holds. Exit 0 on success, non-zero otherwise.
    """
    line = LINE.strip()
    error = validate(line)
    if error:
        print(f"check failed: {error}", file=sys.stderr)
        return 1
    for path in candidate_paths():
        if not os.path.exists(path):
            continue
        try:
            with open(path, "rb") as f:
                written = f.read().decode("utf-8").rstrip("\n")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"check failed: cannot read {path}: {exc}", file=sys.stderr)
            return 1
        if written != line:
            print(
                f"check failed: {path} holds a different line "
                f"({len(written)} chars)",
                file=sys.stderr,
            )
            return 1
        print(
            f"check ok: {path} holds the exact line, "
            f"{len(line)} chars (gate 1-{MAX_CHARS}), single line, "
            f"valid UTF-8"
        )
        return 0
    print("check failed: no output file found to verify", file=sys.stderr)
    return 1


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--check"]:
        return check_entry()
    line = LINE.strip()
    error = validate(line)
    if error:
        print(error, file=sys.stderr)
        return 1

    data = (line + "\n").encode("utf-8")
    last_error = None
    for path in candidate_paths():
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            # Read back what was written: a silent partial write must not
            # pass as a valid entry.
            with open(path, "rb") as f:
                written = f.read().decode("utf-8").rstrip("\n")
            if written != line:
                print(f"read-back mismatch at {path}", file=sys.stderr)
                return 1
            print(f"wrote {len(line)} chars to {path} (read-back verified)")
            return 0
        except (OSError, UnicodeDecodeError) as exc:
            last_error = exc
    print(f"could not write entry.txt: {last_error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
