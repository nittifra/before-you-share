#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Draw the local pilot and the planned experiment as one self-contained SVG."""

import argparse
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs" / "diagrams" / "map.svg"
COLOURS = {
    "truth": "#4caf50",
    "question": "#ff9800",
    "reply": "#03a9f4",
    "warning": "#ab76cc",
    "judgement": "#ff6961",
    "planned": "#cccccc",
}
# Tracks and moving dots share these named endpoints.
STATIONS = {
    "case": (149, 153, "Owner’s case file", "Known facts and answers"),
    "question": (425, 153, "Follow-up question", "Written by the recipient"),
    "reply": (700, 153, "Twin’s reply", "From its private file"),
    "small": (149, 330, "Small check’s reading", "Does it identify the fact?"),
    "large": (425, 330, "Larger check’s reading", "Does it identify the fact?"),
    "judge": (700, 330, "Judge’s reading", "Truthful and complete?"),
    "totals": (490, 452, "Recovery and warnings", "Count when the recipient identifies the fact and when the checks warn"),
    "trained": (230, 617, "Trained check", "Learn from invented conversations"),
    "comparison": (635, 617, "Audit comparison", "Existing audit with and without the trained check"),
}

STYLE = """
.stage{fill:#373737;stroke:#595959}.station{fill:#292929;stroke:#fff;stroke-width:2.5}
.heading,.name,.number{fill:#fff;font-weight:700}.heading{font-size:17px}.number,.note,.legend{font-size:14px}
.name{font-size:15px}.note{fill:#c5c5c5}.legend{fill:#e0e0e0}
.kicker{fill:#c5c5c5;font:700 14px ui-monospace,monospace;letter-spacing:1px}
.route{fill:none;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
@media(prefers-reduced-motion:reduce){.flow{display:none}}
"""


def label(x, y, value, kind, centre=False):
    anchor = "middle" if centre else "start"
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{kind}">{escape(value)}</text>'


def panel(x, y, w, h, number, name, planned=False):
    dash = ' stroke-dasharray="7 5"' if planned else ""
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" class="stage"{dash}/>',
        f'<circle cx="{x + 22}" cy="{y + 23}" r="13" fill="#292929" stroke="#777"/>',
        label(x + 22, y + 28, number, "number", True),
        label(x + 44, y + 29, name, "heading"),
    ]


def station(key):
    x, y, name, note = STATIONS[key]
    rings = [f'<circle cx="{x}" cy="{y}" r="8" class="station"/>']
    if key in ("totals", "comparison"):
        rings.insert(0, f'<circle cx="{x}" cy="{y}" r="13" class="station"/>')
    return [*rings, label(x, y - 19, name, "name", True), label(x, y + 27, note, "note", True)]


def track(start, end, kind, bends):
    x1, y1, *_ = STATIONS[start]
    x2, y2, *_ = STATIONS[end]
    path = f"M{x1} {y1}{bends} L{x2} {y2}"
    dash = ' stroke-dasharray="7 6"' if kind == "planned" else ""
    return f'<path id="{start}-{end}" class="route" d="{path}" stroke="{COLOURS[kind]}"{dash}/>'


def dot(start, end, kind, begin, arrival):
    # Each dot reaches the centre, holds there while fading, then waits for the next cycle.
    timing = f'begin="{begin}s" dur="12s" repeatCount="indefinite"'
    return (
        f'<circle class="flow" r="4.5" opacity="0" fill="white" stroke="{COLOURS[kind]}" stroke-width="2">'
        f'<animateMotion {timing} calcMode="linear" keyPoints="0;1;1" keyTimes="0;{arrival};1">'
        f'<mpath xlink:href="#{start}-{end}"/></animateMotion>'
        f'<animate attributeName="opacity" {timing} values="1;1;0;0" keyTimes="0;{arrival};{arrival + 0.04:.2f};1"/>'
        '</circle>'
    )


