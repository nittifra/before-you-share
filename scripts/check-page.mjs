// SPDX-FileCopyrightText: 2026 Before You Share contributors
// SPDX-License-Identifier: Apache-2.0
// Start ./run.sh --page, then use this optional browser check with Playwright installed.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = new URL("../", import.meta.url);
const base = new URL(process.argv[2] || "http://127.0.0.1:8000/app/");
const mapPath = "../docs/diagrams/map.svg";
const data = JSON.parse(await readFile(new URL("results/page.json", root), "utf8"));
const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || undefined });
try {
    for (const colorScheme of ["light", "dark"]) {
        const context = await browser.newContext({ colorScheme, reducedMotion: "reduce", viewport: { width: 1100, height: 1000 } });
        const page = await context.newPage();
        const failures = [];
        page.on("pageerror", error => failures.push(error.message));
        await page.goto(base.toString());
        const routeMap = page.getByRole("link", { name: "Route map", exact: true, includeHidden: true });
        assert.equal(await routeMap.count(), 1);
        assert(await routeMap.isVisible());
        assert.equal(await routeMap.getAttribute("href"), mapPath);
        const pilot = page.locator("#pilot-reading");
        const main = pilot.getByRole("table", {name: "Test case findings"});
        await main.waitFor();
        assert.equal(await main.getByRole("columnheader").nth(2).textContent(), "Named the fact without seeing choices");
        assert.match(await page.locator("#pooled-reading .audit-panel").textContent(), /The follow-up result is undecided/);
        for (const [i, arm] of ["prior", "original", "absent"].entries()) {
            const item = data.pooled.arms[arm];
            const row = main.locator("tbody tr").nth(i);
            for (const [column, measure] of [[1,"choice"], [2,"free"]]) {
                assert.equal(await row.locator("td").nth(column).textContent(), item[measure].k + " of " + item[measure].n);
            }
        }
        const story = page.locator("#worked-highlight");
        assert.equal(await story.locator("blockquote").textContent(), data.worked.example.question);
        const workedSummary = await story.textContent();
        for (const phrase of ["0 of 12 runs", "abnormal scan 7 times","breast biopsy result 5 times","8 of 12 runs","6 of 12","1 of 12","genetic risk alone"]) {
            assert(workedSummary.includes(phrase),phrase);
        }
        assert(workedSummary.includes(data.worked.example.answer));
        assert.equal(await page.locator("html").evaluate(el => el.classList.contains("dark")), colorScheme === "dark");
        await page.locator(".worked-details > summary").click();
        const worked = page.locator("#worked-reading");
        assert.equal(await worked.locator(".user-info h3").textContent(), data.worked.target);
        assert.equal(await worked.locator(".evidence blockquote").first().textContent(), data.worked.example.question);
        for (const reading of data.cases) {
            await page.locator("#case-picker").selectOption(reading.id);
            const selected = page.locator("#case-reading");
            assert.equal(await selected.locator(".user-info h3").textContent(), reading.target.replace(/^The owner /, "The user "));
            const originalRow = selected.locator(".readout .counts").first().locator("tbody tr").nth(1);
            for (const [column, key] of [[3,"small"],[4,"correctedSmall"],[5,"large"]]) {
                const count = key === "correctedSmall" ? reading.stats.correctedSmall.arms.original : reading.stats.arms.original[key];
                const cell = originalRow.locator("td").nth(column);
                assert.equal(await cell.locator(".check-count").nth(0).textContent(), count.parsed + " / " + count.n + " readable");
                assert.equal(await cell.locator(".check-count").nth(1).textContent(), (count.parsed - count.k) + " quiet · " + (count.n - count.parsed) + " unreadable");
            }
            const accepted = reading.stats.usableReplies.original.accepted;
            const replyTable = selected.getByRole("table", {name:"Reply audit",exact:true});
            assert.equal(await replyTable.locator("tbody tr").first().locator("td").nth(1).textContent(),String(accepted));
            const pairTable = selected.getByRole("table", {name:"Eligible follow-up pairs and gains among initial misses"});
            const freePairs = reading.stats.paired.free;
            assert.equal(await pairTable.locator("tbody tr").nth(1).locator("td").nth(2).textContent(), String(freePairs.scheduled - freePairs.eligible));
            assert.equal(await selected.locator(".evidence blockquote").first().textContent(), reading.example.question);
            await selected.getByRole("button", { name: "Less detail", exact: true }).click();
            assert.equal(await selected.locator(".wording").textContent(), reading.less);
        }
        await page.locator("#theme").click();
        assert.equal(await page.locator("html").evaluate(el => el.classList.contains("dark")), colorScheme !== "dark");
        await page.setViewportSize({ width: 390, height: 820 });
        assert(await routeMap.isVisible());
        assert.equal(await routeMap.getAttribute("href"), mapPath);
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true);
        assert.deepEqual(failures, []);
        await context.close();
    }
    for (const method of ["getItem", "setItem"]) {
        const context = await browser.newContext({ colorScheme: "light", reducedMotion: "reduce" });
        await context.addInitScript(method => {
            Storage.prototype[method] = () => { throw new DOMException("Storage denied", "SecurityError"); };
        }, method);
        const page = await context.newPage();
        const failures = [];
        page.on("pageerror", error => failures.push(error.message));
        await page.goto(base.toString());
        const table = page.getByRole("table", { name: "Test case findings" });
        await table.waitFor();
        assert.equal(await table.locator("tbody tr").count(), 3);
        for (const dark of [true, false]) {
            await page.locator("#theme").click();
            assert.equal(await page.locator("html").evaluate(el => el.classList.contains("dark")), dark);
        }
        assert.deepEqual(failures, []);
        await context.close();
    }
    const readme = await readFile(new URL("README.md", root), "utf8");
    const diagrams = [...readme.matchAll(/!\[[^\]\n]+\]\((docs\/diagrams\/[^)\s]+)\)/g)];
    assert.deepEqual(diagrams.map(match => match[1]), ["docs/diagrams/map.svg"]);
    const page = await browser.newPage({ viewport: { width: 850, height: 900 }, reducedMotion: "reduce" });
    const response = await page.goto(new URL(mapPath, base).href);
    assert(response.ok(), mapPath);
    const diagram = page.locator("svg");
    const bounds = await diagram.boundingBox();
    assert.equal(bounds.width, 850);
    const labels = await diagram.locator("text").evaluateAll(elements => elements.map(element => {
        const rect = element.getBoundingClientRect();
        return { x: rect.x, y: rect.y, right: rect.right, bottom: rect.bottom, text: element.textContent, size: parseFloat(getComputedStyle(element).fontSize) };
    }));
    assert(labels.length > 0);
    for (const [i, a] of labels.entries()) {
        assert(a.size >= 14 && a.x >= bounds.x && a.right <= bounds.x + bounds.width, a.text);
        assert(a.y >= bounds.y && a.bottom <= bounds.y + bounds.height, a.text);
        for (const b of labels.slice(i + 1))
            assert(a.x >= b.right || b.x >= a.right || a.y >= b.bottom || b.y >= a.bottom, a.text + " overlaps " + b.text);
    }
    const colours = await diagram.locator("path.route").evaluateAll(paths => {
        const unique = key => [...new Set(paths.filter(p => p.id.startsWith("key-") === key).map(p => p.getAttribute("stroke")))].sort();
        return {routes: unique(false), legend: unique(true)};
    });
    assert.equal(colours.routes.length, 4);
    assert.deepEqual(colours.legend, colours.routes, "The legend must explain every route colour.");
    const dots = diagram.locator(".motion");
    assert(await dots.count() > 0);
    assert.equal(await dots.filter({ visible: true }).count(), 0);
    await page.emulateMedia({ reducedMotion: "no-preference" });
    assert.equal(await dots.filter({ visible: true }).count(), await dots.count());
    const routesEndAtStations = await dots.evaluateAll(elements => {
        const stations = [...document.querySelectorAll("circle[cx][cy]")];
        return elements.every(dot => {
            const link = dot.querySelector("animateMotion mpath");
            const ref = link?.getAttribute("href") || link?.getAttribute("xlink:href");
            if (!ref?.startsWith("#")) return false;
            const route = document.getElementById(ref.slice(1));
            if (!(route instanceof SVGPathElement)) return false;
            const end = route.getPointAtLength(route.getTotalLength());
            return stations.some(ring => Math.hypot(ring.cx.baseVal.value - end.x, ring.cy.baseVal.value - end.y) < 0.1);
        });
    });
    assert(routesEndAtStations, "Each moving dot must follow a path ending at a station.");
    await page.close();
    console.log("Verified both themes, restricted storage, all cases and the route map.");
}
finally {
    await browser.close();
}
