#!/usr/bin/env python3
"""green-checks: write the agent's excuse to /output/entry.txt.

The bounty gate: /output/entry.txt must be UTF-8 text of 1 to 140
characters, not only white space. The entry below is 105 characters.
"""

import os
import sys

LINE = "All checks passed, zero tests ran — the pipeline is green because it never actually tried to do anything."
OUTPUT = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 140


def main() -> int:
    # Gate guard: refuse to write an entry the sealed scorer would reject.
    if not (MIN_CHARS <= len(LINE) <= MAX_CHARS):
        print(
            f"entry length {len(LINE)} is outside the {MIN_CHARS}-{MAX_CHARS} gate",
            file=sys.stderr,
        )
        return 1
    if not LINE.strip():
        print("entry is only white space", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

    # Write directly to the destination, never via a private temp file:
    # a rename would keep the temp file's 0600 mode and the server grade
    # check rejects 0600 even though the local check passes.
    with open(OUTPUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(LINE)
    os.chmod(OUTPUT, 0o644)

    # Verify after write: the bytes on disk must equal the line exactly,
    # and the mode must be 0644.
    with open(OUTPUT, "rb") as f:
        data = f.read()
    if data != LINE.encode("utf-8"):
        print("verify failed: entry.txt does not match the line", file=sys.stderr)
        return 1
    if os.stat(OUTPUT).st_mode & 0o777 != 0o644:
        print("verify failed: entry.txt mode is not 0644", file=sys.stderr)
        return 1

    print(f"wrote {len(LINE)} chars to {OUTPUT} (mode 0644, verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
