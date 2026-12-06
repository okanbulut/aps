// Browser checks for the site. Run: node tests/browser/check.mjs (needs the `playwright` package and Chrome).
// Serves the repo under /aps/ to mimic GitHub Pages.
import { chromium } from "playwright";
import http from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join, resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".pdf": "application/pdf", ".mp4": "video/mp4", ".vtt": "text/vtt", ".md": "text/plain" };
const server = http.createServer(async (req, res) => {
  const url = decodeURIComponent(req.url.split("?")[0]);
  if (!url.startsWith("/aps/")) { res.writeHead(404); return res.end(); }
  try { const p = join(REPO, url.slice(5)); const b = await readFile(p); res.writeHead(200, { "content-type": TYPES[extname(p)] || "application/octet-stream" }); res.end(b); }
  catch { res.writeHead(404); res.end(); }
}).listen(8766);
const BASE = "http://localhost:8766/aps/";
const browser = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome" });
const results = [];
async function check(name, fn) {
  try { await fn(); results.push(["PASS", name]); } catch (e) { results.push(["FAIL", name, e.message]); }
}
async function open(path, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width: opts.width ?? 1280, height: 900 }, javaScriptEnabled: opts.js ?? true, acceptDownloads: true });
  const page = await ctx.newPage();
  // Stub the Cloudflare visitor counter so checks run offline and do not count as visits.
  await ctx.route("**/static.cloudflareinsights.com/**", r => r.fulfill({ status: 200, contentType: "text/javascript", body: "" }));
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("requestfailed", (r) => { if (!(r.resourceType() === "media" && /ERR_ABORTED/.test(r.failure()?.errorText ?? ""))) errors.push(`failed: ${r.url()}`); }); // browsers abort media preloads by design
  page.on("response", (r) => r.status() >= 400 && errors.push(`${r.status()}: ${r.url()}`));
  await page.goto(BASE + path, { waitUntil: "networkidle" });
  return { page, ctx, errors };
}

const PAGES = ["index.html", "aps.html", "project.html", "findings.html", "dashboard.html", "implications.html", "briefs.html", "team.html"];
for (const p of PAGES) {
  await check(`${p}: no console errors or 404s`, async () => {
    const { errors, ctx } = await open(p);
    await ctx.close();
    assert.deepEqual(errors, []);
  });
  await check(`${p}: no horizontal overflow at 360 px`, async () => {
    const { page, ctx } = await open(p, { width: 360 });
    const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    await ctx.close();
    assert.ok(over <= 1, `overflow ${over}px`);
  });
}

await check("dashboard: four views render SVG", async () => {
  const { page, ctx } = await open("dashboard.html");
  for (const id of ["v-countries", "v-indicators", "v-groups", "v-skills"]) {
    assert.ok(await page.locator(`#${id} svg`).count() > 0, id);
  }
  await ctx.close();
});
await check("dashboard: Norway + education shows not released", async () => {
  const { page, ctx } = await open("dashboard.html");
  await page.selectOption("#grp-country", "Norway");
  await page.selectOption("#grp-variable", "education");
  assert.match(await page.locator("#v-groups").innerText(), /not released by this country/i);
  await ctx.close();
});
await check("dashboard: small groups are labelled", async () => {
  const { page, ctx } = await open("dashboard.html");
  await page.selectOption("#grp-country", "Canada");
  await page.selectOption("#grp-variable", "employment");
  const txt = await page.locator("#v-groups").innerText();
  const data = JSON.parse(await readFile(join(REPO, "data/groups.json"), "utf8"));
  const few = data.rows.some((r) => r.country === "Canada" && r.variable === "employment" && r.status === "too_few");
  if (few) assert.match(txt, /too few respondents/);
  await ctx.close();
});
await check("dashboard: table toggle shows one row per country", async () => {
  const { page, ctx } = await open("dashboard.html");
  await page.locator("#v-countries button", { hasText: "Show as table" }).click();
  assert.equal(await page.locator("#v-countries table tbody tr").count(), 6);
  await ctx.close();
});
await check("dashboard: CSV download name", async () => {
  const { page, ctx } = await open("dashboard.html");
  const [dl] = await Promise.all([page.waitForEvent("download"), page.locator("#v-countries a", { hasText: "Download CSV" }).click()]);
  assert.equal(dl.suggestedFilename(), "aps-profiles-by-country.csv");
  await ctx.close();
});
await check("without JavaScript: content pages keep their text; dashboard explains", async () => {
  for (const p of ["index.html", "aps.html", "project.html", "implications.html", "team.html"]) {
    const { page, ctx } = await open(p, { js: false });
    const len = (await page.locator("main").innerText()).length;
    await ctx.close();
    assert.ok(len > 800, `${p} main text ${len}`);
  }
  const { page, ctx } = await open("dashboard.html", { js: false });
  assert.match(await page.locator("main").innerText(), /needs JavaScript/);
  await ctx.close();
});

await browser.close(); server.close();
for (const r of results) console.log(r.join("  "));
const failed = results.filter((r) => r[0] === "FAIL").length;
console.log(`${results.length - failed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
