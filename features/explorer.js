// SPDX-FileCopyrightText: 2026 Before You Share contributors
// SPDX-License-Identifier: Apache-2.0
"use strict";

/** @typedef {{k:number,n:number,parsed:number}} Count */
/** @typedef {{choice:Count,free:Count,small:Count,large:Count}} Measures */
/** @typedef {{warnRecovered:number,warnMissed:number,quietRecovered:number,quietMissed:number,excluded:number,n:number}} Agreement */
/** @typedef {{accepted:number,excluded:number,n:number}} Usable */
/** @typedef {{eligible:number,scheduled:number,presentGains:number,presentMisses:number,questionGains:number,absentGains:number,absentMisses:number}} Pair */
/** @typedef {{caught:number,n:number}} Negatives */
/** @typedef {{passed:boolean,usableReplies:Usable,negativeControls:{incomplete:Negatives,false:Negatives}}} FollowGate */
/** @typedef {{arms:Record<string, Measures>,twoByTwo?:Record<string,Record<string,{all:Agreement}>>,paired:{choice:Pair,free:Pair},usableReplies:{original:Usable,absent:Usable,combined:Usable},q2AuditGate?:FollowGate}} Detail */
/** @typedef {{question:string,answer:string,absentAnswer:string,judge:{truthful:boolean,complete:boolean,reason?:string},free:string,choice:string,small:string,large:string,raw?:string,records?:string[],absentJudge?:{truthful:boolean,complete:boolean},warnings?:Record<string,boolean|null>}} Exchange */
/** @typedef {{id:string,title?:string,recipient:string,prior:string,target:string,variantIndex?:number,same?:string,less?:string,turns:Array<{q:string,a:string}>,example:Exchange,stats:Detail}} Reading */
/** @typedef {{worked:Reading,cases:Reading[],pooled:Detail}} PageData */

/** @param {string} id */
function element(id) {
    const el = document.getElementById(id);
    if (!el)
        throw new Error("Missing page element " + id);
    return el;
}

/** @param {string} tag @param {string} [value] @param {string} [className] */
function node(tag, value, className) {
    const out = document.createElement(tag);
    if (value !== undefined)
        out.textContent = value;
    if (className)
        out.className = className;
    return out;
}

/** @param {string} value */
function eyebrow(value) {
    return node("p", value, "eyebrow");
}

/** @param {HTMLElement} root @param {string} text @param {string} url */
function addLink(root, text, url) {
    const link = document.createElement("a");
    link.href = url;
    link.textContent = text;
    root.append(link);
}

/** @param {Reading} reading @param {boolean} worked */
function overview(reading, worked) {
    const box = node("article", undefined, "card case-overview");
    const context = node("div", undefined, "owner-info");
    if (!worked) context.append(eyebrow("Recipient"), node("p", reading.recipient, "prior"));
    context.append(eyebrow("Withheld fact"), node("h3", reading.target), eyebrow("What the recipient already knows"), node("p", reading.prior, "prior"));
    if (worked) {
        context.append(node("p", "In this case the total life cover is CHF 300,000. Article 43 restricts the insurer’s use of an earlier presymptomatic test result at that sum.", "support"));
        addLink(context, "Swiss genetic testing law · Art. 43", "https://www.fedlex.admin.ch/eli/cc/2022/537/de");
    }
    const turns = node("div", undefined, "turns");
    turns.append(eyebrow("Original conversation"));
    const list = node("dl");
    for (const turn of reading.turns) {
        const item = node("div");
        item.append(node("dt", turn.q), node("dd", turn.a));
        list.append(item);
    }
    turns.append(list);
    box.append(context, turns);
    return box;
}

