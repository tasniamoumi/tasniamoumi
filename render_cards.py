#!/usr/bin/env python3
"""Render the profile README cards as self-contained animated SVGs.

Usage:
    python3 render_cards.py            # animated cards
    STATIC=1 python3 render_cards.py   # final frame only (for screenshots)

Reads:   data/contributions.json, data/repos.json, assets/portrait.(jpg|png) [optional]
Writes:  cards/*.svg

Everything works inside an <img> tag: inline <style> with @keyframes, SMIL
<animate> elements, and fonts subset with pyftsubset and embedded as WOFF
data URIs. All motion is disabled under prefers-reduced-motion.
"""
from __future__ import annotations

import base64
import datetime as dt
import html
import io
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cards"
DATA = ROOT / "data"
FONTS = ROOT / "assets" / "fonts"
STATIC = os.environ.get("STATIC", "") not in ("", "0", "false")

# ---------------------------------------------------------------- content
LOGIN = "tasniamoumi"
NAME = "Tasnia Haque Moumi"
TAGLINE = "Software engineer building backends and integrations for real businesses."
SUBLINE = "Kuala Lumpur · open to remote roles"

TILES = [
    # label, sub, glyph
    ("LinkedIn", "linkedin.com/in/tasniamoumi", "in"),
    ("Email", "say hello", "@"),
    ("Portfolio", "in progress", "↗"),
]

# Curated blurbs; stars / language / last push are refreshed by the Action.
FEATURED = [
    {
        "name": "faunabehav-backend",
        "blurb": "FastAPI + Supabase backend for wildlife camera events: risk scoring, deterrence actions, alerts and dashboard data.",
    },
    {
        "name": "procuremind-ai-mvp",
        "blurb": "Prompt-based procurement decision-support MVP on Microsoft Foundry: demand validation, supplier ranking, risk alerts, human approval.",
    },
    {
        "name": "ai-customer-guardian-mvp",
        "blurb": "After-sales support MVP on Microsoft Foundry: troubleshooting flows, sentiment detection, case logging and escalation.",
    },
]

# ---------------------------------------------------------------- palette
C = dict(
    bg="#140910",
    card="#1B0D16",
    card2="#25121F",
    line="#3A1B2D",
    text="#FFF0F6",
    muted="#C79BB0",
    accent="#FF6FA5",
    accent2="#FFB3D1",
    levels=["#2A1421", "#5A1F3D", "#9C2D63", "#E0498A", "#FF8FBF"],
)
W = 900  # full-width card viewBox width

LANG_COLORS = {
    "Python": "#3572A5", "JavaScript": "#F1E05A", "TypeScript": "#3178C6",
    "HTML": "#E34C26", "CSS": "#563D7C", "Shell": "#89E051", "Jupyter Notebook": "#DA5B0B",
}

# ---------------------------------------------------------------- fonts
_font_cache: dict[tuple[str, str], str] = {}


def subset_font(file: str, text: str) -> str:
    """Return a base64 WOFF of `file` containing only the glyphs in `text`."""
    chars = "".join(sorted(set(text) | set(" .,:-–·/@()+0123456789")))
    key = (file, chars)

    if key in _font_cache:
        return _font_cache[key]

    tmp = ROOT / "cards" / f".{file}.woff"

    subprocess.run(
        [
            sys.executable,
            "-m",
            "fontTools.subset",
            str(FONTS / file),
            f"--text={chars}",
            "--flavor=woff",
            "--no-hinting",
            "--desubroutinize",
            "--layout-features=kern,liga,tnum",
            f"--output-file={tmp}",
        ],
        check=True,
        capture_output=True,
    )

    data = base64.b64encode(tmp.read_bytes()).decode()
    tmp.unlink()

    _font_cache[key] = data
    return data

