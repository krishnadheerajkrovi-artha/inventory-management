#!/usr/bin/env python3
"""Static checks for a finished Vue SaaS redesign.

Usage: check_redesign.py <client-dir>
Exits 1 if a hard check fails. Hardcoded color counts are reported, not enforced.
"""
import re
import sys
from pathlib import Path

HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
# Common emoji and pictograph ranges
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆✅]")
SOURCE_SUFFIXES = {".vue", ".js", ".ts", ".css"}


def source_files(src: Path):
    return [p for p in src.rglob("*") if p.suffix in SOURCE_SUFFIXES and p.is_file()]


def main(client_dir: str) -> int:
    src = Path(client_dir) / "src"
    if not src.is_dir():
        print(f"FAIL  no src directory under {client_dir}")
        return 1

    failures = 0
    files = source_files(src)

    tokens = [p for p in files if p.name == "tokens.css"]
    if tokens:
        print(f"PASS  tokens file: {tokens[0].relative_to(client_dir)}")
    else:
        print("FAIL  no tokens.css found")
        failures += 1

    sidebars = [p for p in files if p.suffix == ".vue" and "sidebar" in p.name.lower()]
    if sidebars:
        print(f"PASS  sidebar component: {sidebars[0].relative_to(client_dir)}")
    else:
        print("FAIL  no sidebar component found")
        failures += 1

    root = next((p for p in files if p.name == "App.vue"), None)
    if root and sidebars:
        text = root.read_text(encoding="utf-8")
        if sidebars[0].stem in text:
            print("PASS  App.vue uses the sidebar")
        else:
            print("FAIL  App.vue does not reference the sidebar component")
            failures += 1

    emoji_hits = []
    for p in files:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if EMOJI.search(line):
                emoji_hits.append(f"{p.relative_to(client_dir)}:{n}")
    if emoji_hits:
        print(f"FAIL  emoji found ({len(emoji_hits)}): " + ", ".join(emoji_hits[:5]))
        failures += 1
    else:
        print("PASS  no emoji in source")

    # Hardcoded colors outside the tokens file (report only)
    counts = {}
    for p in files:
        if p.name == "tokens.css":
            continue
        n = len(HEX.findall(p.read_text(encoding="utf-8")))
        if n:
            counts[p.relative_to(client_dir)] = n
    total = sum(counts.values())
    print(f"INFO  hardcoded hex colors outside tokens: {total}")
    for path, n in sorted(counts.items(), key=lambda kv: -kv[1])[:8]:
        print(f"        {n:4d}  {path}")

    print("Done." if not failures else f"{failures} check(s) failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
