/*
 * 수묵 배경 생성기 — 히어로 뒤 산수 레이어와 번짐(blot), 붓질, 한지 결을 만든다.
 * SVG 필터로 그린 뒤 Chromium으로 투명 PNG를 찍어낸다. (브라우저에서 실시간 필터를 돌리지 않기 위함)
 *
 *   node tools/make-ink.js        → assets/img/ink/*.png  (이후 tools/build-assets.sh 가 webp 로 변환)
 */
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.join(__dirname, '..', 'assets', 'img', 'ink');

function rng(seed) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

// 봉우리 하나: 종 모양 윤곽에 잔 떨림을 얹는다.
function peak(r, cx, base, w, h, sharp) {
  const n = 46;
  const pts = [];
  let drift = 0;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const bell = Math.pow(Math.sin(Math.PI * t), sharp);
    drift += (r() - 0.5) * 0.022;
    drift *= 0.82;
    const skew = 1 + 0.25 * Math.sin(t * 9 + cx);
    const y = base - h * Math.max(0, bell * skew + drift * bell);
    pts.push([cx - w / 2 + w * t, y]);
  }
  let d = `M ${pts[0][0].toFixed(1)} ${base + 40}`;
  pts.forEach((p) => (d += ` L ${p[0].toFixed(1)} ${p[1].toFixed(1)}`));
  d += ` L ${pts[n][0].toFixed(1)} ${base + 40} Z`;
  // 능선 왼쪽 어깨를 따라 긋는 짙은 준법(皴法) 선
  const a = Math.floor(n * 0.18), b = Math.floor(n * 0.56);
  let ridge = `M ${pts[a][0].toFixed(1)} ${pts[a][1].toFixed(1)}`;
  for (let i = a + 1; i <= b; i++) ridge += ` L ${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)}`;
  return { d, ridge };
}

