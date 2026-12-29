// Prints the press kit pages that press_kits.py writes. Run through press_kits.py.
// Needs playwright-core (npm i -g playwright-core, or NODE_PATH pointing at it) and a Chromium (CHROME=path).
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright-core');

const jobs = fs.readFileSync(process.argv[2], 'utf8').trim().split('\n').map(l => l.split('\t'));
const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
for (const [html, pdf] of jobs) {
  await page.goto('file://' + html, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => document.body.dataset.fit);
  const fit = await page.evaluate(() => document.body.dataset.fit);
  if (fit !== 'yes') console.warn('does not fit on one page:', html);
  await page.pdf({ path: pdf, format: 'Letter', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, preferCSSPageSize: true, pageRanges: '1' });
  console.log('printed', pdf.split('/').pop());
}
await browser.close();
