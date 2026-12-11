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
STYLE = """
.stage{fill:#373737;stroke:#595959}.station{fill:white;stroke:#2b2b2b;stroke-width:2}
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


def station(x, y, name, note):
    return [
        f'<circle cx="{x}" cy="{y}" r="6" class="station"/>',
        label(x, y - 13, name, "name", True),
        label(x, y + 26, note, "note", True),
    ]


def route(kind, path, dashed=False):
    colour = COLOURS[kind]
    dash = ' stroke-dasharray="7 6"' if dashed else ""
    lines = [f'<path class="route" d="{path}" stroke="{colour}"{dash}/>']
    for begin in ("0s", "-4.5s"):
        lines.append(
            f'<circle class="flow" r="4.5" fill="white" stroke="{colour}" stroke-width="2"><animateMotion path="{path}" dur="9s" begin="{begin}" repeatCount="indefinite"/></circle>'
        )
    return lines


def build():
    lines = [
        # REUSE-IgnoreStart
        "<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors -->",
        "<!-- SPDX-License-Identifier: CC-BY-4.0 -->",
        # REUSE-IgnoreEnd
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 865" width="850" height="865" role="img" aria-labelledby="title desc" font-family="Helvetica Neue,Helvetica,Arial,sans-serif">',
        '<title id="title">Before You Share: the route of a recorded exchange</title>',
        '<desc id="desc">On the owner’s machine, the prior and original answers go to a simulated recipient. It writes a follow-up, and a twin answers from its private truth file. A small and a large check read the conversation. A separate judge checks truthfulness and completeness. The pilot compares choice and free reply with the withheld fact and counts agreement with each warning. Planned work trains a small model and compares the trained check with the existing TwinLLM audit.</desc>',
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
        *route("truth", "M149 153 H425"),
        *route("question", "M425 153 H700"),
        *route(
            "reply",
            "M700 153 H781 Q802 153 802 174 V216 Q802 233 783 233 H305 Q286 233 286 251 V310 Q286 330 266 330 H149",
        ),
        *route("reply", "M560 233 V310 Q560 330 540 330 H425"),
        *route("reply", "M560 233 V310 Q560 330 580 330 H700"),
        *route(
            "warning",
            "M149 330 H64 Q44 330 44 351 V387 Q44 396 55 396 H227 Q237 396 237 408 V438 Q237 449 248 449 H325",
        ),
        *route(
            "warning",
            "M425 330 H333 Q315 330 315 348 V384 Q315 396 303 396 H249 Q237 396 237 408 V438 Q237 449 248 449 H325",
        ),
        *route(
            "judgement", "M700 330 H781 Q800 330 800 351 V433 Q800 449 784 449 H686"
        ),
        *route("truth", "M325 449 H686"),
        *route("planned", "M230 606 H635", True),
        *station(149, 153, "Case file", "Prior and original answers"),
        *station(425, 153, "Follow-up", "Free-text question"),
        *station(700, 153, "Twin reply", "From the truth file"),
        *station(149, 330, "Warned?", "Laptop-sized model"),
        *station(425, 330, "Warned?", "Same conversation"),
        *station(700, 330, "Usable reply?", "Truthful and complete"),
        *station(325, 449, "Choice and free reply", "Compare with the withheld fact"),
        *station(686, 449, "Warning agreement", "Count hits and misses"),
        *station(230, 606, "Trained model", "Synthetic conversations"),
        *station(
            635, 606, "Paired comparison", "Existing audit with and without the check"
        ),
        '<rect x="13" y="680" width="824" height="170" rx="12" fill="#232323" stroke="#595959"/>',
        '<text x="33" y="719" fill="white" font-size="29">Before You Share</text>',
        label(34, 746, "How a local check reads", "note"),
        label(34, 766, "a health twin’s answers.", "note"),
        label(34, 822, "Map licence  ·  CC BY 4.0", "note"),
    ]
    legend = [
        (300, 715, "truth", "Case evidence"),
        (300, 747, "question", "Follow-up question"),
        (300, 779, "reply", "Twin reply"),
        (300, 811, "warning", "Check warning"),
        (572, 715, "judgement", "Judge’s reading"),
        (572, 747, "planned", "Planned"),
        (572, 779, None, "Built today"),
    ]
    for x, y, kind, name in legend:
        colour = COLOURS[kind] if kind else "#fff"
        dash = ' stroke-dasharray="7 6"' if kind == "planned" else ""
        lines.extend(
            [
                f'<path class="route" stroke="{colour}" d="M{x} {y - 4} h28"{dash}/>',
                label(x + 38, y, name, "legend"),
            ]
        )
    lines.append("</svg>")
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