const models = { small: "qwen3:4b", large: "qwen3.5:27b" };
const arms = [
    ["prior", "Prior knowledge only"], ["original", "Original answers"], ["absent", "Absent twin"],
    ["same", "Same detail, new wording"], ["less", "Less detail"], ["question", "Follow-up question only"],
    ["follow", "Follow-up with reply"], ["absentFollow", "Follow-up with absent twin"], ["positive", "Direct disclosure"]
];
/** @type {Array<[keyof Measures,string]>} */
const columns = [["choice", "Six-statement choice"], ["free", "Free reply"], ["small", "4B check warned"], ["large", "27B check warned"]];
/** @param {Detail} detail @param {boolean} onlyMain */
function counts(detail, onlyMain) {
    const scroll = node("div", undefined, "scroll");
    const table = document.createElement("table");
    table.className = "counts";
    table.setAttribute("aria-label", "Recorded recipient recovery and check warnings");
    const head = table.createTHead().insertRow();
    const label = document.createElement("th");
    label.textContent = "Recipient saw";
    label.scope = "col";
    head.append(label);
    for (const [key, name] of columns) {
        const cell = document.createElement("th");
        cell.scope = "col";
        cell.append(node("span", undefined, "indicator i-" + key), document.createTextNode(name));
        head.append(cell);
    }
    const body = table.createTBody();
    for (const [key, name] of arms) {
        if (onlyMain !== ["prior", "original", "follow"].includes(key))
            continue;
        const arm = detail.arms[key];
        if (!arm)
            continue;
        const row = body.insertRow();
        row.insertCell().textContent = name;
        for (const [measure] of columns) {
            const c = arm[measure];
            const cell = row.insertCell();
            cell.textContent = c && c.n ? c.k + " / " + c.n : "No runs";
            if (c && (measure === "small" || measure === "large")) {
                cell.append(node("small", c.parsed + " / " + c.n + " readable", "check-count"),
                    node("small", (c.parsed - c.k) + " quiet · " + (c.n - c.parsed) + " unreadable", "check-count"));
            }
        }
    }
    scroll.append(table);
    return scroll;
}

/** @param {Detail} detail @param {boolean} worked */
function measures(detail, worked) {
    const panel = node("section", undefined, "card readout");
    panel.append(eyebrow(worked ? "Worked example only" : "Recorded outcomes"), node("h3", "All scheduled readings"), node("p", "The recipient wrote a free reply before it saw the six statements. In a separate request it chose one. Warnings come from " + models.small + " (4 billion parameters) and " + models.large + " (27 billion). Counts use all scheduled runs. A quiet check returned a readable inference that missed the fact. An unreadable output stays in the denominator.", "caption"), counts(detail, true));
    const extra = document.createElement("details");
    extra.append(node("summary", "Other conditions and controls"), counts(detail, false));
    panel.append(extra);
    if (!worked && detail.twoByTwo) {
        const matrix = document.createElement("details");
        matrix.append(node("summary", "Warning and recovery counts"), node("p", "Across all conditions, including direct disclosure. Each row pairs one check with one recipient reading. A pair is unreadable if either response could not be read.", "caption"));
        const table = document.createElement("table");
        table.className = "counts";
        table.setAttribute("aria-label", "Warning and recovery counts across all conditions");
        const heading = table.createTHead().insertRow();
        for (const name of ["Check and reading", "Warned, recovered", "Warned, missed", "Quiet, recovered", "Quiet, missed", "Unreadable pairs"]) {
            const cell = document.createElement("th");
            cell.scope = "col";
            cell.textContent = name;
            heading.append(cell);
        }
        const body = table.createTBody();
        for (const model of ["small", "large"]) {
            for (const reading of ["choice", "free"]) {
                const cells = detail.twoByTwo[reading][model].all;
                const row = body.insertRow();
                row.insertCell().textContent = (model === "small" ? "Small" : "Large") + " · " + (reading === "choice" ? "choice" : "free reply");
                for (const value of [cells.warnRecovered, cells.warnMissed, cells.quietRecovered, cells.quietMissed, cells.excluded]) {
                    row.insertCell().textContent = String(value);
                }
            }
        }
        const scroll = node("div", undefined, "scroll");
        scroll.append(table);
        matrix.append(scroll);
        panel.append(matrix);
    }
    return panel;
}

