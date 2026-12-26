# Watch Them Evaporate Together — make.fun entry.
#
# One family-friendly line for the shared coffee machine, after someone
# left two drops in the pot: a thank-you, a calendar invite for fourteen
# coworkers to watch those drops evaporate together, and the politest
# possible request for a fresh pot. TOURNAMENT.md records the ten
# variants this line beat in a blind head-to-head bracket.
#
# The bounty gate is UTF-8 text of 1 to 180 characters, not only white
# space. This program checks that gate itself before writing — a single
# non-blank line, well inside the limit — writes entry.txt directly,
# sets mode 0644, then reads the file back and proves the bytes on disk
# are exactly the line plus its trailing newline, so a torn or swapped
# write can never pass silently. Standard library only, fully offline.
#
# Run it:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.txt)
#          OUTPUT_DIR=out python3 main.py           (same, fallback name)
# With neither set, it writes /output/entry.txt.

import os
import sys
from pathlib import Path

LINE = (
    "Thank you for leaving two drops — I've sent a calendar invite so "
    "all fourteen of us can watch them evaporate together. "
    "A fresh pot would be lovely."
)
MAX_CHARS = 180  # bounty gate


def check_gate(line: str) -> None:
    """Refuse to write anything that would fail the bounty gate."""
    if not line.strip():
        raise SystemExit("entry line is blank")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry must be a single line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise SystemExit(
            f"entry line is {len(line)} characters, outside 1-{MAX_CHARS}"
        )
    line.encode("utf-8")  # raises if the line is not encodable as UTF-8


def resolve_output_path() -> Path:
    """MAKEFUN_OUTPUT_DIR wins, then OUTPUT_DIR, then /output."""
    out_dir = (
        os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
        or os.environ.get("OUTPUT_DIR", "").strip()
        or "/output"
    )
    return Path(out_dir) / "entry.txt"


def write_entry(line: str) -> Path:
    """Write the line directly, chmod 0644, then verify the disk bytes."""
    out_path = resolve_output_path()
    payload = (line + "\n").encode("utf-8")
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(payload)
        os.chmod(out_path, 0o644)
    except OSError as exc:
        raise SystemExit(f"could not write {out_path}: {exc}") from exc
    if out_path.read_bytes() != payload:
        raise SystemExit(f"{out_path} on disk does not match the entry line")
    return out_path


def main() -> int:
    try:
        check_gate(LINE)
    except UnicodeEncodeError as exc:
        print(f"error: entry line is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    entry_path = write_entry(LINE)
    print(f"wrote {entry_path} ({len(LINE)} chars): {LINE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
