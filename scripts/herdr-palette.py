#!/usr/bin/env python3
"""Swap the color palette of a herdr config.toml in place, then reload herdr.

  herdr-palette.py phosphor            # live config (~/.config/herdr/config.toml)
  herdr-palette.py dusk path/to/config.toml ...

Every palette fills the same roles. Whatever palette the file uses now, each role's color is
replaced with the chosen palette's color for that role, so palettes can be swapped back and forth.
Colors within one palette must be distinct for that to work.
"""
import os
import re
import subprocess
import sys

ROLES = ["panel", "sidebar", "active_row", "selection", "surface0", "surface1", "surface_dim",
         "overlay0", "overlay1", "text", "subtext0", "accent", "mauve", "green", "yellow", "red",
         "blue", "teal", "peach", "pink", "bar_empty"]

PALETTES = {
    # synthwave: night purple, hot pink, sunset orange, mint, cyan
    "dusk": ["#120a1f", "#160d26", "#2b1446", "#3a1d5c", "#241638", "#2f1d48", "#1b1030",
             "#5a4878", "#8b7aa8", "#f2e9ff", "#b8a6d9", "#ff4fd8", "#b967ff", "#72f1b8", "#fede5d", "#fe4450",
             "#6e8bff", "#36f9f6", "#ff8b39", "#ff7edb", "#3a2a55"],
    # green phosphor CRT, a Pip-Boy style monochrome; amber and orange kept for warnings
    "phosphor": ["#050a05", "#071007", "#0f2a12", "#164a1c", "#0c1f0e", "#123016", "#091509",
                 "#2f6b36", "#4f9a58", "#b6ffb0", "#7fd486", "#41ff6b", "#2bd94f", "#d4ffcc", "#c8ff66", "#ff6b3d",
                 "#33cc66", "#5cffa8", "#ffb641", "#8cff9e", "#1c3a20"],
    # amber monochrome terminal
    "amber": ["#0d0800", "#120b00", "#2e1c00", "#4a2e00", "#1f1400", "#2b1b00", "#170f00",
              "#6b4a12", "#a8782a", "#ffd9a0", "#d9a860", "#ffb000", "#e69500", "#fff0c8", "#ffe066", "#ff5533",
              "#cc8400", "#ffc94d", "#ff9a3c", "#ffcf80", "#3a2808"],
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in PALETTES:
        sys.exit(f"usage: {os.path.basename(sys.argv[0])} {{{'|'.join(PALETTES)}}} [config.toml ...]")
    target = dict(zip(ROLES, PALETTES[sys.argv[1]]))
    files = sys.argv[2:] or [os.path.expanduser("~/.config/herdr/config.toml")]
    lookup = {hexval.lower(): role for pal in PALETTES.values() for role, hexval in zip(ROLES, pal)}
    for path in files:
        text = open(path, encoding="utf-8").read()
        text = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: target.get(lookup.get(m.group(0).lower()), m.group(0)), text)
        text = re.sub(r"^# palette: \w+", f"# palette: {sys.argv[1]}", text, flags=re.M)
        open(path, "w", encoding="utf-8").write(text)
        print(f"{path}: {sys.argv[1]}")
    subprocess.run(["herdr", "server", "reload-config"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