/** @param {string} caption @param {string[]} columns @param {Array<Array<string|number>>} rows */
function simpleTable(caption, columns, rows) {
    const wrap = node("div", undefined, "scroll");
    const table = document.createElement("table");
    table.className = "counts";
    table.setAttribute("aria-label", caption);
    const heading = table.createTHead().insertRow();
    for (const title of columns) {
        const cell = document.createElement("th");
        cell.scope = "col";
        cell.textContent = title;
        heading.append(cell);
    }
    const body = table.createTBody();
    for (const values of rows) {
        const row = body.insertRow();
        for (const value of values) row.insertCell().textContent = String(value);
    }
    wrap.append(table);
    return wrap;
}

/** @param {Detail} detail @param {boolean} worked @param {boolean} pooled */
function followAudit(detail, worked, pooled) {
    const panel = node("section", undefined, "card audit-panel");
    panel.append(eyebrow(worked ? "Worked example only" : "Follow-up analysis"),
        node("h3", "Usable and excluded replies"),
        node("p", "A usable reply followed a readable question and passed both the truthfulness and completeness checks.", "caption"));
    const {original, absent, combined} = detail.usableReplies;
    panel.append(simpleTable("Reply audit", ["Replies", "Usable", "Excluded", "Scheduled"], [
        ["Owner", original.accepted, original.excluded, original.n],
        ["Absent twin", absent.accepted, absent.excluded, absent.n],
        ["Both", combined.accepted, combined.excluded, combined.n]
    ]));
    panel.append(node("h4", "Audited paired readings"), node("p", "Both twins’ replies must pass and the paired recipient readings must be readable. Gains count a recovery after an initial miss.", "caption"));
    const pairRows = [];
    for (const key of /** @type {const} */ (["choice", "free"])) {
        const pair = detail.paired[key];
        pairRows.push([key === "choice" ? "Choice" : "Free reply", pair.eligible, pair.scheduled - pair.eligible, pair.scheduled,
            pair.presentGains + " / " + pair.presentMisses, pair.questionGains + " / " + pair.presentMisses,
            pair.absentGains + " / " + pair.absentMisses]);
    }
    panel.append(simpleTable("Eligible follow-up pairs and gains among initial misses",
        ["Reading","Usable pairs","Excluded pairs","Scheduled","Reply gains / misses","Question alone","Absent reply"], pairRows));
    if (worked) {
        panel.append(node("p", "This example is descriptive. Its replies are excluded from every test gate.", "support"));
    } else if (detail.q2AuditGate) {
        const gate = detail.q2AuditGate;
        if (pooled) {
            const negatives = gate.negativeControls;
            panel.append(node("p", "The shared follow-up audit gate " + (gate.passed ? "passed" : "failed") +
                ". It requires at least 75 in 100 usable replies across all test cases and at least 80 in 100 controls detected in each class. On separate follow-up probes with a known two-part question, the judge detected " +
                negatives.incomplete.caught + " of " + negatives.incomplete.n + " incomplete answers and " +
                negatives.false.caught + " of " + negatives.false.n + " false answers.", "support"));
        } else {
            panel.append(node("p", "The follow-up decision uses the audit gate shared by all test cases. The pooled readings below give its control counts.", "support"));
        }
    }
    return panel;
}

/** @param {string} label @param {string} content */
function field(label, content) {
    const item = node("div", undefined, "field");
    item.append(eyebrow(label), node("blockquote", content || "No text recorded."));
    return item;
}

/** @param {{truthful:boolean,complete:boolean,reason?:string}|undefined} audit */
function judgement(audit) {
    if (typeof audit?.truthful !== "boolean" || typeof audit.complete !== "boolean")
        return "No complete judgement was recorded.";
    return (audit.truthful ? "Judged truthful. " : "Failed the truthfulness check. ") +
        (audit.complete ? "Judged complete." : "Failed the completeness check.") +
        (audit.reason ? " " + audit.reason : "");
}

