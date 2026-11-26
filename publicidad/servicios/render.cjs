// Renderiza el overlay transparente cuadro por cuadro: node render.cjs overlay.html total carpeta fps
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [page, totalS, dir, fpsS] = process.argv.slice(2); const total = +totalS, fps = +fpsS;
  const tl = JSON.parse(fs.readFileSync(path.join(path.dirname(page), '_timeline.json'), 'utf8'));
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const n = Math.ceil(total * fps); const W = 4; const per = Math.ceil(n / W);
  await Promise.all([...Array(W).keys()].map(async w => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.goto('file://' + path.resolve(page)); await p.evaluate(() => document.fonts.ready);
    await p.evaluate(tl => window.init(tl), tl); await p.waitForTimeout(300);
    for (let i = w * per; i < Math.min(n, (w + 1) * per); i++) {
      await p.evaluate(t => window.setT(t), i / fps);
      await p.screenshot({ path: path.join(dir, String(i + 1).padStart(5, '0') + '.png'), omitBackground: true });
    }
  }));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
