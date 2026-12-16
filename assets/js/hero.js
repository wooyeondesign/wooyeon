/*
 * 서라방 — 히어로 : 상자에서 한 알씩
 *
 * 진행도 p(0→1) 하나로 모든 것이 움직인다. p 는 스크롤이 아니라 시간으로 흐른다(한 화면, 자동 재생). 라이브러리 없음.
 *   0 ─ P0        로고가 물러나고 상자가 열린다
 *   P0 ─ P1       일곱 맛이 차례로 : 상자 → 가운데 → 위쪽 자리
 *   P1 ─ 1        일곱 알이 한 줄로 내려앉고 맺음 문장
 * 속도·간격을 바꾸려면 아래 T 만 고치면 된다.
 */
(() => {
  const hero = document.querySelector('[data-hero]');
  if (!hero) return;
  const stage = hero.querySelector('.hero__stage');
  const ygs = [...hero.querySelectorAll('.yg')];
  const fts = [...hero.querySelectorAll('.ft')];
  const mos = [...hero.querySelectorAll('.mo')];
  const slots = [...hero.querySelectorAll('.hero__slots li')];
  const inks = ['far', 'mid', 'near'].map((n) => hero.querySelector('.ink--' + n));
  const intro = hero.querySelector('.hero__intro');
  const outro = hero.querySelector('.hero__outro');
  const bloom = hero.querySelector('.hero__bloom');
  const box = hero.querySelector('.box');
  const sleeve = hero.querySelector('.box__sleeve');
  const N = ygs.length;

  const T = {
    P0: 0.04, P1: 0.86,          // 맛 구간의 시작과 끝
    rise: 0.42,                  // 구간 안에서 떠오르는 데 쓰는 비율
    exitAt: 0.8, exitLen: 0.32,  // 위쪽 자리로 물러나는 시점과 길이
    outroAt: 0.885, outroLen: 0.075,
    smooth: 0.12,               // 낮을수록 느긋하게 따라온다
    wait: 1100, play: 26000,     // 시작 전 머무는 시간, 전체 재생 시간(ms)
  };
  const seg = (T.P1 - T.P0) / N;

  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const outCubic = (t) => 1 - Math.pow(1 - t, 3);
  const inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W = 0, H = 0, ys = 0, G = null;

  function measure() {
    W = stage.clientWidth; H = stage.clientHeight; ys = ygs[0].offsetWidth;
    const narrow = W <= 900;
    const slotGap = Math.min(ys * 0.24, W * 0.115);
    const rowGap = Math.min(ys * 0.6, W * 0.128);
    G = {
      boxY: box.offsetTop + box.offsetHeight * 0.585 - H / 2,   // 속상자 안쪽 한가운데
      midY: -H * 0.075, midS: 1,
      slotY: -H / 2 + Math.max(104, H * 0.14),
      slotGap, slotScale: (slotGap * 0.95) / ys,
      rowGap, rowScale: (rowGap * 1.04) / ys, rowY: -H * 0.04,
    };
    if (narrow) {
      // 좁은 화면 : 위에서부터 차례로 쌓는다. 작은 약과 줄 → 글자 → 가운데 약과 → 상자. 서로 겹치지 않게 실제 높이를 잰다
      const VIS = 0.86;                                         // 약과 그림에서 약과가 차지하는 비율 (나머지는 그림자 여백)
      const head = 66, slotD = slotGap * 0.95 * VIS;
      G.slotY = -H / 2 + head + slotD / 2;
      const textTop = head + slotD + 14;
      fts.forEach((f) => { f.style.top = textTop + 'px'; });
      const textH = Math.max(...fts.map((f) => f.offsetHeight));
      const top = textTop + textH + 14, bottom = box.offsetTop - 10;
      G.midS = Math.min(1, Math.max(0.5, (bottom - top) / (ys * VIS)));
      G.midY = (top + bottom) / 2 - H / 2;
    } else fts.forEach((f) => { f.style.top = ''; });
    stage.style.setProperty('--mid-y', (G.midY + H / 2) + 'px');
    stage.style.setProperty('--mid-s', G.midS);
    slots.forEach((s, i) => { s.style.transform = `translate(${(i - (N - 1) / 2) * slotGap}px, ${G.slotY + H / 2}px)`; });
  }

  let p = 0, sp = 0, raf = 0, active = -2, live = false;

  function render() {
    const open = outCubic(clamp((sp - 0.004) / (T.P0 - 0.004)));
    const o = inOut(clamp((sp - T.outroAt) / T.outroLen));

    // 뒤 풍경 : 다가갈수록 천천히 벌어진다
    inks[0].style.transform = `translate3d(0,${(-sp * 3).toFixed(2)}%,0) scale(${(1 + sp * 0.05).toFixed(4)})`;
    inks[1].style.transform = `translate3d(0,${(-sp * 1.5).toFixed(2)}%,0) scale(${(1 + sp * 0.1).toFixed(4)})`;
    inks[2].style.transform = `translate3d(0,${(sp * 5).toFixed(2)}%,0) scale(${(1 + sp * 0.2).toFixed(4)})`;

    intro.style.opacity = (1 - clamp(sp / (T.P0 * 0.8))).toFixed(3);
    intro.style.transform = `translate3d(0,${(-open * H * 0.05).toFixed(1)}px,0)`;

    // 슬리브가 옆으로 빠지며 속상자가 드러난다
    sleeve.style.transform = `translate3d(${(open * 112).toFixed(2)}%,0,0)`;
    sleeve.style.opacity = (1 - clamp((open - 0.55) / 0.45)).toFixed(3);
    box._dy = o * H * 0.5;
    box.style.transform = `translate3d(0,${box._dy.toFixed(1)}px,0)`;

    let glow = 0, now = -1;
    for (let i = 0; i < N; i++) {
      const u = (sp - (T.P0 + i * seg)) / seg;
      const el = ygs[i];
      if (u <= 0) { el.style.opacity = 0; continue; }
      const r = outCubic(clamp(u / T.rise));
      const e = inOut(clamp((u - T.exitAt) / T.exitLen));
      const sx = (i - (N - 1) / 2) * G.slotGap;
      const rx = (i - (N - 1) / 2) * G.rowGap;
      // 상자 → 가운데
      // 속상자에 눕혀 있던 한 알이 들려 올라오며 정면을 향한다
      let x = 0, y = lerp(G.boxY, G.midY, r), s = lerp(0.36, G.midS, r);
      const flat = lerp(0.46, 1, outCubic(clamp(u / (T.rise * 0.8))));
      let rot = lerp(-28, 0, r);
      // 가운데 → 위쪽 자리
      x = lerp(x, sx, e); y = lerp(y, G.slotY, e); s = lerp(s, G.slotScale, e); rot = lerp(rot, 0, e);
      // 위쪽 자리 → 맺음 줄
      x = lerp(x, rx, o); y = lerp(y, G.rowY, o); s = lerp(s, G.rowScale, o);
      el.style.opacity = clamp(u / 0.09).toFixed(3);
      el.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) rotate(${rot.toFixed(2)}deg) scale(${s.toFixed(4)},${(s * flat).toFixed(4)})`;

      const g = clamp(u / 0.3) * (1 - clamp((u - 0.72) / 0.2));
      if (g > glow) glow = g;
      if (u > 0.16 && u < 0.8) now = i;
    }

    if (now !== active) {
      active = now;
      fts.forEach((f, i) => f.classList.toggle('is-on', i === now));
      mos.forEach((m, i) => m.classList.toggle('is-on', i === now));
      if (now >= 0) bloom.style.setProperty('--tint', fts[now].dataset.color);
    }
    bloom.style.opacity = (glow * 0.09).toFixed(3);
    bloom.style.transform = `translate3d(0,${G.midY.toFixed(1)}px,0) scale(${(0.8 + glow * 0.25).toFixed(3)})`;

    outro.style.opacity = clamp((sp - (T.outroAt + T.outroLen * 0.6)) / 0.03).toFixed(3);
    hero.classList.toggle('is-open', sp > 0.012);
    hero.classList.toggle('is-outro', o > 0.05);
  }

  /* 스크롤이 아니라 시간으로 흐른다 : 한 화면 안에서 영상처럼 재생되고, 끝나면 일곱 알이 놓인 채로 머문다 */
  let t0 = 0, played = 0, seen = true, last = 0;
  function tick(now) {
    raf = 0;
    if (!last) last = now;
    const dt = Math.min(64, now - last); last = now;
    if (seen && !document.hidden && played < T.wait + T.play) played += dt;
    p = clamp((played - T.wait) / T.play);
    sp += (p - sp) * T.smooth;
    if (Math.abs(p - sp) < 0.00015) sp = p;
    if (!live && p > 0) { live = true; hero.classList.add('is-live'); }
    render();
    if (p < 1 || sp !== p) raf = requestAnimationFrame(tick);
    else { last = 0; hero.classList.add('is-done'); }
  }
  const go = () => { if (!raf) { last = 0; raf = requestAnimationFrame(tick); } };
  const jump = (to) => { played = T.wait + T.play * to; hero.classList.remove('is-done'); if (to === 0) { sp = 0; active = -2; } go(); };
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) go(); }, { threshold: 0.25 }).observe(hero);
  document.addEventListener('visibilitychange', go);
  const again = hero.querySelector('.hero__again');
  if (again) again.addEventListener('click', () => jump(0));
  const skip = hero.querySelector('.hero__skip');
  if (skip) skip.addEventListener('click', (e) => { e.preventDefault(); jump(1); });

  if (reduce) {
    // 움직임 없이 : 일곱 알이 나란히 놓인 한 장
    hero.classList.add('is-static');
    measure(); sp = p = 1; render();
    outro.style.opacity = 1;
    addEventListener('resize', () => { if (stage.clientWidth === W && Math.abs(stage.clientHeight - H) < 2) return; measure(); render(); });
    return;
  }

  const init = () => { measure(); render(); go(); };
  addEventListener('resize', () => { if (stage.clientWidth === W && Math.abs(stage.clientHeight - H) < 2) return; measure(); render(); });
  addEventListener('load', init);
  init();
})();
