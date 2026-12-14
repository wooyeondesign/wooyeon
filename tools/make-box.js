/*
 * 히어로 상자 렌더 — 실제 패키지 구조 그대로 : 먹색 속상자(tray) + 흰 슬리브(sleeve).
 * 종이의 결, 두께, 모서리 하이라이트, 바닥 그림자까지 한 장씩 구워 낸다.
 *   node tools/make-box.js  →  assets/img/box/tray.webp, sleeve.webp (PIL 로 webp 변환은 README 참고)
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const root = path.join(__dirname, '..');
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(root, 'assets/img/brand/logo-black.png')).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(root, 'assets/fonts/serif-kr.woff2')).toString('base64');

const W = 1200, H = 600;
// 앞에서 살짝 내려다본 시점. 윗면은 사다리꼴, 앞면은 얇은 띠.
const F = { x0: 150, x1: 1050, yTop: 452, yBot: 520, bx0: 222, bx1: 978, yBack: 246 };
const top = `${F.bx0},${F.yBack} ${F.bx1},${F.yBack} ${F.x1},${F.yTop} ${F.x0},${F.yTop}`;
const defs = `
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="5" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .5 -.14" result="g"/>
    <feComposite in="g" in2="SourceAlpha" operator="in" result="gg"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="gg"/></feMerge>
  </filter>
  <filter id="b6" x="-50%" y="-300%" width="200%" height="700%"><feGaussianBlur stdDeviation="6"/></filter><filter id="b14" x="-50%" y="-300%" width="200%" height="700%"><feGaussianBlur stdDeviation="14"/></filter><filter id="b30" x="-50%" y="-400%" width="200%" height="900%"><feGaussianBlur stdDeviation="30"/></filter>
  <linearGradient id="wTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#efece7"/><stop offset="1" stop-color="#fdfcfa"/></linearGradient>
  <linearGradient id="wSheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff" stop-opacity=".5"/><stop offset=".62" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#8a8378" stop-opacity=".1"/></linearGradient>
  <linearGradient id="wFront" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9e5de"/><stop offset=".12" stop-color="#e2ded6"/><stop offset="1" stop-color="#cfcabf"/></linearGradient>
  <linearGradient id="kFront" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#262423"/><stop offset=".1" stop-color="#1a1918"/><stop offset="1" stop-color="#0c0c0b"/></linearGradient>
  <linearGradient id="kIn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0a0a"/><stop offset=".6" stop-color="#171615"/><stop offset="1" stop-color="#22201e"/></linearGradient>
  <clipPath id="topClip"><polygon points="${top}"/></clipPath>`;
const ground = `
  <ellipse cx="600" cy="528" rx="520" ry="30" fill="#2a241d" opacity=".2" filter="url(#b30)"/>
  <ellipse cx="600" cy="523" rx="455" ry="9" fill="#17130f" opacity=".42" filter="url(#b6)"/>`;

// 속상자 : 두꺼운 먹색 판지. 테두리 두께와 안쪽 벽의 어둠.
const rim = 20, ix0 = F.x0 + rim + 4, ix1 = F.x1 - rim - 4, iyF = F.yTop - 15, ibx0 = F.bx0 + rim, ibx1 = F.bx1 - rim, iyB = F.yBack + 13;
const tray = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${defs}</defs>${ground}
  <g filter="url(#paper)">
    <polygon points="${top}" fill="#1f1d1c"/>
    <rect x="${F.x0}" y="${F.yTop}" width="${F.x1 - F.x0}" height="${F.yBot - F.yTop}" fill="url(#kFront)"/>
    <polygon points="${ibx0},${iyB} ${ibx1},${iyB} ${ix1},${iyF} ${ix0},${iyF}" fill="url(#kIn)"/>
  </g>
  <polygon points="${ibx0},${iyB} ${ibx1},${iyB} ${ibx1 - 3},${iyB + 30} ${ibx0 + 3},${iyB + 30}" fill="#000" opacity=".55" filter="url(#b6)" clip-path="url(#topClip)"/>
  <polygon points="${ix0},${iyF} ${ix1},${iyF} ${ix1 - 6},${iyF - 34} ${ix0 + 6},${iyF - 34}" fill="#2b2826" opacity=".5"/>
  <polyline points="${F.bx0},${F.yBack} ${F.bx1},${F.yBack}" stroke="#6d6964" stroke-opacity=".5" stroke-width="1.2" fill="none"/>
  <line x1="${F.x0 + 1}" y1="${F.yTop}" x2="${F.x1 - 1}" y2="${F.yTop}" stroke="#8a857e" stroke-opacity=".55" stroke-width="1.4"/>
  <line x1="${ix0}" y1="${iyF}" x2="${ix1}" y2="${iyF}" stroke="#5a5651" stroke-opacity=".5" stroke-width="1"/>
  <rect x="${F.x0}" y="${F.yBot - 5}" width="${F.x1 - F.x0}" height="5" fill="#000" opacity=".5"/>
</svg>`;

// 슬리브 : 무광 백색지. 윗면에 로고, 낙관 대신 작은 붉은 점 하나, 그 아래 작은 글줄.
const cx = 600, ly = 322;
const sleeve = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${defs}
  <style>@font-face{font-family:S;src:url(${font})}</style></defs>
  <ellipse cx="600" cy="523" rx="455" ry="9" fill="#17130f" opacity=".3" filter="url(#b6)"/>
  <g filter="url(#paper)">
    <polygon points="${top}" fill="url(#wTop)"/>
    <rect x="${F.x0}" y="${F.yTop}" width="${F.x1 - F.x0}" height="${F.yBot - F.yTop}" fill="url(#wFront)"/>
  </g>
  <polygon points="${top}" fill="url(#wSheen)" opacity=".7"/>
  <g transform="translate(${cx} ${ly}) scale(1 .56)">
    <image href="${logo}" x="-118" y="-44" width="236" height="87" opacity=".93"/>
    <rect x="124" y="14" width="13" height="13" rx="1.5" fill="#b23a2b" opacity=".9"/>
    <text x="0" y="78" text-anchor="middle" font-family="S" font-size="13.5" fill="#6f6a63">종묘 돌담길, 한국의 맛을 선물합니다.</text>
  </g>
  <line x1="${F.x0 + 1}" y1="${F.yTop + .5}" x2="${F.x1 - 1}" y2="${F.yTop + .5}" stroke="#fff" stroke-opacity=".95" stroke-width="1.6"/>
  <line x1="${F.x0}" y1="${F.yTop + 3}" x2="${F.x1}" y2="${F.yTop + 3}" stroke="#b9b3a8" stroke-opacity=".35" stroke-width="2" filter="url(#b6)"/>
  <polyline points="${F.bx0},${F.yBack} ${F.x0},${F.yTop} ${F.x0},${F.yBot}" stroke="#b5afa4" stroke-opacity=".7" stroke-width="1.2" fill="none"/>
  <polyline points="${F.bx1},${F.yBack} ${F.x1},${F.yTop} ${F.x1},${F.yBot}" stroke="#a9a398" stroke-opacity=".8" stroke-width="1.2" fill="none"/>
  <line x1="${F.bx0}" y1="${F.yBack}" x2="${F.bx1}" y2="${F.yBack}" stroke="#c9c4ba" stroke-opacity=".8" stroke-width="1"/>
  <rect x="${F.x0}" y="${F.yBot - 7}" width="${F.x1 - F.x0}" height="7" fill="#7d766a" opacity=".22"/>
</svg>`;

(async () => {
  const b = await chromium.launch();
  for (const [name, svg] of [['tray', tray], ['sleeve', sleeve]]) {
    const pg = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
    await pg.setContent(`<body style="margin:0;background:transparent">${svg}</body>`);
    await pg.waitForTimeout(500);
    await pg.screenshot({ path: path.join(root, 'assets/img/box', name + '.png'), omitBackground: true });
    await pg.close();
  }
  await b.close(); console.log('box rendered');
})();