function layer({ seed, W, H, peaks, ink, alpha, blur, disp, ridgeAlpha }) {
  const r = rng(seed);
  let defs = '', body = '';
  peaks.forEach((p, i) => {
    const { d, ridge } = peak(r, p.x, p.base, p.w, p.h, p.sharp || 1.5);
    const a = alpha * (p.a || 1);
    defs += `<linearGradient id="g${i}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="${ink}" stop-opacity="${a}"/>
      <stop offset=".22" stop-color="${ink}" stop-opacity="${a * 0.62}"/>
      <stop offset=".6" stop-color="${ink}" stop-opacity="${a * 0.2}"/>
      <stop offset=".92" stop-color="${ink}" stop-opacity="0"/></linearGradient>`;
    body += `<path d="${d}" fill="url(#g${i})"/>`;
    if (ridgeAlpha) body += `<path d="${ridge}" fill="none" stroke="${ink}" stroke-opacity="${ridgeAlpha * (p.a || 1)}" stroke-width="${p.rw || 5}" stroke-linecap="round" stroke-linejoin="round"/>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>${defs}
    <filter id="wet" x="-5%" y="-10%" width="110%" height="120%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.007 0.013" numOctaves="4" seed="${seed}" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="${disp}" xChannelSelector="R" yChannelSelector="G" result="d"/>
      <feGaussianBlur in="d" stdDeviation="${blur}" result="b"/>
      <feTurbulence type="fractalNoise" baseFrequency="0.004 0.009" numOctaves="3" seed="${seed + 7}" result="m"/>
      <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.9 0 0 0 0.4" result="mott"/>
      <feComposite in="b" in2="mott" operator="in" result="w"/>
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="${seed + 3}" result="g"/>
      <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.5 0 0 0 0.74" result="grain"/>
      <feComposite in="w" in2="grain" operator="in"/>
    </filter>
  </defs>
  <g filter="url(#wet)">${body}</g></svg>`;
}

const W = 2400, H = 1000;
// 산을 "그리지" 않는다. 옅은 능선 세 켜가 안개처럼 겹칠 뿐. 붓선·농묵·바위 없음.
const layers = {
  far: layer({ seed: 11, W, H, ink: '#8b8a86', alpha: 0.34, blur: 9, disp: 30, ridgeAlpha: 0,
    peaks: [ { x: 300, base: 800, w: 1300, h: 300, sharp: 1.2 }, { x: 1250, base: 820, w: 1300, h: 190, sharp: 1.1, a: 0.7 }, { x: 2150, base: 800, w: 1200, h: 340, sharp: 1.2 } ] }),
  mid: layer({ seed: 29, W, H, ink: '#6f6e6a', alpha: 0.4, blur: 6, disp: 26, ridgeAlpha: 0,
    peaks: [ { x: 60, base: 930, w: 1100, h: 330, sharp: 1.4 }, { x: 900, base: 950, w: 900, h: 150, sharp: 1.2, a: 0.6 }, { x: 1700, base: 950, w: 900, h: 170, sharp: 1.2, a: 0.6 }, { x: 2360, base: 930, w: 1000, h: 370, sharp: 1.4 } ] }),
  near: layer({ seed: 53, W, H, ink: '#4c4b48', alpha: 0.46, blur: 4, disp: 22, ridgeAlpha: 0,
    peaks: [ { x: -80, base: 1040, w: 900, h: 260, sharp: 1.5 }, { x: 2480, base: 1040, w: 900, h: 290, sharp: 1.5 } ] }),
};

// 번짐 — 물 먹은 종이에 먹 한 방울. CSS mask 로 써서 색은 코드에서 입힌다.
const blot = `<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900"><defs>
  <radialGradient id="r"><stop offset="0" stop-opacity=".5"/><stop offset=".55" stop-opacity=".62"/><stop offset=".8" stop-opacity=".95"/><stop offset=".9" stop-opacity=".5"/><stop offset="1" stop-opacity="0"/></radialGradient>
  <filter id="f" x="-20%" y="-20%" width="140%" height="140%">
    <feTurbulence type="fractalNoise" baseFrequency="0.011" numOctaves="4" seed="4" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="120" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feGaussianBlur in="d" stdDeviation="10" result="b"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="3" seed="9" result="m"/>
    <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.7 0 0 0 0.42" result="mm"/>
    <feComposite in="b" in2="mm" operator="in"/>
  </filter></defs><circle cx="450" cy="450" r="330" fill="url(#r)" filter="url(#f)"/></svg>`;

// 붓질 한 획 — 갈필(마른 붓) 결
const stroke = `<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="120" viewBox="0 0 1400 120"><defs>
  <linearGradient id="l"><stop offset="0" stop-opacity="0"/><stop offset=".03" stop-opacity="1"/><stop offset=".7" stop-opacity=".95"/><stop offset="1" stop-opacity="0"/></linearGradient>
  <filter id="f" x="-5%" y="-80%" width="110%" height="260%">
    <feTurbulence type="fractalNoise" baseFrequency="0.004 0.03" numOctaves="3" seed="2" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="26" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.003 0.42" numOctaves="2" seed="6" result="s"/>
    <feColorMatrix in="s" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  5 0 0 0 -1.9" result="ss"/>
    <feComposite in="d" in2="ss" operator="in"/>
  </filter></defs><path d="M30 62 C 300 44, 700 70, 1370 56" stroke="url(#l)" stroke-width="30" stroke-linecap="round" fill="none" filter="url(#f)"/></svg>`;

// 한지 결 — 이어 붙여도 티 나지 않는 타일
const paper = `<svg xmlns="http://www.w3.org/2000/svg" width="420" height="420"><defs>
  <filter id="f" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035 0.6" numOctaves="2" seed="3" stitchTiles="stitch" result="a"/>
    <feColorMatrix in="a" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.3  0 0 0 0 0.22  0.5 0 0 0 -0.2" result="fib"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="8" stitchTiles="stitch" result="b"/>
    <feColorMatrix in="b" type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.26  0 0 0 0 0.2  0.24 0 0 0 -0.06" result="gr"/>
    <feMerge><feMergeNode in="fib"/><feMergeNode in="gr"/></feMerge>
  </filter></defs><rect width="420" height="420" filter="url(#f)"/></svg>`;

(async () => {
  const browser = await chromium.launch();
  const shots = { far: [layers.far, W, H], mid: [layers.mid, W, H], near: [layers.near, W, H] };
  for (const [name, [svg, w, h]] of Object.entries(shots)) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    await page.setContent(`<body style="margin:0;background:transparent">${svg}</body>`);
    await page.screenshot({ path: path.join(OUT, name + '.png'), omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
    await page.close();
    console.log('ink:', name);
  }
  await browser.close();
})();
