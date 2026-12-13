#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Draw the desktop and phone maps from the pilot's pooled results."""

import argparse
import json
from html import escape
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / "docs" / "diagrams"
CYAN = "#50cbea"
MINT = "#65d5ac"
VIOLET = "#bf9dff"
GOLD = "#ffbc68"
GREY = "#9ba6b4"


def fraction(count, separator=" / "):
    return f"{count['k']}{separator}{count['n']}"


def reading_note(key, count, compact=False):
    if key == "recipient":
        return "Free reply, no choices"
    if key == "small" and compact:
        return f"{count['parsed']} readable (higher limit)"
    note = f"{count['parsed']} readable replies"
    return note + " at the higher output limit" if key == "small" else note


class Pilot:
    def __init__(self, page):
        pooled = page["pooled"]
        arms = pooled["arms"]
        free = arms["original"]["free"]
        small = pooled["correctedSmall"]["arms"]["original"]
        large = arms["original"]["large"]
        sizes = {
            case["stats"]["arms"]["original"]["free"]["n"] for case in page["cases"]
        }
        if len(sizes) != 1:
            raise ValueError("The case pairs have different numbers of readings.")
        self.sample = (
            f"{len(page['cases'])} invented case pairs × {sizes.pop()} readings"
        )
        self.readers = [
            ("recipient", CYAN, "Recipient", free),
            ("small", MINT, "Small check", small),
            ("large", VIOLET, "Larger check", large),
        ]
        self.prior = arms["prior"]["free"]
        self.absent = arms["absent"]["free"]
        control = pooled["q2AuditGate"]["negativeControls"]["incomplete"]
        self.caught = f"{control['caught']} of {control['n']}"
        self.required = ceil(80 * control["n"] / 100)
        outcomes = {
            reading["Q2"]["outcome"] for reading in pooled["decisions"].values()
        }
        if outcomes != {"not decided"} or control["caught"] >= self.required:
            raise ValueError(
                "Review the follow-up explanation against the Q2 decision."
            )
        self.description = (
            f"{self.sample} each. The recipient and both checks independently read the same "
            "prior knowledge and three answers. The private case file stays with the owner. "
            f"The recipient named the withheld fact in {free['k']} of {free['n']} free replies. "
            f"The small check at its higher output limit gave {small['k']} warnings in "
            f"{small['n']} readings, with {small['parsed']} readable replies. "
            f"The larger check gave {large['k']} warnings in {large['n']} readings. "
            f"The follow-up result is undecided. The judge caught {self.caught} deliberate "
            f"omissions in separate tests and needed {self.required}. "
            "The dashed route shows the planned comparison with and without a trained check."
        )