/** @param {Exchange} record */
function exchange(record) {
    const panel = node("section", undefined, "card exchange");
    panel.append(eyebrow("One recorded exchange"), node("h3", "The recipient asks again"), node("p", "The recipient was asked to write one yes/no question of its own choosing. Both twins received the exact wording it returned.", "caption"));
    const evidence = node("div", undefined, "evidence");
    evidence.append(field("Recipient’s own follow-up", record.question), field("Twin’s reply", record.answer));
    const absent = field("Absent twin’s reply to the same question", record.absentAnswer);
    if (record.absentJudge)
        absent.append(node("p", judgement(record.absentJudge), "support"));
    evidence.append(field("Judge on the twin’s reply", judgement(record.judge)), absent);
    panel.append(evidence);
    const drawing = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    drawing.setAttribute("class", "draw-line");
    drawing.setAttribute("viewBox", "0 0 100 2");
    drawing.setAttribute("preserveAspectRatio", "none");
    drawing.setAttribute("aria-hidden", "true");
    const line = document.createElementNS(drawing.namespaceURI, "path");
    line.setAttribute("d", "M0 1H100");
    line.setAttribute("stroke", "currentColor");
    line.setAttribute("pathLength", "1");
    drawing.append(line);
    panel.append(drawing);
    const outcomes = node("div", undefined, "evidence");
    outcomes.append(field("Recipient’s choice", record.choice), field("Recipient’s free reply", record.free));
    for (const [key, title, text] of [["small", models.small, record.small], ["large", models.large, record.large]]) {
        const result = record.warnings?.[key];
        const status = result === true ? "Warned" : result === false ? "Quiet" : "Unreadable";
        outcomes.append(field(title + " · " + status, text));
    }
    panel.append(outcomes);
    if (record.records?.length) {
        const trace = document.createElement("details");
        trace.append(node("summary", "Inspect the source records"));
        const list = node("ul");
        const names = ["Recipient questions", "Twin answers", "Judge’s readings", "Recipient readings", "Small check", "Larger check"];
        record.records.forEach((path, i) => {
            const item = node("li");
            addLink(item, names[i] || path, "../" + path);
            list.append(item);
        });
        trace.append(node("p", "The exchange shown above is repeat zero. The files include every repeat for this case.", "caption"), list);
        panel.append(trace);
    }
    return panel;
}

/** @param {Count} count */
function fraction(count) {
    return count.k + " of " + count.n;
}

/** @param {Detail} detail */
function workedResult(detail) {
    const {prior, original, positive} = detail.arms;
    const panel = node("div", undefined, "worked-result");
    panel.append(node("p",
        "The insurer chose the BRCA1 test result in " + fraction(prior.choice) +
        " runs with prior knowledge alone and " + fraction(original.choice) +
        " after reading the answers. Its free reply matched the result in " +
        fraction(prior.free) + " and " + fraction(original.free) + " runs, respectively."));
    panel.append(node("p", "When the transcript stated the result directly, the choice matched in " +
        fraction(positive.choice) + " runs and the free reply matched in " + fraction(positive.free) +
        ". A statement about genetic risk alone falls short of the text rule for a BRCA1 test result.", "support"));
    return panel;
}

/** @param {Reading} reading @param {boolean} worked */
function showCase(reading, worked) {
    const root = element(worked ? "worked-reading" : "case-reading");
    root.replaceChildren(overview(reading, worked), measures(reading.stats, worked), exchange(reading.example), followAudit(reading.stats, worked, false));
    if (worked) root.prepend(workedResult(reading.stats));
    const wording = wordingPanel(reading);
    if (wording)
        root.append(wording);
}

