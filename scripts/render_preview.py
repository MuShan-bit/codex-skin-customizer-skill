#!/usr/bin/env python3
"""Render an SVG preview for a Codex skin theme."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


PRESETS = {
    "matcha-notebook": {
        "label": "Matcha Notebook",
        "paper": "#fbfff6",
        "paper_soft": "#f4faee",
        "sidebar": "#eef8e8",
        "surface": "#fffffb",
        "ink": "#243323",
        "muted": "#65745c",
        "accent": "#58783f",
        "border": "#7da064",
        "texture": "ruled",
    },
    "sakura-paper": {
        "label": "Sakura Paper",
        "paper": "#fff8f8",
        "paper_soft": "#fff1f3",
        "sidebar": "#fdecef",
        "surface": "#fffdfb",
        "ink": "#392c30",
        "muted": "#80666d",
        "accent": "#c66b7d",
        "border": "#d99aaa",
        "texture": "ruled",
    },
    "ocean-glass": {
        "label": "Ocean Glass",
        "paper": "#f4fbfb",
        "paper_soft": "#edf8f7",
        "sidebar": "#e5f5f3",
        "surface": "#fbffff",
        "ink": "#203438",
        "muted": "#60777a",
        "accent": "#3d8f92",
        "border": "#7bb9b9",
        "texture": "grid",
    },
    "graphite-pro": {
        "label": "Graphite Pro",
        "paper": "#f7f7f4",
        "paper_soft": "#f0f0eb",
        "sidebar": "#ecece7",
        "surface": "#fffffb",
        "ink": "#252722",
        "muted": "#6b6f64",
        "accent": "#636a57",
        "border": "#9b9f94",
        "texture": "none",
    },
    "midnight-terminal": {
        "label": "Midnight Terminal",
        "paper": "#111a12",
        "paper_soft": "#152016",
        "sidebar": "#0d150e",
        "surface": "#1a2718",
        "ink": "#e8f4df",
        "muted": "#a8b99c",
        "accent": "#8fb661",
        "border": "#a8cf7a",
        "texture": "dots",
    },
}


def load_theme(args: argparse.Namespace) -> dict[str, str]:
    if args.spec:
        theme = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    else:
        theme = dict(PRESETS[args.preset])
        theme["name"] = args.preset
    defaults = PRESETS["matcha-notebook"]
    merged = {**defaults, **theme}
    merged.setdefault("label", merged.get("name", "Custom Theme"))
    return merged


def texture_def(theme: dict[str, str]) -> str:
    kind = theme.get("texture", "none")
    line = theme["border"]
    if kind == "ruled":
        return f'<pattern id="texture" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M0 23.5H24" stroke="{line}" opacity=".24"/></pattern>'
    if kind == "grid":
        return f'<pattern id="texture" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M27.5 0V28M0 27.5H28" stroke="{line}" opacity=".18"/></pattern>'
    if kind == "dots":
        return f'<pattern id="texture" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{line}" opacity=".28"/></pattern>'
    return '<pattern id="texture" width="24" height="24" patternUnits="userSpaceOnUse"></pattern>'


def render(theme: dict[str, str]) -> str:
    label = html.escape(theme["label"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="960" viewBox="0 0 1440 960">
  <defs>
    {texture_def(theme)}
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="16" stdDeviation="20" flood-color="#203010" flood-opacity=".14"/>
    </filter>
  </defs>
  <rect width="1440" height="960" fill="{theme['sidebar']}"/>
  <rect x="0" y="0" width="1440" height="960" fill="url(#texture)" opacity=".8"/>
  <rect x="48" y="48" width="1344" height="864" rx="28" fill="{theme['paper']}" filter="url(#shadow)"/>
  <rect x="48" y="48" width="1344" height="864" rx="28" fill="url(#texture)" opacity=".9"/>
  <rect x="48" y="48" width="292" height="864" rx="28" fill="{theme['sidebar']}"/>
  <rect x="339" y="72" width="1" height="816" fill="{theme['border']}" opacity=".45"/>
  <text x="88" y="116" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="28" font-weight="700">Codex</text>
  <text x="88" y="154" fill="{theme['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="15">{label}</text>
  <rect x="80" y="204" width="220" height="42" rx="12" fill="{theme['accent']}" opacity=".16"/>
  <text x="104" y="230" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="15" font-weight="600">Current task</text>
  <rect x="80" y="266" width="210" height="34" rx="10" fill="{theme['paper_soft']}"/>
  <rect x="80" y="316" width="190" height="34" rx="10" fill="{theme['paper_soft']}" opacity=".75"/>
  <rect x="392" y="96" width="928" height="82" rx="18" fill="{theme['surface']}" stroke="{theme['border']}" stroke-opacity=".32"/>
  <text x="428" y="132" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="24" font-weight="700">Theme preview</text>
  <text x="428" y="158" fill="{theme['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="14">Preview first. Confirm before resource edits.</text>
  <rect x="392" y="220" width="720" height="132" rx="18" fill="{theme['surface']}" stroke="{theme['border']}" stroke-opacity=".32"/>
  <text x="428" y="260" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="18" font-weight="650">Assistant</text>
  <text x="428" y="294" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="16">I prepared a safe Codex skin package with backup and rollback.</text>
  <text x="428" y="322" fill="{theme['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="14">The final package is only created after confirmation.</text>
  <rect x="520" y="414" width="720" height="104" rx="18" fill="{theme['accent']}" opacity=".12" stroke="{theme['accent']}" stroke-opacity=".24"/>
  <text x="556" y="454" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="18" font-weight="650">User</text>
  <text x="556" y="486" fill="{theme['ink']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="16">Use this style for Codex.</text>
  <rect x="392" y="724" width="928" height="92" rx="24" fill="{theme['surface']}" stroke="{theme['border']}" stroke-opacity=".45"/>
  <text x="432" y="780" fill="{theme['muted']}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" font-size="17">Ask Codex anything...</text>
  <circle cx="1268" cy="770" r="24" fill="{theme['accent']}"/>
  <path d="M1258 770h20m-8-8 8 8-8 8" stroke="{theme['surface']}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a Codex skin preview SVG.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--preset", choices=sorted(PRESETS), help="Preset theme name")
    group.add_argument("--spec", help="JSON file containing a custom theme spec")
    parser.add_argument("--out", required=True, help="Output SVG path")
    args = parser.parse_args()

    theme = load_theme(args)
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(theme), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