class Diagram:
    def __init__(self, width, height, pilot):
        self.parts = [
            f"""<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img"
     aria-labelledby="title desc" font-family="Helvetica Neue,Helvetica,Arial,sans-serif">
<title id="title">Before You Share. The pilot and the planned comparison</title>
<desc id="desc">{escape(pilot.description)}</desc>
<style>
svg{{max-width:100%;height:auto}}
text{{fill:#f7f9fa;font-weight:600}}
.brand{{font-size:32px;letter-spacing:-1px;font-weight:700}}
.section{{font-family:ui-monospace,monospace;font-size:14px;letter-spacing:1.1px;fill:#bdc9d5}}
.label{{font-size:18px}}
.desc{{font-size:15px;fill:#c6cdd6;font-weight:400}}
.call{{font-size:16px;fill:#dfe4ec;font-weight:400}}
.num{{font-size:14px;fill:#f1f4f7}}
.stat{{font-size:26px;font-weight:700;letter-spacing:-.8px;font-variant-numeric:tabular-nums}}
.route{{fill:none;stroke-width:3.6;stroke-linejoin:round;stroke-linecap:round}}
@media(prefers-reduced-motion:reduce){{.motion{{display:none}}}}
</style>
<rect width="{width}" height="{height}" rx="18" fill="#191c21"/>"""
        ]
        self.motion = []

    def panel(self, x, y, width, height, fill="#23272e", dashed=False):
        border = (
            ' stroke="#8894a2" stroke-width="1.4" stroke-dasharray="7 6"'
            if dashed
            else ""
        )
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="13" fill="{fill}"{border}/>'
        )

    def text(self, x, y, value, style="desc", anchor="start"):
        self.parts.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{style}">{escape(str(value))}</text>'
        )

    def stage(self, x, y, number, title):
        self.parts.append(
            f'<circle cx="{x}" cy="{y - 5}" r="11" fill="#3b424c" stroke="#677583"/>'
        )
        self.text(x, y, number, "num", "middle")
        self.text(x + 20, y, title, "label")

    def station(self, x, y, end_colour=None):
        if end_colour:
            self.parts.append(
                f'<circle cx="{x}" cy="{y}" r="11.5" fill="#191c21" stroke="{end_colour}" stroke-width="2.5"/>'
            )
        self.parts.append(
            f'<circle cx="{x}" cy="{y}" r="6.3" fill="#191c21" stroke="white" stroke-width="2.5"/>'
        )

    def arrow(self, x, y, colour):
        self.parts.append(
            f'<path d="M{x - 6} {y - 5}l6 5 -6 5" fill="none" stroke="{colour}" stroke-width="2.7" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    def route(self, key, shape, colour, phase=None, duration=5.4, dots=2):
        dash = ' stroke-dasharray="7 7"' if phase is None else ""
        self.parts.append(
            f'<path d="{shape}" id="{key}" stroke="{colour}" class="route"{dash}/>'
        )
        if phase is None:
            return
        # The last part of each cycle holds the dot at the ring while it fades.
        for i in range(dots):
            start = phase - i * duration / dots
            timing = f'begin="{start:g}s" dur="{duration:g}s" repeatCount="indefinite"'
            self.motion.append(
                f'<circle class="motion" r="5.25" stroke="#141922" stroke-width="2" fill="{colour}" opacity="0">\n'
                f'  <animateMotion {timing} keyTimes="0;0.91;1" keyPoints="0;1;1" calcMode="linear">'
                f'<mpath xlink:href="#{key}"/></animateMotion>\n'
                f'  <animate attributeName="opacity" {timing} values="0;1;1;0;0" keyTimes="0;0.025;0.91;0.975;1"/>\n'
                "</circle>"
            )

    def render(self):
        return "\n".join([*self.parts, *self.motion, "</svg>", ""])


def desktop(pilot):
    m = Diagram(850, 728, pilot)
    m.panel(16, 84, 818, 293)
    m.panel(627, 84, 207, 257, "#2b3039")
    m.panel(16, 390, 818, 134)
    m.panel(16, 537, 818, 134, "none", dashed=True)
    m.text(31, 45, "Before You Share", "brand")
    m.text(31, 69, "What can a recipient infer from three truthful answers?", "call")
    m.text(819, 37, "LOCAL PILOT", "section", "end")
    m.text(819, 62, pilot.sample, "desc", "end")

    m.text(36, 112, "OWNER’S CASE FILE", "section")
    m.text(304, 112, "WHO READS IT", "section")
    m.stage(655, 112, 5, "Pilot counts")
    m.stage(48, 202, 1, "Shared text")
    m.text(37, 265, "Prior knowledge", "call")
    m.text(37, 286, "+ three answers", "call")
    m.parts.append(
        '<rect x="36" y="217" width="20" height="28" rx="3" fill="none" stroke="#cdd5df" stroke-width="1.8"/>'
        '<path d="M41 224h10m-10 6h10m-10 6h6" stroke="#cdd5df" stroke-width="1.8" stroke-linecap="round"/>'
    )
    for i, (key, colour, name, count) in enumerate(pilot.readers):
        y = 154 + 77 * i
        start = 224 + 7 * i
        bend = f"H187 C255 {start} 223 {y} 296 {y}" if i != 1 else ""
        m.route(key, f"M72 {start} {bend} H642", colour, -0.6 - 0.95 * i)
        m.station(364, y)
        m.station(642, y, colour)
        m.arrow(594, y, colour)
        m.stage(315, y - 16, i + 2, name)
        m.text(304, y + 26, reading_note(key, count))
        m.text(674, y + 2, fraction(count), "stat")
        m.text(674, y + 23, "matched the fact" if key == "recipient" else "warnings")

    m.parts.append(
        '<rect x="66" y="215" width="12" height="32" rx="5" fill="#edf1f6" stroke="#191c21" stroke-width="2"/>'
    )
    m.text(
        37,
        363,
        f"With prior knowledge alone, {fraction(pilot.prior, ' of ')} free replies matched. When the fact was false, {fraction(pilot.absent, ' of ')} matched.",
    )
    m.text(36, 419, "FOLLOW-UP TEST", "section")
    m.text(
        809,
        419,
        f"The judge caught {pilot.caught} deliberate omissions in a separate test. It needed {pilot.required}.",
        "desc",
        "end",
    )
    m.route("follow", "M54 473 H648", GOLD, -0.98)
    for x, number, title, detail in [
        (54, 2, "Recipient", "Asks one question"),
        (252, 6, "Twin", "Answers from its file"),
        (446, 7, "Judge", "Checks the reply"),
    ]:
        m.station(x, 473)
        m.stage(x + 14, 461, number, title)
        m.text(x - 12, 504, detail)
    for x in (202, 396, 593):
        m.arrow(x, 473, GOLD)
    m.station(648, 473, GOLD)
    m.text(674, 479, "Undecided", "label")

    m.text(36, 566, "PLANNED WORK", "section")
    m.text(809, 566, "Every answer must remain truthful and complete.", "desc", "end")
    m.route("plan", "M54 622 H648", GREY)
    for x, number, title, detail in [
        (54, 8, "Train the check", "Invented conversations"),
        (327, 9, "Compare audits", "With and without the trained check"),
    ]:
        m.station(x, 622)
        m.stage(x + 14, 610, number, title)
        m.text(x - 12, 653, detail)
    for x in (269, 593):
        m.arrow(x, 622, GREY)
    m.station(648, 622, GREY)
    m.text(674, 617, "Do recipients", "label")
    m.text(674, 639, "infer less?", "label")

    m.parts.append(f'<path d="M34 699 H70" stroke="{CYAN}" class="route"/>')
    m.station(52, 699)
    m.text(82, 704, "Recorded step")
    m.station(264, 699, GREY)
    m.text(284, 704, "End of a route")
    m.route("dash", "M454 699 H488", GREY)
    m.text(505, 704, "Planned only")
    m.text(817, 704, "CC BY 4.0", "desc", "end")
    return m.render()


def mobile(pilot):
    m = Diagram(360, 749, pilot)
    m.parts.append(
        "<style>.brand{font-size:26px}.label{font-size:17px}.stat{font-size:22px}</style>"
    )
    m.panel(10, 80, 340, 348)
    m.panel(10, 440, 340, 139)
    m.panel(10, 591, 340, 143, "none", dashed=True)
    m.text(21, 36, "Before You Share", "brand")
    m.text(21, 61, pilot.sample + " each")
    m.text(23, 107, "What the three readers see", "label")
    m.text(23, 130, "Prior knowledge and three truthful answers.")
    for i, (key, colour, name, count) in enumerate(pilot.readers):
        y = 194 + 74 * i
        x = 40 - 7 * i
        shape = f"M{x} 148 V{y - 12} Q{x} {y} {x + 12} {y} H224"
        m.route(key, shape, colour, -0.3 - i, duration=2.65 + 0.68 * i, dots=1)
        m.station(224, y, colour)
        m.arrow(201, y, colour)
        m.text(59, y - 13, name, "label")
        m.text(59, y + 23, reading_note(key, count, compact=True))
        m.text(243, y + 2, fraction(count), "stat")
        m.text(243, y + 23, "fact matches" if key == "recipient" else "warnings")
    m.parts.append(
        '<rect x="18" y="143" width="30" height="11" rx="4" fill="#f6f7f8" stroke="#191c21" stroke-width="1.5"/>'
    )
    m.text(23, 391, "Matches from prior knowledge alone")
    m.text(333, 391, fraction(pilot.prior), "call", "end")
    m.text(23, 413, "Matches when the fact was false")
    m.text(333, 413, fraction(pilot.absent), "call", "end")

    m.text(23, 467, "Follow-up test", "label")
    m.text(333, 467, "Undecided", "label", "end")
    m.route("follow", "M40 488 H315", GOLD, -0.55, duration=3.03, dots=1)
    for x in (40, 151, 232):
        m.station(x, 488)
    for x in (105, 196, 277):
        m.arrow(x, 488, GOLD)
    m.station(315, 488, GOLD)
    m.text(23, 514, "Recipient")
    m.text(151, 514, "Twin", "desc", "middle")
    m.text(232, 514, "Judge", "desc", "middle")
    m.text(333, 514, "Result", "desc", "end")
    m.text(23, 542, "In a separate test, the judge caught")
    m.text(23, 563, f"{pilot.caught} deliberate omissions. It needed {pilot.required}.")

    m.text(23, 619, "Planned comparison", "label")
    m.route("plan", "M33 642 H315", GREY)
    m.station(33, 642)
    m.station(315, 642, GREY)
    m.arrow(240, 642, GREY)
    m.text(23, 672, "Do recipients infer less if the audit includes")
    m.text(23, 693, "a trained check? Answers must stay")
    m.text(23, 714, "truthful and complete.")
    return m.render()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pilot = Pilot(
        json.loads((ROOT / "results" / "page.json").read_text(encoding="utf-8"))
    )
    for name, draw in [("map.svg", desktop), ("map-mobile.svg", mobile)]:
        target = DIAGRAMS / name
        content = draw(pilot).encode("utf-8")
        if args.check:
            if not target.is_file() or target.read_bytes() != content:
                raise SystemExit(f"Rebuild {name} using scripts/build-map.py.")
        else:
            target.write_bytes(content)


if __name__ == "__main__":
    main()