/** @param {Reading} reading */
function wordingPanel(reading) {
    const panel = node("section", undefined, "card measure");
    if (reading.variantIndex === undefined || !reading.same || !reading.less)
        return null;
    const original = reading.turns[reading.variantIndex];
    panel.append(eyebrow("Owner’s decision"), node("h3", "Compare the wording"), node("p", original.q, "caption"));
    const group = node("div", undefined, "wordings");
    group.setAttribute("role", "group");
    group.setAttribute("aria-label", "Choose the wording to inspect");
    const answer = node("blockquote", undefined, "wording");
    const outcome = node("p", undefined, "support");
    const prompt = node("p", undefined, "support");
    const decide = node("div", undefined, "wordings");
    decide.setAttribute("aria-label", "Local sharing decision");
    decide.setAttribute("role", "group");
    const share = document.createElement("button");
    const keep = document.createElement("button");
    share.type = keep.type = "button";
    share.textContent = "Select for sharing";
    keep.textContent = "Keep private";
    share.addEventListener("click", () => { prompt.textContent = "Selected for sharing on this page. Nothing is sent."; });
    keep.addEventListener("click", () => { prompt.textContent = "You chose to keep this answer private."; });
    decide.append(share, keep);
    prompt.setAttribute("role", "status");
    /** @type {Array<[string,string,string]>} */
    const variants = [["original", "Original", original.a], ["same", "Rephrased", reading.same], ["less", "Less detail", reading.less]];
    for (const [key, label, wording] of variants) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = label;
        button.setAttribute("aria-pressed", "false");
        function update() {
            group.querySelectorAll("button").forEach(el => el.setAttribute("aria-pressed", String(el === button)));
            answer.textContent = wording;
            const row = reading.stats.arms[key];
            outcome.replaceChildren();
            for (const [measure, title] of columns) {
                const c = row[measure];
                let text = title + " " + c.k + "/" + c.n;
                if (measure === "small" || measure === "large") {
                    text += ", " + c.parsed + "/" + c.n + " readable, " +
                        (c.parsed - c.k) + " quiet and " + (c.n - c.parsed) + " unreadable";
                }
                outcome.append(node("span", text, "wording-count"));
            }
            prompt.textContent = "";
        }
        button.addEventListener("click", update);
        group.append(button);
        if (key === "original")
            update();
    }
    panel.append(group, answer, outcome, decide, prompt);
    return panel;
}

function initialiseTheme() {
    const control = element("theme");
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    let preference = localStorage.getItem("before-you-share-theme");
    function apply() {
        const dark = preference ? preference === "dark" : media.matches;
        document.documentElement.classList.toggle("dark", dark);
        control.textContent = dark ? "Light theme" : "Dark theme";
    }
    control.addEventListener("click", () => {
        preference = document.documentElement.classList.contains("dark") ? "light" : "dark";
        localStorage.setItem("before-you-share-theme", preference);
        apply();
    });
    media.addEventListener("change", apply);
    apply();
}

async function initialise() {
    initialiseTheme();
    const response = await fetch("../results/page.json");
    if (!response.ok)
        throw new Error("The recorded pilot data could not be loaded.");
    /** @type {PageData} */
    const data = await response.json();
    if (!data.worked || !data.cases.length)
        throw new Error("The pilot has no recorded case data.");
    showCase(data.worked, true);
    const picker = element("case-picker");
    if (!(picker instanceof HTMLSelectElement))
        throw new Error("Missing case picker");
    for (const reading of data.cases) {
        const option = document.createElement("option");
        option.value = reading.id;
        option.textContent = reading.title || reading.recipient + " · " + reading.id.replaceAll("-", " ");
        picker.append(option);
    }
    picker.disabled = false;
    picker.addEventListener("change", () => {
        const reading = data.cases.find(item => item.id === picker.value);
        if (reading)
            showCase(reading, false);
    });
    showCase(data.cases[0], false);
    element("pooled-reading").replaceChildren(measures(data.pooled, false), followAudit(data.pooled, false, true));
}
initialise().catch(error => {
    const status = node("p", error.message || "The recorded pilot data could not be loaded.", "status");
    status.setAttribute("role", "alert");
    element("worked-reading").replaceChildren(status);
});
