#!/usr/bin/env python3
"""Generate 7 clean, print-ready SVG figures for:
The "Pro Enough" Guide to Technical Writing & Presentations.

Run:
    python3 figures/make_figures.py
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

OUT = Path(__file__).resolve().parent

FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
INK = "#0f172a"
SLATE = "#475569"
MUTED = "#64748b"
LIGHT_BG = "#f8fafc"
BORDER = "#cbd5e1"
BLUE = "#2563eb"
BLUE_BG = "#eff6ff"
GREEN = "#16a34a"
GREEN_BG = "#f0fdf4"
RED = "#dc2626"
RED_BG = "#fef2f2"
AMBER = "#d97706"
AMBER_BG = "#fffbeb"


def svg_wrap(w: int, h: int, body: str, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" fill="{INK}">\n'
        f"  <defs>\n"
        f"    <style>\n"
        f"      text {{ font-family: {FONT}; }}\n"
        f"      .mono {{ font-family: {MONO}; }}\n"
        f"      .title {{ font-size: 14.5px; font-weight: 700; fill: {INK}; }}\n"
        f"      .subtitle {{ font-size: 11px; fill: {SLATE}; }}\n"
        f"      .sub {{ font-size: 11.5px; font-weight: 700; fill: {SLATE}; }}\n"
        f"      .lbl {{ font-size: 11px; font-weight: 700; fill: {INK}; }}\n"
        f"      .body {{ font-size: 10.5px; fill: {INK}; }}\n"
        f"      .sm {{ font-size: 10px; fill: {SLATE}; }}\n"
        f"      .xs {{ font-size: 9.2px; fill: {SLATE}; }}\n"
        f"      .hdr {{ font-size: 10.5px; font-weight: 700; fill: #ffffff; }}\n"
        f"    </style>\n"
        f'    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{BLUE}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowSlate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{SLATE}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{GREEN}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{RED}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowAmber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{AMBER}"/>\n'
        f"    </marker>\n"
        f"{defs}\n"
        f"  </defs>\n"
        f'  <rect width="{w}" height="{h}" fill="#ffffff" stroke="{BORDER}" stroke-width="1" rx="8"/>\n'
        f"{body}\n"
        f"</svg>\n"
    )


def add_lines(
    parts: list[str],
    x: float,
    y: float,
    lines: list[str],
    cls: str = "sm",
    line_h: float = 14.5,
    anchor: str = "start",
    fill: str | None = None,
    weight: str | None = None,
) -> None:
    for i, line in enumerate(lines):
        attrs = f'x="{x}" y="{y + i * line_h}" class="{cls}" text-anchor="{anchor}"'
        if fill:
            attrs += f' fill="{fill}"'
        if weight:
            attrs += f' font-weight="{weight}"'
        parts.append(f"  <text {attrs}>{escape(line)}</text>")


def card(
    parts: list[str],
    x: int,
    y: int,
    w: int,
    h: int,
    header: str,
    lines: list[str],
    accent: str = BLUE,
    bg: str = BLUE_BG,
    header_h: int = 24,
    line_h: float = 15.0,
) -> None:
    parts.append(
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{bg}" stroke="{accent}" stroke-width="1.5"/>'
    )
    parts.append(
        f'  <rect x="{x}" y="{y}" width="{w}" height="{header_h}" rx="6" fill="{accent}"/>'
    )
    parts.append(
        f'  <rect x="{x}" y="{y + header_h - 5}" width="{w}" height="5" fill="{accent}"/>'
    )
    parts.append(
        f'  <text x="{x + 10}" y="{y + 16}" class="hdr">{escape(header)}</text>'
    )
    add_lines(parts, x + 10, y + header_h + 16, lines, cls="body", line_h=line_h)


# ---------------------------------------------------------------------------
# Figure 1: Chronological "Mystery Novel" vs. BLUF / Inverted Pyramid
# ---------------------------------------------------------------------------
def fig01_bluf_vs_chronological() -> str:
    w, h = 720, 390
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">Chronological "Mystery Novel" vs. BLUF (Inverted Pyramid)</text>')
    p.append('  <text x="24" y="48" class="subtitle">Busy readers drop off fast — put the conclusion, ask, and deadline where 100% of readers look first.</text>')

    # Left panel: Chronological (Pyramid pointing UP — narrow top, wide bottom)
    lx, ly, lw, lh = 24, 66, 324, 296
    p.append(f'  <rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8" fill="{RED_BG}" stroke="{RED}" stroke-width="1.4"/>')
    p.append(f'  <text x="{lx + 14}" y="{ly + 22}" class="lbl" fill="{RED}">Chronological Trap (Buries the Lead)</text>')
    p.append(f'  <text x="{lx + 14}" y="{ly + 38}" class="xs">Written in the order you discovered the answer</text>')

    # 3 stacked trapezoid-style bands widening downward
    bands_l = [
        (ly + 56, 178, "1. History & Backstory", "Paragraphs 1-2: how it started", "#fca5a5", "#fee2e2"),
        (ly + 118, 234, "2. Benchmarks & Dead Ends", "Paragraphs 3-4: every test you ran", "#f87171", "#fecaca"),
        (ly + 180, 292, "3. Actual Decision & Ask (Buried!)", "Last line: what you need by Friday", RED, "#fee2e2"),
    ]
    cx_l = lx + lw // 2
    for by, bw, title_t, sub_t, stroke_c, fill_c in bands_l:
        p.append(f'  <rect x="{cx_l - bw // 2}" y="{by}" width="{bw}" height="48" rx="6" fill="{fill_c}" stroke="{stroke_c}" stroke-width="1.4"/>')
        p.append(f'  <text x="{cx_l}" y="{by + 20}" class="lbl" text-anchor="middle">{escape(title_t)}</text>')
        p.append(f'  <text x="{cx_l}" y="{by + 36}" class="xs" text-anchor="middle">{escape(sub_t)}</text>')

    p.append(f'  <line x1="{cx_l}" y1="{ly + 104}" x2="{cx_l}" y2="{ly + 116}" stroke="{RED}" stroke-width="1.5" marker-end="url(#arrowRed)"/>')
    p.append(f'  <line x1="{cx_l}" y1="{ly + 166}" x2="{cx_l}" y2="{ly + 178}" stroke="{RED}" stroke-width="1.5" marker-end="url(#arrowRed)"/>')

    p.append(f'  <rect x="{lx + 14}" y="{ly + 242}" width="{lw - 28}" height="40" rx="5" fill="#ffffff" stroke="{RED}" stroke-width="1"/>')
    add_lines(p, lx + 24, ly + 258, [
        "Result: Reader skims lines 1-3, misses the ask,",
        "and archives the email without replying.",
    ], cls="xs", line_h=13.5, fill=RED)

    # Right panel: BLUF / Inverted Pyramid (wide top, narrow bottom)
    rx, ry, rw, rh = 372, 66, 324, 296
    p.append(f'  <rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.4"/>')
    p.append(f'  <text x="{rx + 14}" y="{ry + 22}" class="lbl" fill="{GREEN}">BLUF / Inverted Pyramid (Respects Time)</text>')
    p.append(f'  <text x="{rx + 14}" y="{ry + 38}" class="xs">Written in the order the reader needs to act</text>')

    bands_r = [
        (ry + 56, 292, "1. Bottom Line + Ask + Deadline", "Top 3 lines: conclusion & decision needed", GREEN, "#dcfce7"),
        (ry + 118, 236, "2. Key Evidence & Tradeoffs", "3 scannable bullets with core numbers", BLUE, BLUE_BG),
        (ry + 180, 192, "3. Background & Links", "Optional depth for curious readers", SLATE, LIGHT_BG),
    ]
    cx_r = rx + rw // 2
    for by, bw, title_t, sub_t, stroke_c, fill_c in bands_r:
        p.append(f'  <rect x="{cx_r - bw // 2}" y="{by}" width="{bw}" height="48" rx="6" fill="{fill_c}" stroke="{stroke_c}" stroke-width="1.4"/>')
        p.append(f'  <text x="{cx_r}" y="{by + 20}" class="lbl" text-anchor="middle">{escape(title_t)}</text>')
        p.append(f'  <text x="{cx_r}" y="{by + 36}" class="xs" text-anchor="middle">{escape(sub_t)}</text>')

    p.append(f'  <line x1="{cx_r}" y1="{ry + 104}" x2="{cx_r}" y2="{ry + 116}" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#arrowGreen)"/>')
    p.append(f'  <line x1="{cx_r}" y1="{ry + 166}" x2="{cx_r}" y2="{ry + 178}" stroke="{SLATE}" stroke-width="1.5" marker-end="url(#arrowSlate)"/>')

    p.append(f'  <rect x="{rx + 14}" y="{ry + 242}" width="{rw - 28}" height="40" rx="5" fill="#ffffff" stroke="{GREEN}" stroke-width="1"/>')
    add_lines(p, rx + 24, ry + 258, [
        "Result: Reader grasps the decision in 15 seconds",
        "and chooses how deeply to read the supporting proof.",
    ], cls="xs", line_h=13.5, fill=GREEN)

    return svg_wrap(w, h, "\n".join(p))


# ---------------------------------------------------------------------------
# Figure 2: Diataxis Four Quadrants
# ---------------------------------------------------------------------------
def fig02_diataxis_quadrants() -> str:
    w, h = 720, 420
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">The Diataxis Documentation Framework (Daniele Procida)</text>')
    p.append('  <text x="24" y="48" class="subtitle">Keep each doc page inside one quadrant — mixing tutorials, recipes, specs, and theory confuses every reader.</text>')

    # Column labels (X-axis: Learning vs Working)
    p.append(f'  <text x="235" y="74" class="sub" text-anchor="middle" fill="{BLUE}">LEARNING (Acquisition / Study)</text>')
    p.append(f'  <text x="535" y="74" class="sub" text-anchor="middle" fill="{GREEN}">WORKING (Application / On the Job)</text>')

    # Row labels rotated on the left
    p.append(f'  <text x="26" y="165" class="sub" text-anchor="middle" fill="{AMBER}" transform="rotate(-90 26 165)">DOING (Practical Action)</text>')
    p.append(f'  <text x="26" y="325" class="sub" text-anchor="middle" fill="{SLATE}" transform="rotate(-90 26 325)">KNOWING (Cognition)</text>')

    # Dividing axes lines
    p.append(f'  <line x1="385" y1="84" x2="385" y2="394" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="5,4"/>')
    p.append(f'  <line x1="56" y1="240" x2="696" y2="240" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="5,4"/>')

    # Q1: Tutorials (Top-Left)
    card(p, 66, 88, 306, 140, "1. TUTORIALS (Learning + Doing)", [
        "Goal: Build confidence via a guided lesson.",
        "Reader: Beginner taking a safe first walk.",
        "Tone: Encouraging, repeatable, zero detours.",
        "Avoid: Explaining every flag or edge case.",
        "Example: 'Your First PulseCheck Monitor in 10 Mins'",
    ], accent=BLUE, bg=BLUE_BG, line_h=19.5)

    # Q2: How-To Guides (Top-Right)
    card(p, 398, 88, 294, 140, "2. HOW-TO GUIDES (Working + Doing)", [
        "Goal: Solve one specific real-world problem.",
        "Reader: Practitioner who already knows basics.",
        "Tone: Direct, task-focused recipe steps.",
        "Avoid: Teaching fundamentals from scratch.",
        "Example: 'How to Enable Multi-Region Redis HA'",
    ], accent=GREEN, bg=GREEN_BG, line_h=19.5)

    # Q4: Explanation (Bottom-Left)
    card(p, 66, 252, 306, 140, "4. EXPLANATION (Learning + Knowing)", [
        "Goal: Deepen understanding of 'why' and tradeoffs.",
        "Reader: Engineer studying architecture away from",
        "        an urgent outage or setup step.",
        "Tone: Reflective, conceptual, connects ideas.",
        "Example: 'ADR-004: Why SQLite WAL Beat Redis'",
    ], accent=AMBER, bg=AMBER_BG, line_h=19.5)

    # Q3: Reference (Bottom-Right)
    card(p, 398, 252, 294, 140, "3. REFERENCE (Working + Knowing)", [
        "Goal: Provide accurate, complete lookup facts.",
        "Reader: Builder checking exact syntax mid-task.",
        "Tone: Neutral, dry, mirrors product structure.",
        "Avoid: Opinions, long narratives, hidden flags.",
        "Example: 'CLI Flags, Exit Codes & OpenAPI Spec'",
    ], accent=SLATE, bg=LIGHT_BG, line_h=19.5)

    return svg_wrap(w, h, "\n".join(p))


# ---------------------------------------------------------------------------
# Figure 3: Anatomy of a 60-Second Quickstart README
# ---------------------------------------------------------------------------
def fig03_readme_anatomy_blueprint() -> str:
    w, h = 720, 445
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">Anatomy of a High-Conversion Technical README</text>')
    p.append('  <text x="24" y="48" class="subtitle">Order every section by what a skeptical new developer asks in their first 60 seconds on your repo.</text>')

    # Left column: wireframe document blocks; Right column: reader question & rule
    rows = [
        ("1. Name + One-Sentence Pitch", "What is this and why should I care?", "State the core job in <= 20 plain words. Kill buzzwords.", BLUE, BLUE_BG, 42),
        ("2. Hero Visual or 10-Sec Output", "What does success actually look like?", "One crisp screenshot, terminal output, or architecture sketch.", BLUE, BLUE_BG, 42),
        ("3. 60-Second Copy-Paste Quickstart", "Can I run it on a clean box right now?", "3-5 tested commands + exact expected output. Zero hand-waving.", GREEN, GREEN_BG, 52),
        ("4. Prerequisites & Config Table", "What runtime, env vars, or ports?", "List OS/runtime versions and the 4-6 settings 90% of users touch.", AMBER, AMBER_BG, 48),
        ("5. Docs Map (Diataxis Links)", "Where do I go deeper after Hello World?", "Link Tutorials, How-To, Reference, and ADRs instead of cramming.", SLATE, LIGHT_BG, 44),
        ("6. Troubleshooting + Contributing + License", "What if it fails, and what's the license?", "Top 3 real error fixes, test command, and exact SPDX license.", SLATE, LIGHT_BG, 48),
    ]

    y = 66
    for idx, (box_title, question, rule, accent, bg, rh) in enumerate(rows):
        # Left wireframe block
        p.append(f'  <rect x="24" y="{y}" width="292" height="{rh}" rx="6" fill="{bg}" stroke="{accent}" stroke-width="1.5"/>')
        p.append(f'  <text x="36" y="{y + 19}" class="lbl" fill="{accent}">{escape(box_title)}</text>')
        # Mini wireframe lines inside left block
        p.append(f'  <rect x="36" y="{y + 26}" width="170" height="5" rx="2" fill="{accent}" opacity="0.25"/>')
        if rh >= 48:
            p.append(f'  <rect x="36" y="{y + 35}" width="235" height="5" rx="2" fill="{accent}" opacity="0.16"/>')

        # Connector arrow
        mid_y = y + rh // 2
        p.append(f'  <line x1="316" y1="{mid_y}" x2="338" y2="{mid_y}" stroke="{SLATE}" stroke-width="1.4" marker-end="url(#arrowSlate)"/>')

        # Right annotation box
        p.append(f'  <rect x="344" y="{y}" width="352" height="{rh}" rx="6" fill="#ffffff" stroke="{BORDER}" stroke-width="1.2"/>')
        p.append(f'  <text x="356" y="{y + 18}" class="lbl">Reader asks: "{escape(question)}"</text>')
        p.append(f'  <text x="356" y="{y + 34}" class="xs">{escape(rule)}</text>')

        y += rh + 10

    # Bottom footer tip
    p.append(f'  <rect x="24" y="{y + 4}" width="672" height="28" rx="5" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.1"/>')
    p.append(f'  <text x="360" y="{y + 22}" class="body" text-anchor="middle" fill="{GREEN}" font-weight="700">Golden Rule: Test your Quickstart inside a fresh container or temp folder before every release.</text>')

    return svg_wrap(w, h, "\n".join(p))


# ---------------------------------------------------------------------------
# Figure 4: Email Anatomy (BLUF + Explicit Ask + Deadline + Safe Default)
# ---------------------------------------------------------------------------
def fig04_email_anatomy_bluf() -> str:
    w, h = 720, 415
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">Anatomy of an Email People Actually Read and Answer</text>')
    p.append('  <text x="24" y="48" class="subtitle">Front-load the decision, deadline, and default action so busy stakeholders can reply in 30 seconds.</text>')

    # Email frame on left
    ex, ey, ew, eh = 24, 66, 408, 326
    p.append(f'  <rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" rx="8" fill="#ffffff" stroke="{SLATE}" stroke-width="1.5"/>')

    # Subject band
    p.append(f'  <rect x="{ex + 8}" y="{ey + 10}" width="{ew - 16}" height="34" rx="5" fill="{BLUE_BG}" stroke="{BLUE}" stroke-width="1.2"/>')
    p.append(f'  <text x="{ex + 18}" y="{ey + 31}" class="mono" font-size="9.5" fill="{INK}" font-weight="700">Subject: [Decision Needed by Fri Dec 11] Ship PulseCheck v2.0</text>')

    # BLUF band
    p.append(f'  <rect x="{ex + 8}" y="{ey + 54}" width="{ew - 16}" height="74" rx="5" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.2"/>')
    add_lines(p, ex + 18, ey + 71, [
        "Hi Elena,",
        "Bottom line: PulseCheck v2.0 is staging-verified and ready to ship",
        "Thu Dec 17. Please sign off by Fri Dec 11 at 3 PM; if I do not hear",
        "back, I will hold the release cleanly until Mon Jan 4.",
    ], cls="xs", line_h=14, fill=INK)

    # Scannable bullets band
    p.append(f'  <rect x="{ex + 8}" y="{ey + 138}" width="{ew - 16}" height="92" rx="5" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1.2"/>')
    add_lines(p, ex + 18, ey + 155, [
        "Key changes in v2.0:",
        "- Zero-dependency default: SQLite WAL cuts setup from 45 min to 60 s.",
        "- Staging proof: 72-hr soak, 0 leaks, p99 overhead 3.8 ms (< 5 ms).",
        "- Breaking CLI flag: 3 internal v1.4 teams notified + 90-day patches.",
        "- Separate Q1 note (no action today): $1,200 cloud credits in Jan.",
    ], cls="xs", line_h=14.5, fill=INK)

    # Explicit CTA band
    p.append(f'  <rect x="{ex + 8}" y="{ey + 240}" width="{ew - 16}" height="74" rx="5" fill="{AMBER_BG}" stroke="{AMBER}" stroke-width="1.2"/>')
    add_lines(p, ex + 18, ey + 260, [
        'Please reply "Approve Dec 17" or "Hold for Jan 4"',
        "by Friday at 3:00 PM.",
        "",
        "Thanks, Jordan",
    ], cls="xs", line_h=14.5, fill=INK, weight="700")

    # Right callout labels with arrows pointing to each band
    callouts = [
        (ey + 10, 34, "1. Actionable Subject", "Tag + deadline + exact topic.", BLUE, BLUE_BG),
        (ey + 54, 74, "2. 3-Sentence BLUF", "Status + Ask + Deadline +\nSafe Default if no reply.", GREEN, GREEN_BG),
        (ey + 138, 92, "3. Scannable Proof", "Bold lead-ins + hard numbers.\nSeparate non-urgent FYI items\nso they never blur the ask.", SLATE, LIGHT_BG),
        (ey + 240, 74, "4. Frictionless Reply", "Give exact two-word options\nso the reader replies on mobile\nin under ten seconds.", AMBER, AMBER_BG),
    ]
    cx = 456
    cw = 240
    for by, bh, hdr_t, body_t, acc, bg in callouts:
        mid = by + bh // 2
        p.append(f'  <line x1="{cx}" y1="{mid}" x2="{ex + ew - 6}" y2="{mid}" stroke="{acc}" stroke-width="1.5" marker-end="url(#arrowSlate)"/>')
        p.append(f'  <rect x="{cx}" y="{by}" width="{cw}" height="{bh}" rx="6" fill="{bg}" stroke="{acc}" stroke-width="1.3"/>')
        hdr_y = by + (14 if bh <= 36 else 17)
        body_y = by + (27 if bh <= 36 else 32)
        p.append(f'  <text x="{cx + 10}" y="{hdr_y}" class="lbl" fill="{acc}">{escape(hdr_t)}</text>')
        add_lines(p, cx + 10, body_y, body_t.split("\n"), cls="xs", line_h=13.5, fill=INK)

    return svg_wrap(w, h, "\n".join(p))


# ---------------------------------------------------------------------------
# Figure 5: Assertion-Evidence Slide Comparison
# ---------------------------------------------------------------------------
def fig05_assertion_evidence_slide_comparison() -> str:
    w, h = 720, 375
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">Topic-Bullet Slide vs. Assertion-Evidence Slide (Michael Alley)</text>')
    p.append('  <text x="24" y="48" class="subtitle">Audiences cannot read a wall of bullets and listen to you at the same time — state the claim and show visual proof.</text>')

    # Left: Bad slide (16:9 miniature)
    lx, ly, sw, sh = 24, 68, 324, 210
    p.append(f'  <rect x="{lx}" y="{ly}" width="{sw}" height="{sh}" rx="6" fill="#ffffff" stroke="{RED}" stroke-width="2"/>')
    p.append(f'  <rect x="{lx}" y="{ly}" width="{sw}" height="30" rx="6" fill="{RED_BG}"/>')
    p.append(f'  <text x="{lx + 12}" y="{ly + 20}" class="lbl" fill="{RED}">AVOID: Topic Title + 7-Bullet Teleprompter</text>')
    p.append(f'  <text x="{lx + 14}" y="{ly + 50}" class="sub" fill="{INK}">Benchmark Results</text>')
    bad_bullets = [
        "- We tested four storage engines on a 2 vCPU VM",
        "- Flat JSON had heavy write amplification issues",
        "- BoltDB had single-writer lock contention at load",
        "- BadgerDB used 68 MB RAM and spiked to 11.2 ms",
        "- Redis v1.4 averaged 8.9 ms p99 and 118 MB RAM",
        "- SQLite WAL batched every 100 ms hit 3.8 ms p99",
        "- This stays safely under our 5 ms latency budget",
    ]
    add_lines(p, lx + 14, ly + 68, bad_bullets, cls="xs", line_h=18, fill=SLATE)

    # Left diagnostic box
    p.append(f'  <rect x="{lx}" y="{ly + sh + 12}" width="{sw}" height="64" rx="6" fill="{RED_BG}" stroke="{RED}" stroke-width="1.2"/>')
    add_lines(p, lx + 12, ly + sh + 30, [
        "Why it fails (72 words on screen):",
        "- Generic title ('Benchmark Results') says nothing.",
        "- Audience reads bullets and tunes out your voice.",
    ], cls="xs", line_h=14.5, fill=RED)

    # Right: Good Assertion-Evidence slide
    rx, ry = 372, 68
    p.append(f'  <rect x="{rx}" y="{ry}" width="{sw}" height="{sh}" rx="6" fill="#ffffff" stroke="{GREEN}" stroke-width="2"/>')
    p.append(f'  <rect x="{rx}" y="{ry}" width="{sw}" height="30" rx="6" fill="{GREEN_BG}"/>')
    p.append(f'  <text x="{rx + 12}" y="{ry + 20}" class="lbl" fill="{GREEN}">USE: Full-Sentence Assertion + Visual Proof</text>')

    # Sentence assertion headline
    add_lines(p, rx + 14, ry + 48, [
        "Batched SQLite WAL cuts p99 overhead to 3.8 ms,",
        "beating Redis and staying inside our 5 ms budget.",
    ], cls="lbl", line_h=14.5, fill=INK)

    # Clean horizontal bar chart inside right slide
    chart_x = rx + 102
    chart_y = ry + 78
    bar_max = 185  # corresponds to 12 ms
    scale = bar_max / 12.0
    bars = [
        ("BadgerDB", 11.2, MUTED),
        ("Redis v1.4", 8.9, MUTED),
        ("BoltDB", 7.4, MUTED),
        ("SQLite WAL", 3.8, GREEN),
    ]
    # 5 ms budget dashed line
    bx5 = chart_x + 5.0 * scale
    p.append(f'  <line x1="{bx5:.1f}" y1="{chart_y - 4}" x2="{bx5:.1f}" y2="{chart_y + 104}" stroke="{BLUE}" stroke-width="1.4" stroke-dasharray="4,3"/>')
    p.append(f'  <text x="{bx5 + 3:.1f}" y="{chart_y + 114}" class="xs" fill="{BLUE}" font-weight="700">5 ms budget</text>')

    for idx, (label, val, col) in enumerate(bars):
        by = chart_y + idx * 25
        bw = val * scale
        weight = "700" if col == GREEN else "400"
        p.append(f'  <text x="{chart_x - 8}" y="{by + 13}" class="xs" text-anchor="end" fill="{INK if col == GREEN else SLATE}" font-weight="{weight}">{escape(label)}</text>')
        p.append(f'  <rect x="{chart_x}" y="{by + 2}" width="{bw:.1f}" height="15" rx="3" fill="{col}" opacity="{"0.95" if col == GREEN else "0.55"}"/>')
        if col == GREEN:
            p.append(f'  <text x="{chart_x + bw / 2:.1f}" y="{by + 13}" class="xs" text-anchor="middle" style="fill:#ffffff;font-weight:700">{val:.1f} ms</text>')
        else:
            p.append(f'  <text x="{chart_x + bw + 5:.1f}" y="{by + 13}" class="xs" fill="{SLATE}" font-weight="{weight}">{val:.1f} ms</text>')

    # Right diagnostic box
    p.append(f'  <rect x="{rx}" y="{ry + sh + 12}" width="{sw}" height="64" rx="6" fill="{GREEN_BG}" stroke="{GREEN}" stroke-width="1.2"/>')
    add_lines(p, rx + 12, ry + sh + 30, [
        "Why it works (22 words on screen):",
        "- Headline states the exact takeaway in one glance.",
        "- Highlighted green bar proves it; your voice adds context.",
    ], cls="xs", line_h=14.5, fill=GREEN)

    return svg_wrap(w, h, "\n".join(p))


# ---------------------------------------------------------------------------
# Figure 6: Talk Story Arc and Pacing (12-Minute Engineering Review)
# ---------------------------------------------------------------------------
def fig06_talk_arc_and_pacing() -> str:
    w, h = 720, 355
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">Story Arc &amp; Pacing Map for a 12-Minute Technical Talk</text>')
    p.append('  <text x="24" y="48" class="subtitle">Target ~1,250 spoken words (~9.6 min at 130 WPM) + 1 min live demo + 1.4 min pauses = calm 12-minute finish.</text>')

    # Timeline axis y=260, x from 44 to 684 (640 px = 12 min -> 53.33 px/min)
    x0, y0, total_w = 44, 255, 640
    p.append(f'  <line x1="{x0}" y1="{y0}" x2="{x0 + total_w}" y2="{y0}" stroke="{SLATE}" stroke-width="1.6"/>')

    # Minute ticks 0..12
    for m in range(0, 13, 2):
        tx = x0 + (m / 12.0) * total_w
        p.append(f'  <line x1="{tx:.1f}" y1="{y0 - 4}" x2="{tx:.1f}" y2="{y0 + 5}" stroke="{SLATE}" stroke-width="1.2"/>')
        p.append(f'  <text x="{tx:.1f}" y="{y0 + 19}" class="xs" text-anchor="middle">{m} min</text>')

    # Stage bands & markers (draw bands first, then crisp curve + exact-vertex dots on top)
    stages = [
        (0.0, 1.8, "1. Hook", "Story + Aim", BLUE, BLUE_BG, 120),
        (1.8, 3.8, "2. Stakes", "74% Redis Pain", AMBER, AMBER_BG, 134),
        (3.8, 7.4, "3. Proof", "Benchmarks + Soak", BLUE, BLUE_BG, 100),
        (7.4, 9.6, "4. Live Demo", "60s Terminal", GREEN, GREEN_BG, 82),
        (9.6, 12.0, "5. Close & Ask", "Risks + Decision", RED, RED_BG, 114),
    ]

    for m_start, m_end, _, _, _, bg, _ in stages:
        sx = x0 + (m_start / 12.0) * total_w
        sw_s = ((m_end - m_start) / 12.0) * total_w
        p.append(f'  <rect x="{sx + 2:.1f}" y="70" width="{sw_s - 4:.1f}" height="{y0 - 74}" rx="4" fill="{bg}" opacity="0.65"/>')

    pts = [(0.0, 195)]
    for m_start, m_end, _, _, _, _, dot_y in stages:
        pts.append(((m_start + m_end) / 2.0, dot_y))
    pts.append((12.0, 102))
    path_d = "M " + " L ".join(f"{x0 + (m / 12.0) * total_w:.1f},{ey}" for m, ey in pts)
    p.append(f'  <path d="{path_d}" fill="none" stroke="{BLUE}" stroke-width="2.4" stroke-linejoin="round"/>')

    for idx, (m_start, m_end, title_s, sub_s, col, bg, dot_y) in enumerate(stages):
        sx = x0 + (m_start / 12.0) * total_w
        sw_s = ((m_end - m_start) / 12.0) * total_w
        cx_s = sx + sw_s / 2.0
        # Dot directly on curve vertex
        p.append(f'  <circle cx="{cx_s:.1f}" cy="{dot_y}" r="5.5" fill="{col}" stroke="#ffffff" stroke-width="1.8"/>')
        # Label box positioned neatly near bottom of band so zero collision with curve
        box_y = 192 if idx % 2 == 0 else 158
        p.append(f'  <rect x="{sx + 4:.1f}" y="{box_y}" width="{sw_s - 8:.1f}" height="44" rx="5" fill="#ffffff" stroke="{col}" stroke-width="1.2"/>')
        p.append(f'  <text x="{cx_s:.1f}" y="{box_y + 17}" class="lbl" text-anchor="middle" fill="{col}">{escape(title_s)}</text>')
        p.append(f'  <text x="{cx_s:.1f}" y="{box_y + 33}" class="xs" text-anchor="middle">{escape(sub_s)}</text>')

    # Bottom pacing summary strip
    p.append(f'  <rect x="24" y="294" width="672" height="44" rx="6" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1.2"/>')
    add_lines(p, 360, 312, [
        "Pacing Rule: Never script 12 full minutes of words for a 12-minute slot.",
        "Leave 15-20% buffer for audience chart-reading beats, live-demo lag, and a clean Q&A handoff.",
    ], cls="xs", line_h=14.5, anchor="middle", fill=INK)

    return svg_wrap(w, h, "\n".join(p))


# ---------------------------------------------------------------------------
# Figure 7: Audience Altitude Matrix (One Message, Three Altitudes)
# ---------------------------------------------------------------------------
def fig07_audience_altitude_matrix() -> str:
    w, h = 720, 405
    p: list[str] = []
    p.append('  <text x="24" y="30" class="title">The Audience Altitude Matrix: Tailoring One Launch to Three Rooms</text>')
    p.append('  <text x="24" y="48" class="subtitle">Same PulseCheck v2.0 facts — completely different framing, evidence depth, and call to action.</text>')

    tiers = [
        (
            68,
            "30,000 ft · Executives & Stakeholders",
            "Format: 5-min pitch or 150-word BLUF email",
            [
                "Core Question: 'What is the business impact, risk, and decision I owe you?'",
                "Lead With: 45 min -> 60 s setup, 75% RAM savings, Dec 17 vs. Jan 4 launch.",
                "Leave Out: SQLite PRAGMA flags, goroutine channels, table indexes.",
            ],
            RED,
            RED_BG,
        ),
        (
            174,
            "10,000 ft · Engineering Leads & Reviewers",
            "Format: 12-20 min Assertion-Evidence review + ADR",
            [
                "Core Question: 'Did you test alternatives, edge cases, and failure modes?'",
                "Lead With: 4-engine benchmark (3.8 ms p99), 72-hr soak, SIGKILL safety, 90-day v1.4.",
                "Leave Out: Every minor CLI flag description or basic install instructions.",
            ],
            BLUE,
            BLUE_BG,
        ),
        (
            280,
            "Ground Level · Builders & Operators",
            "Format: 60-sec README Quickstart + Diataxis docs + 45-min workshop",
            [
                "Core Question: 'What exact command do I paste right now, and how do I debug errors?'",
                "Lead With: Copy-paste install, starter YAML table, fail-fast error messages, runbook.",
                "Leave Out: Q1 budget forecasts or organizational history from two years ago.",
            ],
            GREEN,
            GREEN_BG,
        ),
    ]

    for y, title_t, fmt_t, lines_t, col, bg in tiers:
        p.append(f'  <rect x="24" y="{y}" width="672" height="92" rx="7" fill="{bg}" stroke="{col}" stroke-width="1.5"/>')
        p.append(f'  <rect x="24" y="{y}" width="672" height="25" rx="7" fill="{col}"/>')
        p.append(f'  <rect x="24" y="{y + 20}" width="672" height="5" fill="{col}"/>')
        p.append(f'  <text x="36" y="{y + 17}" class="hdr">{escape(title_t)}</text>')
        p.append(f'  <text x="684" y="{y + 17}" class="hdr" text-anchor="end" opacity="0.92">{escape(fmt_t)}</text>')
        add_lines(p, 36, y + 44, lines_t, cls="body", line_h=17.5, fill=INK)

    # Altitude arrow along left margin? Already super crisp top-to-bottom progression!
    p.append(f'  <text x="360" y="392" class="xs" text-anchor="middle" fill="{SLATE}">Rule of Thumb: Changing your audience means changing the altitude — never paste the same 28 slides into all three rooms.</text>')

    return svg_wrap(w, h, "\n".join(p))


def main() -> None:
    generators = {
        "fig01_bluf_vs_chronological.svg": fig01_bluf_vs_chronological,
        "fig02_diataxis_quadrants.svg": fig02_diataxis_quadrants,
        "fig03_readme_anatomy_blueprint.svg": fig03_readme_anatomy_blueprint,
        "fig04_email_anatomy_bluf.svg": fig04_email_anatomy_bluf,
        "fig05_assertion_evidence_slide_comparison.svg": fig05_assertion_evidence_slide_comparison,
        "fig06_talk_arc_and_pacing.svg": fig06_talk_arc_and_pacing,
        "fig07_audience_altitude_matrix.svg": fig07_audience_altitude_matrix,
    }
    for filename, fn in generators.items():
        svg_text = fn()
        out_path = OUT / filename
        out_path.write_text(svg_text, encoding="utf-8")
        # Validate XML strictly
        ET.parse(out_path)
        print(f"Generated & validated: {filename} ({len(svg_text):,} bytes)")


if __name__ == "__main__":
    main()
