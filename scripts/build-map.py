#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Draw the proposed on-device check as one animated SVG for the README and reader."""

import argparse
from html import escape
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "docs" / "diagrams" / "map.svg"
BACKGROUND = "#212428"
INPUT = "#60cfe2"
INFERENCE = "#f3f5f9"
PRIVATE = "#ffbd65"
REVIEW = "#c1a1ff"

STYLE = """
svg{max-width:100%;height:auto}
text{fill:#f6f7f9}
.heading{font-size:25px;font-weight:600;letter-spacing:-.5px}
.tag{font:600 14px ui-monospace,monospace;letter-spacing:1px;fill:#c2cad3}
.name{font-size:17px;font-weight:600}
.note{font-size:15px;fill:#d7dbe2}
.caption{font-size:14px;font-weight:600}
.key{font-size:15px;font-weight:500}
.panel{fill:#30343a;stroke:#494f57}
.route{fill:none;stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round}
@media(prefers-reduced-motion:reduce){.motion{display:none}}
"""

# Paths of the same colour carry the same type of information. The private
# route meets the inference at comparison without passing through the model.
ROUTES = [
    ("prior", INPUT, "M226 109 H249 C310 109 277 165 337 165 H373", 0, 1.9),
    ("history", INPUT, "M226 165 H373", 0.1, 1.9),
    ("draft", INPUT, "M226 221 H249 C310 221 277 165 337 165 H373", 0, 1.9),
    ("guess", INFERENCE, "M373 165 H687", 1.91, 4.1),
    (
        "fact",
        PRIVATE,
        "M226 284 H497 Q540 284 540 241 V227 Q540 177 590 177 H653 Q666 177 687 165",
        0,
        4.1,
    ),
    (
        "match",
        REVIEW,
        "M687 165 H755 Q802 165 802 212 V340 Q802 385 757 385 H666",
        4.12,
        6.95,
    ),
    ("revise", REVIEW, "M666 385 H410", 6.96, 8.74),
    ("decide", REVIEW, "M410 385 H152", 8.75, 10.5),
]

# Different sections of the route can carry a moving signal at the same time.
PERIOD = 5.5
ICONS = {
    "prior": "M-9 8 Q-9 1 0 1 Q9 1 9 8 M4 -5 A4 4 0 1 1 -4 -5 A4 4 0 1 1 4 -5",
    "history": "M-10 -8 H10 V5 H-2 L-8 10 V5 H-10 Z M-5 -3 H5 M-5 1 H1",
    "draft": "M-8 8 L-7 3 L5 -9 L9 -5 L-3 7 Z M2 -6 L6 -2 M2 8 H10",
    "fact": "M-8 -1 H8 V10 H-8 Z M-5 -1 V-5 A5 5 0 0 1 5 -5 V-1 M0 3 V6",
    "model": "M-8 -8 H8 V8 H-8 Z M-3 -3 H3 V3 H-3 Z M-4 -11 V-8 M4 -11 V-8 M-4 8 V11 M4 8 V11 M-11 -4 H-8 M-11 4 H-8 M8 -4 H11 M8 4 H11",
    "compare": "M-8 -3.5 H8 M-8 3.5 H8",
    "warning": "M-10 8 L0 -10 L10 8 Z M0 -3 V1 M0 5 V5.2",
    "edit": "M-10 -6 H0 M-10 0 H-4 M-10 6 H-6 M-2 8 L-1 4 L8 -5 L11 -2 L2 7 Z",
    "user": "M-10 8 Q-10 1 -3 1 Q0 1 1 2 M1 -5 A4 4 0 1 1 -7 -5 A4 4 0 1 1 1 -5 M1 6 L4 9 L11 1",
}


def label(x, y, value, style="note", anchor="middle", colour=None):
    tint = f' style="fill:{colour}"' if colour else ""
    return f'<text x="{x}" y="{y}" class="{style}" text-anchor="{anchor}"{tint}>{escape(value)}</text>'


def panel(x, y, width, height):
    return f'<rect class="panel" x="{x}" y="{y}" width="{width}" height="{height}" rx="12"/>'


