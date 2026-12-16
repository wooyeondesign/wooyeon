// 인앱 브라우저 흉내 : 스크롤하는 동안 화면 높이를 844 ↔ 760 으로 바꿔 가며, 머리말이 제자리에 있는지와 내용이 밀리는지 잰다
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const errs = [];
  for (const page of ['index.html', 'b2b.html']) {
    const ctx = await b.newContext({ isMobile: true, hasTouch: true, viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, userAgent: 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36 KAKAOTALK 10.8.1' }); const p = await ctx.newPage();
    p.on('pageerror', (e) => errs.push(e.message)); await p.goto('http://localhost:8765/' + page); await p.addStyleTag({ content: 'html{scroll-behavior:auto!important}' }); await p.waitForTimeout(1500);
    const H = await p.evaluate(() => document.documentElement.scrollHeight); let worstHead = 0, worstShift = 0, hidden = 0;
    for (let y = 0, i = 0; y < H - 900; y += 260, i++) {
      await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(90);
      const before = await p.evaluate(() => { const f = document.querySelector('footer'); return f.getBoundingClientRect().top + scrollY; });
      await p.setViewportSize({ width: 390, height: i % 2 ? 844 : 760 }); await p.waitForTimeout(140);
      const r = await p.evaluate(() => { const h = document.querySelector('[data-head]').getBoundingClientRect(); const f = document.querySelector('footer'); return { top: h.top, hid: document.querySelector('[data-head]').classList.contains('is-hidden'), foot: f.getBoundingClientRect().top + scrollY }; });
      worstHead = Math.max(worstHead, Math.abs(r.top)); worstShift = Math.max(worstShift, Math.abs(r.foot - before)); if (r.hid) hidden++;
    }
    console.log(page, '머리말이 위에서 벗어난 최대 px', worstHead.toFixed(1), '· 숨겨진 횟수', hidden, '· 주소창 변화로 내용이 밀린 최대 px', worstShift.toFixed(1));
    await p.close();
  }
  console.log(errs.join('|') || 'no errors'); await b.close();
})();
