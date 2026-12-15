// 줄바꿈 점검 : 의도한 줄 수(<br> + 1)보다 더 많이 꺾인 글, 마지막 줄에 한 낱말만 남은 글을 폭별로 찾는다
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); let total = 0;
  for (const page of ['index.html', 'b2b.html']) for (const w of [1920, 1680, 1440, 1280, 1100, 1024, 820, 430, 390, 360]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } }); await p.goto('http://localhost:8765/' + page); await p.waitForTimeout(700);
    const r = await p.evaluate(() => {
      const out = []; const sel = 'h1,h2,h3,.display,.pull q,.pull p,.hero__tag,.ft__name,.ft__mood,.hero__outro p,.gifts__name,.fcard h3,.fcard p,.occ__set,.flow b,.flow span,.why p,.vows p,.facts dt,.facts dd,.clients li,.chapter,.b-hero__lede,.dress__over p,.site-foot p,.deflist dt,.notes li,.steps span,.ties p,.prose p';
      document.querySelectorAll(sel).forEach((el) => {
        const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || !el.offsetParent) return;
        const rects = []; const walk = (n) => n.childNodes.forEach((c) => { if (c.nodeType === 3) { const rg = document.createRange(); rg.selectNodeContents(c); rects.push(...[...rg.getClientRects()].filter((q) => q.width > 1 && q.height > 4)); } else if (c.nodeType === 1 && /^(SPAN|EM|I|B|STRONG|A)$/.test(c.tagName) && getComputedStyle(c).display.startsWith('inline') && !c.matches('small')) walk(c); });
        walk(el);
        if (!rects.length) return; const tops = []; rects.forEach((q) => { if (!tops.some((t) => Math.abs(t.y - q.top) < q.height * .6)) tops.push({ y: q.top, w: 0 }); tops.find((t) => Math.abs(t.y - q.top) < q.height * .6).w += q.width; });
        const lines = tops.length, want = el.querySelectorAll('br').length + 1, head = /^H[123]$/.test(el.tagName) || el.matches('.display,.ft__name,.hero__tag,.gifts__name,.flow b,.chapter,.steps span,.facts dt,.clients li');
        const txt = el.textContent.trim().replace(/\s+/g, ' ').slice(0, 26); const last = tops[tops.length - 1].w, max = Math.max(...tops.map((t) => t.w));
        if (head && lines > want) out.push(`줄넘침 ${want}→${lines}  ${el.tagName}.${el.className}  "${txt}"`);
        else if (!head && lines > 1 && last < max * .22) out.push(`외톨이  ${lines}줄  ${el.tagName}.${el.className}  "${txt}"`);
        if (el.scrollWidth > el.clientWidth + 2 && cs.overflow === 'visible') out.push(`넘침  ${el.tagName}.${el.className} "${txt}"`);
      });
      return out;
    });
    if (r.length) { console.log(`── ${page} @${w}`); r.forEach((x) => console.log('   ' + x)); total += r.length; }
    await p.close();
  }
  console.log('합계', total); await b.close();
})();
