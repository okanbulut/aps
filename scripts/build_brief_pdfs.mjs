// Render each policy brief page to a two-page Letter PDF with headless Chrome.
// Run from a folder where the `playwright` package is installed:
//   node /path/to/aps/scripts/build_brief_pdfs.mjs
import { chromium } from "playwright";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SLUGS = ["profiles-not-scores", "teaching-aps", "people-tasks-technology"];
const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined });
const page = await browser.newPage();
let bad = 0;
for (const slug of SLUGS) {
  await page.goto(pathToFileURL(`${ROOT}/briefs/${slug}.html`).href, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  const out = `${ROOT}/assets/docs/briefs/${slug}.pdf`;
  await page.pdf({ path: out, format: "Letter", printBackground: true, preferCSSPageSize: true, tagged: true });
  const pages = (readFileSync(out, "latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
  console.log(`${slug}.pdf: ${pages} pages`);
  if (pages !== 2) bad++;
}
await browser.close();
process.exit(bad ? 1 : 0);
