#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Draw the proposed local privacy check as a single self-contained SVG."""

import argparse
from html import escape
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "docs" / "diagrams" / "map.svg"

GREEN = "#73d794"
BLUE = "#55bdfa"
CYAN = "#55d7e9"
GOLD = "#ffb65e"
PURPLE = "#be9bff"
INFERENCE = "#eef2fa"

STYLE = """
svg{max-width:100%;height:auto}
text{fill:#f7f8fa}
.title{font-weight:700;font-size:32px;letter-spacing:-1px}
.subtitle{font-size:17px;fill:#d5dae1}
.section{font:600 14px ui-monospace,monospace;letter-spacing:1px;fill:#c4cbd2}
.name{font-weight:600;font-size:17px}
.note{font-size:15px;fill:#d1d6dc}
.panel{fill:#33363b;stroke:#4b5057}
.route{fill:none;stroke-width:3.8;stroke-linecap:round;stroke-linejoin:round}
.stop{fill:#25272b;stroke:#fafafa;stroke-width:2.5}
@media(prefers-reduced-motion:reduce){.motion{display:none}}
"""

STATIONS = {
    "prior": (229, 154),
    "history": (229, 209),
    "draft": (229, 264),
    "model": (402, 209),
    "private": (229, 326),
    "compare": (674, 209),
    "warning": (671, 435),
    "wording": (407, 435),
    "owner": (154, 435),
}

CYCLE = 6
# Routes carry dots between named stations. Departure and arrival are in
# seconds so the model's inference and the withheld fact reach comparison together.
ROUTES = [
    ("prior", "model", GREEN, "H260 C310 154 291 201 344 201 H381 Q392 201", 0, 2),
    ("history", "model", BLUE, "", 0.18, 2),
    ("draft", "model", CYAN, "H260 C310 264 291 217 344 217 H381 Q392 217", 0, 2),
    ("model", "compare", INFERENCE, "", 2.12, 4.75),
    (
        "private",
        "compare",
        GOLD,
        "H504 Q554 326 554 276 V264 Q554 218 600 218 H648 Q663 218",
        0.25,
        4.75,
    ),
    (
        "compare",
        "warning",
        PURPLE,
        "H759 Q794 209 794 244 V400 Q794 435 759 435 L",
        4.88,
        8.25,
    ),
    ("warning", "wording", PURPLE, "", 8.37, 10.9),
    ("wording", "owner", PURPLE, "", 11.02, 13.5),
]

ICONS = {
    "prior": "M-9 8 Q-9 1 0 1 Q9 1 9 8 M4 -5 A4 4 0 1 1 -4 -5 A4 4 0 1 1 4 -5",
    "history": "M-10 -8 H10 V5 H-2 L-8 10 V5 H-10 Z M-5 -3 H5 M-5 1 H1",
    "draft": "M-8 8 L-7 3 L5 -9 L9 -5 L-3 7 Z M2 -6 L6 -2 M2 8 H10",
    "private": "M-8 -1 H8 V10 H-8 Z M-5 -1 V-5 A5 5 0 0 1 5 -5 V-1 M0 3 V6",
}


def label(x, y, value, style="note", anchor="middle"):
    return f'<text x="{x}" y="{y}" class="{style}" text-anchor="{anchor}">{escape(value)}</text>'


def panel(x, y, width, height):
    return f'<rect class="panel" x="{x}" y="{y}" width="{width}" height="{height}" rx="12"/>'


def station(x, y, terminal=False):
    ring = f'<circle cx="{x}" cy="{y}" r="13" class="stop"/>' if terminal else ""
    return ring + f'<circle cx="{x}" cy="{y}" r="7" class="stop"/>'


