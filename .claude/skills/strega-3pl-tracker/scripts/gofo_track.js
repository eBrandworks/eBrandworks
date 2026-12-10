// Look up GOFO tracking numbers through the GOFO tracking page's own search and save the JSON it returns.
// Usage: node gofo_track.js out.json NUM1 NUM2 ...
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, ...nums] = process.argv.slice(2);
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    locale: 'en-US', viewport: { width: 1366, height: 900 } });
  const page = await ctx.newPage();
  const results = [];
  page.on('response', async r => {
    if (r.url().includes('/consignee/track/query/page')) {
      try { results.push(await r.json()); } catch (e) { console.log('json err', e.message); }
    }
  });
  await page.goto('https://www.gofo.com/us/track', { waitUntil: 'domcontentloaded', timeout: 45000 });
  await page.waitForTimeout(5000);
  const box = page.locator('input[placeholder*="Tracking"]').first();
  // one search per number, same as typing each one into the page and pressing Enter
  // the box turns each number into a tag on Enter; the orange Track button then searches all tags
  for (const n of nums) {
    await box.fill(n);
    await box.press('Enter');
    await page.waitForTimeout(300);
  }
  page.on('request', r => { if (r.url().includes('cnee-api')) console.log('REQ', r.url().slice(0, 120), (r.postData() || '').slice(0, 120)); });
  console.log('tags text:', (await page.locator('.waybillTags').first().innerText()).replace(/\s+/g, ' ').slice(0, 400));
  await page.locator('.track-btn button', { hasText: /^\s*track\s*$/i }).first().click({ timeout: 10000 });
  for (let k = 0; k < 40 && results.length === 0; k++) await page.waitForTimeout(500);
  if (!results.length) await page.screenshot({ path: out + '.png' });
  await page.waitForTimeout(3000);
  fs.writeFileSync(out, JSON.stringify(results, null, 1));
  console.log('responses', results.length);
  await browser.close();
})();
