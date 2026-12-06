// Renders scripts/og_card.html to assets/img/og-card.png (the link preview image).
// Run from a folder where the `playwright` package is installed:
//   node /path/to/aps/scripts/build_og_card.mjs
import { chromium } from 'playwright';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
await page.goto('file://' + path.join(root, 'scripts/og_card.html'));
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: path.join(root, 'assets/img/og-card.png') });
await browser.close();
