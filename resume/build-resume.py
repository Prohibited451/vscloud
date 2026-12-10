#!/usr/bin/env python3
"""Render resume/resume.html to Vishal-Singh-D365-CE-Resume.pdf, then rebuild
the standalone portfolio (which inlines the PDF).

resume/resume.html is the source of truth for the résumé. Requires Node with
Playwright and Chromium, and Carlito or Calibri installed (both TrueType, so the
PDF embeds real fonts rather than Type 3 outlines).

Usage: python3 resume/build-resume.py
"""

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "resume" / "resume.html"
TARGET = ROOT / "Vishal-Singh-D365-CE-Resume.pdf"

RENDER = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(1);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + src, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const missing = await page.evaluate(() => !document.fonts.check('12px Carlito') && !document.fonts.check('12px Calibri'));
  if (missing) { console.error('Neither Carlito nor Calibri is installed; refusing to render with a fallback font.'); process.exit(2); }
  await page.pdf({ path: out, format: 'A4', preferCSSPageSize: true, printBackground: true,
                   tagged: true, outline: true });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def main() -> int:
    if not SOURCE.exists():
        print(f"missing {SOURCE}", file=sys.stderr)
        return 1
    subprocess.run(["node", "-e", RENDER, str(SOURCE), str(TARGET)], check=True)
    print(f"wrote {TARGET.name} ({TARGET.stat().st_size // 1024} KB)")
    subprocess.run([sys.executable, str(ROOT / "build-standalone.py")], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