def arrow(x, y, colour, angle=0):
    return (
        f'<path transform="translate({x} {y}) rotate({angle})" d="M-6 -6 L1 0 L-6 6" '
        f'fill="none" stroke="{colour}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def track(start, end, colour, bends):
    x, y = STATIONS[start]
    u, v = STATIONS[end]
    path = f"M{x} {y} {bends or 'L'} {u} {v}"
    return f'<path id="{start}-{end}" class="route" d="{path}" stroke="{colour}"/>'


def dot(start, end, colour, depart, arrive):
    # The dot stays at the centre of its destination while it fades.
    travel = (arrive - depart) / CYCLE
    # Start partway through the cycle so the first frame shows the direction of travel.
    phase = (depart - 0.84) % CYCLE - CYCLE
    timing = f'begin="{phase:g}s" dur="{CYCLE}s" repeatCount="indefinite"'
    return (
        f'<circle class="motion" r="5.4" fill="{colour}" stroke="#181b20" stroke-width="2" opacity="0">\n'
        f'  <animateMotion {timing} calcMode="linear" keyPoints="0;1;1" keyTimes="0;{travel:.4f};1">'
        f'<mpath xlink:href="#{start}-{end}"/></animateMotion>\n'
        f'  <animate attributeName="opacity" {timing} values="0;1;1;0;0" keyTimes="0;0.02;{travel:.4f};{travel + 0.04:.4f};1"/>\n'
        "</circle>"
    )


def build():
    lines = [
        """<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" """
        'viewBox="0 0 850 556" width="850" height="556" role="img" aria-labelledby="title desc" '
        'font-family="Helvetica Neue,Helvetica,Arial,sans-serif">',
        '<title id="title">Before You Share. Proposed local privacy check</title>',
        '<desc id="desc">On the owner’s device, a model simulates what a recipient could infer from prior knowledge, '
        "earlier answers and a draft reply. The owner’s withheld fact goes only to the comparison. "
        "If the inference matches, the owner sees the clues and can review a less revealing reply "
        "if a truthful and complete alternative exists. The owner decides what to share.</desc>",
        f"<style>{STYLE}</style>",
        '<rect width="850" height="556" rx="15" fill="#24262a"/>',
        label(30, 42, "Before You Share", "title", "start"),
        label(
            30,
            69,
            "What could a recipient infer from the next answer?",
            "subtitle",
            "start",
        ),
        label(818, 39, "PROPOSED DESIGN", "section", "end"),
        '<rect x="16" y="99" width="818" height="400" rx="16" fill="none" stroke="#969da7" stroke-width="1.4" stroke-dasharray="7 6"/>',
        '<rect x="33" y="89" width="227" height="21" fill="#24262a"/>',
        label(44, 104, "ON THE OWNER’S DEVICE", "section", "start"),
        panel(32, 127, 219, 164),
        panel(32, 302, 219, 48),
        panel(302, 127, 201, 164),
        panel(578, 127, 194, 164),
        panel(32, 373, 244, 110),
        panel(291, 373, 232, 110),
        panel(538, 373, 234, 110),
        '<path d="M49 181 H233 M49 236 H233" stroke="#494e55"/>',
    ]
    for key, name, colour in [
        ("prior", "Prior knowledge", GREEN),
        ("history", "Earlier answers", BLUE),
        ("draft", "Draft answer", CYAN),
        ("private", "Withheld fact", GOLD),
    ]:
        y = STATIONS[key][1]
        lines.append(
            f'<path d="{ICONS[key]}" transform="translate(55 {y})" stroke="{colour}" '
            'stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        lines.append(label(77, y + 6, name, "name", "start"))
    lines.extend(
        [
            label(402, 175, "Simulated recipient", "name"),
            label(402, 248, "Tries to infer a fact and"),
            label(402, 269, "asks follow-up questions"),
            label(674, 175, "Local comparison", "name"),
            label(674, 248, "Does the guess match"),
            label(674, 269, "the withheld fact?"),
            label(388, 313, "Hidden from the model"),
            label(772, 331, "On a match", "note", "end"),
            label(655, 409, "Disclosure warning", "name"),
            label(655, 466, "Which answers reveal it?"),
            label(407, 409, "Alternative wording", "name"),
            label(407, 466, "Only if truthful and complete"),
            label(154, 409, "Owner’s decision", "name"),
            label(154, 466, "Choose what to share"),
        ]
    )
    for start, end, colour, bends, _, _ in ROUTES:
        lines.append(track(start, end, colour, bends))
    lines.extend(
        [
            arrow(536, 209, INFERENCE),
            arrow(554, 263, GOLD, -90),
            arrow(794, 326, PURPLE, 90),
            arrow(531, 435, PURPLE, 180),
            arrow(283, 435, PURPLE, 180),
        ]
    )
    for key, (x, y) in STATIONS.items():
        lines.append(station(x, y, key == "owner"))
    for start, end, colour, _, depart, arrive in ROUTES:
        lines.append(dot(start, end, colour, depart, arrive))
    lines.extend(
        [
            f'<path class="route" d="M36 528 H70" stroke="{INFERENCE}"/>',
            station(53, 528),
            label(84, 533, "Model’s inference", "note", "start"),
            f'<path class="route" d="M271 528 H305" stroke="{GOLD}"/>',
            label(319, 533, "Withheld fact", "note", "start"),
            f'<path class="route" d="M458 528 H492" stroke="{PURPLE}"/>',
            label(506, 533, "Owner review", "note", "start"),
            station(675, 528, True),
            label(701, 533, "End of route", "note", "start"),
            "</svg>",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = build().encode("utf-8")
    if args.check:
        if not TARGET.exists() or TARGET.read_bytes() != content:
            raise SystemExit("Rebuild map.svg using scripts/build-map.py.")
    else:
        TARGET.write_bytes(content)