def icon(x, y, name, colour, node=False):
    ring = (
        f'<circle cx="{x}" cy="{y}" r="18" fill="{BACKGROUND}" stroke="{colour}" stroke-width="1.8"/>'
        if node
        else ""
    )
    return ring + (
        f'<path transform="translate({x} {y})" d="{ICONS[name]}" stroke="{colour}" '
        'fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def arrow(x, y, colour, angle=0):
    return (
        f'<path transform="translate({x} {y}) rotate({angle})" d="M-6 -5 L0 0 L-6 5" '
        f'fill="none" stroke="{colour}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def route(name, colour, path):
    dash = ' stroke-dasharray="8 7"' if colour == PRIVATE else ""
    return f'<path class="route" id="{name}" stroke="{colour}" d="{path}"{dash}/>'


def signal(name, colour, start, stop):
    travel = (stop - start) / PERIOD
    phase = (start - 0.68) % PERIOD - PERIOD
    timing = f'begin="{phase:g}s" dur="{PERIOD}s" repeatCount="indefinite"'
    return (
        f'<circle class="motion" r="5.7" fill="{colour}" stroke="#17191d" stroke-width="2" opacity="0">\n'
        f'  <animateMotion {timing} calcMode="linear" keyPoints="0;1;1" keyTimes="0;{travel:.5f};1">'
        f'<mpath xlink:href="#{name}"/></animateMotion>\n'
        f'  <animate attributeName="opacity" {timing} values="0;1;1;0;0" keyTimes="0;0.012;{travel:.5f};{travel + 0.02:.5f};1"/>\n'
        "</circle>"
    )


def build():
    lines = [
        """<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->
""".rstrip(),
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'viewBox="0 0 860 502" width="860" height="502" role="img" aria-labelledby="title desc" '
        'font-family="Helvetica Neue,Helvetica,Arial,sans-serif">',
        '<title id="title">Before You Share. Proposed local privacy check</title>',
        '<desc id="desc">A model on the user’s device simulates the recipient using prior knowledge, earlier '
        "answers and a draft. A separate step compares its inference with a withheld fact hidden from the model. "
        "On a match the user can inspect the clues, consider an alternative if it remains truthful and complete, "
        "and decide what to share.</desc>",
        f"<style>{STYLE}</style>",
        f'<rect width="860" height="502" rx="15" fill="{BACKGROUND}"/>',
        label(
            30,
            40,
            "What could a recipient infer from the next answer?",
            "heading",
            "start",
        ),
        label(829, 37, "PROPOSED CHECK", "tag", "end"),
        '<rect x="16" y="64" width="828" height="381" rx="15" fill="none" stroke="#919aa5" stroke-width="1.3" stroke-dasharray="6 6"/>',
        f'<rect x="34" y="54" width="214" height="21" fill="{BACKGROUND}"/>',
        label(45, 69, "ON THE USER’S DEVICE", "tag", "start"),
        panel(32, 83, 217, 164),
        panel(32, 260, 217, 48),
        panel(283, 83, 180, 164),
        panel(595, 83, 184, 164),
        panel(32, 326, 240, 103),
        panel(288, 326, 244, 103),
        panel(548, 326, 231, 103),
        '<path d="M48 137H230 M48 193H230" stroke="#464e56"/>',
    ]
    for y, key, text, colour in [
        (109, "prior", "Prior knowledge", INPUT),
        (165, "history", "Earlier answers", INPUT),
        (221, "draft", "Draft answer", INPUT),
        (284, "fact", "Withheld fact", PRIVATE),
    ]:
        lines.extend(
            [
                icon(55, y, key, colour),
                label(77, y + 5, text, "name", "start"),
                f'<circle cx="226" cy="{y}" r="4.8" fill="{colour}"/>',
            ]
        )
    lines.extend(
        [
            label(373, 121, "Local model", "name"),
            label(373, 208, "Simulates the"),
            label(373, 228, "recipient’s reasoning"),
            label(529, 148, "Model’s inference", "caption"),
            label(687, 121, "Comparison", "name"),
            label(687, 208, "Does it match the"),
            label(687, 228, "withheld fact?"),
            label(382, 271, "Hidden from the model", "caption", colour=PRIVATE),
            label(779, 289, "If they match", "caption", "end", REVIEW),
            label(666, 351, "Disclosure warning", "name"),
            label(666, 420, "See what could reveal it"),
            label(410, 351, "Alternative wording", "name"),
            label(410, 420, "Only if truthful and complete"),
            label(152, 351, "User’s decision", "name"),
            label(152, 420, "Choose what to share"),
        ]
    )
    lines.extend(route(name, col, path) for name, col, path, _, _ in ROUTES)
    lines.extend(
        [
            arrow(347, 165, INPUT),
            arrow(553, 165, INFERENCE),
            arrow(540, 228, PRIVATE, -90),
            arrow(802, 285, REVIEW, 90),
            arrow(542, 385, REVIEW, 180),
            arrow(282, 385, REVIEW, 180),
        ]
    )
    lines.extend(signal(name, col, a, b) for name, col, _, a, b in ROUTES)
    lines.extend(
        [
            icon(373, 165, "model", INFERENCE, True),
            icon(687, 165, "compare", INFERENCE, True),
            icon(666, 385, "warning", REVIEW, True),
            icon(410, 385, "edit", REVIEW, True),
            icon(152, 385, "user", REVIEW, True),
        ]
    )
    for i, (x, colour, text) in enumerate(
        [
            (37, INPUT, "Model inputs"),
            (222, INFERENCE, "Model’s inference"),
            (454, PRIVATE, "Withheld fact"),
            (660, REVIEW, "User review"),
        ]
    ):
        lines.extend(
            [
                route(f"key-{i}", colour, f"M{x} 474 h38"),
                arrow(
                    x if colour == REVIEW else x + 40,
                    474,
                    colour,
                    180 if colour == REVIEW else 0,
                ),
                label(x + 54, 479, text, "key", "start"),
            ]
        )
    lines.append("</svg>")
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
