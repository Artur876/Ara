// Рендерит кадры index.html в PNG через Chromium (Playwright).
// Использование: node render.js <outDir> [fps] [onlyTimes...]
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const DUR = 12.0;
const outDir = process.argv[2] || 'frames';
const fps = Number(process.argv[3] || 30);
const only = process.argv.slice(4).map(Number);

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => document.fonts.ready);

  if (only.length) {
    for (const t of only) {
      await page.evaluate(t => window.render(t), t);
      await page.screenshot({ path: path.join(outDir, `test_${t}.png`) });
    }
  } else {
    const total = Math.round(DUR * fps);
    for (let i = 0; i < total; i++) {
      const t = i / fps;
      await page.evaluate(t => window.render(t), t);
      const name = `f_${String(i).padStart(4, '0')}.png`;
      await page.screenshot({ path: path.join(outDir, name) });
    }
    console.log('frames:', total);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
