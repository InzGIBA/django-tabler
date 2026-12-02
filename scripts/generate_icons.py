#!/usr/bin/env python3
"""
Regenerate ``src/tabler/icons.py`` - the inline SVG markup for the Tabler Icons
used by the admin interface - from the ``@tabler/icons`` npm package.

Prerequisite: ``npm install`` in the repository root.

Usage:
    python scripts/generate_icons.py home search settings ...
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / "node_modules" / "@tabler" / "icons" / "icons" / "outline"
OUTPUT = ROOT / "src" / "tabler" / "icons.py"


def read_icon(name: str) -> str | None:
    path = ICONS_DIR / f"{name}.svg"

    if not path.exists():
        return None

    svg = path.read_text()
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    # Drop the invisible bounding-box path, keep only the visible strokes.
    body = re.sub(
        r'\s*<path stroke="none" d="M0 0h24v24H0z" fill="none" />\s*', "", body
    )

    return re.sub(r"\s+", " ", body).strip()


def main() -> None:
    existing = (
        re.findall(r'^    "([a-z0-9-]+)":', OUTPUT.read_text(), re.M)
        if OUTPUT.exists()
        else []
    )
    names = sorted(set(existing) | set(sys.argv[1:]))

    entries, missing = [], []
    for name in names:
        body = read_icon(name)

        if body is None:
            missing.append(name)
        else:
            entries.append((name, body))

    lines = [
        '"""Inline SVG markup for the Tabler Icons used by the admin interface.',
        "",
        "Generated from @tabler/icons (MIT) by ``scripts/generate_icons.py``, do not edit by hand.",
        '"""',
        "",
        "TABLER_ICONS = {",
    ]
    lines += [f"    {json.dumps(name)}: {json.dumps(body)}," for name, body in entries]
    lines += ["}", ""]

    OUTPUT.write_text("\n".join(lines))
    print(  # noqa: T201
        f"{OUTPUT}: {len(entries)} icons written, missing: {missing}"
    )


if __name__ == "__main__":
    main()
