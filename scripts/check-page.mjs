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
const data = JSON.parse(await readFile(new URL("results/page.json", root), "utf8"));
const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || undefined });
try {
    for (const colorScheme of ["light", "dark"]) {
        const context = await browser.newContext({ colorScheme, reducedMotion: "reduce", viewport: { width: 1100, height: 1000 } });
        const page = await context.newPage();
        const failures = [];
        page.on("pageerror", error => failures.push(error.message));
        await page.goto(base.toString());
        const routeMap = page.getByRole("link", { name: "Route map", exact: true });
        assert(await routeMap.isVisible());
        assert.equal(await routeMap.getAttribute("href"), "../docs/diagrams/map.svg");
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
        assert.equal(await worked.locator(".owner-info h3").textContent(), data.worked.target);
        assert.equal(await worked.locator(".evidence blockquote").first().textContent(), data.worked.example.question);
        for (const reading of data.cases) {
            await page.locator("#case-picker").selectOption(reading.id);
            const selected = page.locator("#case-reading");
            assert.equal(await selected.locator(".owner-info h3").textContent(), reading.target);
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
        assert.equal(await routeMap.getAttribute("href"), "../docs/diagrams/map-mobile.svg");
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
    for (const [name, width] of [["map.svg", 850], ["map-mobile.svg", 360]]) {
        const page = await browser.newPage({ viewport: { width, height: 900 }, reducedMotion: "reduce" });
        const response = await page.goto(new URL("../docs/diagrams/" + name, base).href);
        assert(response.ok(), name);
        const diagram = page.locator("svg");
        const bounds = await diagram.boundingBox();
        assert.equal(bounds.width, width);
        const labels = await diagram.locator("text").evaluateAll(elements => elements.map(element => {
            const rect = element.getBoundingClientRect();
            return { x: rect.x, y: rect.y, right: rect.right, bottom: rect.bottom, text: element.textContent, size: parseFloat(getComputedStyle(element).fontSize) };
        }));
        assert(labels.length > 0);
        for (const [i, a] of labels.entries()) {
            assert(a.size >= 14 && a.x >= 0 && a.right <= width && a.y >= 0 && a.bottom <= bounds.height, a.text);
            for (const b of labels.slice(i + 1))
                assert(a.x >= b.right || b.x >= a.right || a.y >= b.bottom || b.y >= a.bottom, a.text + " overlaps " + b.text);
        }
        const dots = diagram.locator(".motion");
        assert(await dots.count() > 0);
        assert.equal(await dots.filter({ visible: true }).count(), 0);
        await page.emulateMedia({ reducedMotion: "no-preference" });
        const animatedRoutes = await dots.evaluateAll(elements => elements.map(dot => {
            const id = dot.querySelector("mpath").getAttribute("xlink:href");
            const route = document.querySelector(id);
            const end = route.getPointAtLength(route.getTotalLength());
            const rings = document.querySelectorAll(`circle[cx="${end.x}"][cy="${end.y}"]`);
            return getComputedStyle(dot).display !== "none" && rings.length === 2 ? id : null;
        }));
        assert.deepEqual(new Set(animatedRoutes), new Set(["#recipient", "#small", "#large", "#follow"]));
        await page.close();
    }
    const readme = new URL("README.md", root);
    const picture = (await readFile(readme, "utf8")).match(/<picture>[\s\S]*?<\/picture>/);
    assert(picture, "Missing route map in the README");
    for (const width of [390, 980]) {
        const page = await browser.newPage({ viewport: { width, height: 900 } });
        await page.goto(readme.href);
        await page.setContent('<style>img{max-width:100%}</style>' + picture[0]);
        for (const reducedMotion of ["reduce", "no-preference"]) {
            await page.emulateMedia({ reducedMotion });
            const name = reducedMotion === "reduce"
                ? (width <= 680 ? "images/map-mobile.png" : "images/map-850.png")
                : (width <= 680 ? "diagrams/map-mobile.svg" : "diagrams/map.svg");
            const expected = new URL("docs/" + name, root).href;
            await page.waitForFunction(url => document.images[0].currentSrc === url, expected);
            await page.locator("img").evaluate(image => image.decode());
            assert(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
        }
        await page.close();
    }
    console.log("Verified both themes, restricted storage, all cases and both route maps.");
}
finally {
    await browser.close();
}