def build():
    # Start, end, information carried, intermediate bends, departure time and arrival fraction.
    twin_exit = " H781 Q802 153 802 174 V216 Q802 233 783 233"
    routes = [
        ("case", "question", "truth", "", 0, 0.14),
        ("question", "reply", "question", "", 2, 0.14),
        ("reply", "small", "reply", twin_exit + " H305 Q286 233 286 251 V310 Q286 330 266 330", 4, 0.28),
        ("reply", "large", "reply", twin_exit + " H579 Q560 233 560 251 V310 Q560 330 540 330", 4, 0.28),
        ("reply", "judge", "reply", twin_exit + " H579 Q560 233 560 251 V310 Q560 330 580 330", 4, 0.28),
        ("small", "totals", "warning", " H66 Q44 330 44 352 V379 Q44 397 62 397 H248 Q268 397 268 417 V433 Q268 452 287 452", 7.8, 0.26),
        ("large", "totals", "warning", " H336 Q315 330 315 351 V431 Q315 452 336 452", 7.8, 0.26),
        ("judge", "totals", "judgement", " H779 Q800 330 800 351 V431 Q800 452 779 452", 7.8, 0.26),
        ("trained", "comparison", "planned", "", 0, 0.55),
    ]
    lines = [
        # REUSE-IgnoreStart
        "<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors -->",
        "<!-- SPDX-License-Identifier: CC-BY-4.0 -->",
        # REUSE-IgnoreEnd
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 850 865" width="850" height="865" role="img" aria-labelledby="title desc" font-family="Helvetica Neue,Helvetica,Arial,sans-serif">',
        '<title id="title">Before You Share: the route of a recorded exchange</title>',
        '<desc id="desc">The route starts at the owner’s case file. A recipient reads what it already knows and the original answers, then asks a follow-up question. A twin answers from its private case file. Two checks look for the withheld fact. A judge checks whether the reply is truthful and complete. At the pilot measurement, the answers the recipient gives are compared with the withheld fact and the checks’ warnings. The separate dashed route shows the planned comparison of TwinLLM’s audit with and without a trained check.</desc>',
        f"<style>{STYLE}</style>",
        '<rect width="850" height="865" rx="12" fill="#2b2b2b"/>',
        '<rect x="13" y="52" width="824" height="452" rx="13" fill="none" stroke="#a0a0a0" stroke-width="1.5" stroke-dasharray="8 6"/>',
        label(27, 35, "OWNER’S MACHINE  /  LOCAL MODELS", "kicker"),
        *panel(26, 72, 247, 141, "1", "Owner"),
        *panel(301, 72, 247, 141, "2", "Recipient"),
        *panel(577, 72, 247, 141, "3", "Twin"),
        *panel(26, 260, 247, 126, "4", "Small check"),
        *panel(301, 260, 247, 126, "5", "Larger check"),
        *panel(577, 260, 247, 126, "6", "Judge"),
        *panel(26, 411, 798, 78, "7", "Pilot measurement"),
        *panel(26, 546, 346, 110, "8", "Fine-tune the check", True),
        *panel(419, 546, 405, 110, "9", "Deciding experiment", True),
        label(27, 532, "PLANNED WORK", "kicker"),
        *(track(start, end, kind, bends) for start, end, kind, bends, _, _ in routes),
        *(element for key in STATIONS for element in station(key)),
        *(dot(start, end, kind, begin, arrival) for start, end, kind, _, begin, arrival in routes),
        '<rect x="13" y="680" width="824" height="170" rx="12" fill="#232323" stroke="#595959"/>',
        '<text x="33" y="719" fill="white" font-size="29">Before You Share</text>',
        label(34, 746, "From the owner’s case file", "note"),
        label(34, 766, "to the pilot measurement.", "note"),
        label(34, 822, "Map licence  ·  CC BY 4.0", "note"),
    ]
    legend = [
        (300, 715, "truth", "Known facts and answers"),
        (300, 747, "question", "Follow-up question"),
        (300, 779, "reply", "Twin reply"),
        (300, 811, "warning", "Check reading"),
        (572, 715, "judgement", "Judge’s reading"),
        (572, 747, "planned", "Planned route"),
    ]
    for x, y, kind, name in legend:
        colour = COLOURS[kind]
        dash = ' stroke-dasharray="7 6"' if kind == "planned" else ""
        lines.extend(
            [
                f'<path class="route" stroke="{colour}" d="M{x} {y - 4} h28"{dash}/>',
                label(x + 38, y, name, "legend"),
            ]
        )
    lines.extend([
        '<path class="route" stroke="#fff" d="M572 778 h28"/>',
        '<circle cx="585" cy="778" r="7" class="station"/>',
        label(610, 783, "Recorded route and station", "legend"),
        '<circle cx="585" cy="810" r="11" class="station"/>',
        '<circle cx="585" cy="810" r="6" class="station"/>',
        label(610, 815, "End of the route", "legend"),
        "</svg>",
    ])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    svg = build()
    if args.check:
        if TARGET.read_bytes() != svg.encode("utf-8"):
            raise SystemExit("The committed map differs from the generator output.")
    else:
        TARGET.write_bytes(svg.encode("utf-8"))
