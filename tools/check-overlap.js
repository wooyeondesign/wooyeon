// 모바일 히어로 : 재생 내내 글자와 약과(가운데 큰 알, 위쪽 작은 알, 마지막 한 줄), 상자가 겹치는지 잰다
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); let bad = 0;
  await Promise.all([[390, 844], [390, 700], [414, 760], [360, 640], [375, 600], [320, 568]].map(async ([w, h]) => {
    const ctx = await b.newContext({ isMobile: true, hasTouch: true, viewport: { width: w, height: h } }); const p = await ctx.newPage(); await p.goto('http://localhost:8765/index.html'); const seen = new Set();
    for (let t = 0; t < 30; t++) {
      await p.waitForTimeout(1000);
      const r = await p.evaluate(() => {
        const vis = (e) => { const c = getComputedStyle(e); return +c.opacity > .25 && c.display !== 'none' && c.visibility !== 'hidden'; };
        const rect = (e, shrink = 0) => { const r = e.getBoundingClientRect(); return { l: r.left + r.width * shrink, t: r.top + r.height * shrink, r: r.right - r.width * shrink, b: r.bottom - r.height * shrink }; };
        const hit = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 2 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 2;
        const ygs = [...document.querySelectorAll('.yg')].filter(vis).map((e) => rect(e, .1));           // 그림 여백 10% 는 뺀다
        const box = rect(document.querySelector('.box__tray'), .16);
        const texts = [...document.querySelectorAll('.ft.is-on .ft__no, .ft.is-on .ft__name, .ft.is-on .ft__mood, .ft.is-on .ft__en, .ft.is-on .ft__desc, .hero__outro p, .hero__skip, .hero__again, .hero__intro p')].filter((e) => vis(e) && (e.closest('.hero__outro') ? +getComputedStyle(e.closest('.hero__outro')).opacity > .25 : true) && (e.closest('.hero__intro') ? +getComputedStyle(e.closest('.hero__intro')).opacity > .25 : true));
        const out = [];
        texts.forEach((e) => { const tr = rect(e); const name = e.className || e.parentElement.className; ygs.forEach((y) => { if (hit(tr, y)) out.push(name + ' × 약과'); }); if (hit(tr, box) && +getComputedStyle(document.querySelector('.box')).opacity > .2 && box.t < innerHeight) out.push(name + ' × 상자'); });
        return [...new Set(out)];
      });
      r.forEach((x) => { if (!seen.has(x)) { seen.add(x); console.log(`${w}×${h} @${t + 1}s  ${x}`); bad++; p.screenshot({ path: `shots9/ov-${w}x${h}-${t + 1}.jpg`, quality: 80 }); } });
    }
    await p.waitForTimeout(300); await p.close();
  }));
  console.log('겹침', bad); await b.close();
})();
