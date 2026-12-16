/* 서라방 — 공통 동작 : 머리말, 메뉴, 등장, 가로 두루마리, 선물 세트 */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];

  /* 글자를 한 자씩 나눈다 (스크린리더에는 원문 그대로) */
  $$('[data-chars]').forEach((el) => {
    const text = el.textContent;
    el.setAttribute('aria-label', text);
    el.textContent = '';
    [...text].forEach((c, i) => {
      const s = document.createElement('span');
      s.className = 'ch'; s.textContent = c; s.style.setProperty('--i', i); s.setAttribute('aria-hidden', 'true');
      el.appendChild(s);
    });
  });

  /* 화면 높이 : 처음 열릴 때 한 번 재서 고정한다. 휴대폰은 가로세로를 돌려 너비가 바뀔 때만 다시 잰다
     (인앱 브라우저는 스크롤하며 화면 높이를 계속 바꿔, 그대로 따라가면 내용이 위아래로 밀린다) */
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  let vw0 = innerWidth;
  addEventListener('resize', () => {
    if (!fine.matches && innerWidth === vw0) return;
    vw0 = innerWidth; document.documentElement.style.setProperty('--vh0', innerHeight / 100 + 'px');
  });

  /* 머리말 : 히어로에서는 투명, 그 뒤로는 종이색.
     넓은 화면에서는 내릴 때 숨고 올릴 때 나온다. 휴대폰에서는 늘 그 자리에 둔다
     (인앱 브라우저는 주소창이 들락거리며 스크롤 방향이 흔들려, 숨김이 덜렁거린다) */
  const head = $('[data-head]');
  const hero = $('[data-hero]');
  const canHide = matchMedia('(min-width: 901px) and (hover: hover)');
  let lastY = scrollY, ticking = false;
  const onScroll = () => {
    ticking = false;
    const y = scrollY;
    const heroEnd = hero ? hero.offsetTop + hero.offsetHeight * 0.5 : 40;
    head.classList.toggle('is-solid', y > heroEnd);
    if (!canHide.matches || document.body.classList.contains('menu-open')) head.classList.remove('is-hidden');
    else if (y > heroEnd + 200 && y > lastY + 6) head.classList.add('is-hidden');
    else if (y < lastY - 6) head.classList.remove('is-hidden');
    lastY = y;
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* 모바일 메뉴 */
  const menuBtn = $('[data-menu]');
  const drawer = $('#drawer');
  if (menuBtn && drawer) {
    const set = (open) => {
      drawer.hidden = !open;
      menuBtn.setAttribute('aria-expanded', open);
      menuBtn.textContent = open ? '닫기' : '메뉴';
      document.body.classList.toggle('menu-open', open);
      document.documentElement.style.overflow = open ? 'hidden' : '';
    };
    menuBtn.addEventListener('click', () => set(drawer.hidden));
    $$('a', drawer).forEach((a) => a.addEventListener('click', () => set(false)));
    addEventListener('keydown', (e) => e.key === 'Escape' && set(false));
  }

  /* 등장 */
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add('is-in');
      io.unobserve(e.target);
    });
  }, { rootMargin: '0px 0px -12% 0px', threshold: 0.08 });
  $$('[data-reveal]').forEach((el) => {
    if (el.dataset.reveal === 'stagger') [...el.children].forEach((c, i) => c.style.setProperty('--n', i));
    if (el.dataset.reveal === 'draw') el.querySelectorAll('path').forEach((p, i) => { p.setAttribute('pathLength', 1); p.style.setProperty('--k', i); });
    io.observe(el);
  });

  /* 화면을 덮는 사진 : 들어올 때 천천히 제자리로 */
  const seen = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && e.target.classList.add('is-seen')), { threshold: 0.2 });
  $$('.dress__full').forEach((f) => seen.observe(f));

  /* 일곱 가지 맛 : 세로로 내리면 가로로 펼쳐진다 (넓은 화면에서만) */
  const hs = $('[data-hscroll]');
  if (hs) {
    const track = $('[data-track]', hs);
    const hint = $('.flavors__hint i', hs);
    const wide = matchMedia('(min-width: 901px)');
    let dist = 0, cur = 0, target = 0, raf = 0;
    const measure = () => {
      if (!wide.matches || reduce) { hs.style.height = ''; track.style.transform = ''; dist = 0; return; }
      dist = Math.max(0, track.scrollWidth - innerWidth);
      hs.style.height = innerHeight + dist + 'px';
      update(true);
    };
    const update = (jump) => {
      if (!dist) return;
      const p = Math.min(1, Math.max(0, (scrollY - hs.offsetTop) / dist));
      target = p;
      if (jump) cur = p;
      if (!raf) raf = requestAnimationFrame(tick);
    };
    const tick = () => {
      raf = 0;
      cur += (target - cur) * 0.14;
      if (Math.abs(target - cur) < 0.0004) cur = target;
      track.style.transform = `translate3d(${(-cur * dist).toFixed(1)}px,0,0)`;
      if (hint) hint.style.setProperty('--hp', cur.toFixed(3));
      if (cur !== target) raf = requestAnimationFrame(tick);
    };
    addEventListener('scroll', () => update(false), { passive: true });
    addEventListener('resize', measure);
    addEventListener('load', measure);
    measure();
  }

  /* 선물 세트 : 줄에 닿으면 사진이 바뀐다 */
  const list = $('[data-gift-list]');
  const stage = $('[data-gift-stage]');
  if (list && stage) {
    const rows = [...list.children];
    const imgs = $$('img', stage);
    const pick = (i) => {
      rows.forEach((r, k) => r.classList.toggle('is-on', k === i));
      imgs.forEach((im, k) => im.classList.toggle('is-on', k === i));
    };
    rows.forEach((r, i) => ['mouseenter', 'focus', 'click'].forEach((ev) => r.addEventListener(ev, () => pick(i))));
  }

  /* 기업 문의 : 서버 없이, 정리된 메일 초안으로 연다 */
  const form = $('[data-inquiry]');
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const d = new FormData(form);
      const lines = [
        `회사 · 기관명: ${d.get('company') || ''}`, `담당자: ${d.get('name') || ''}`, `연락처: ${d.get('phone') || ''}`,
        `용도: ${d.get('use') || ''}`, `희망 구성: ${d.get('set') || ''}`, `예상 수량: ${d.get('qty') || ''}`,
        `희망 납기: ${d.get('date') || ''}`, '', `${d.get('msg') || ''}`,
      ];
      const subject = `[기업 선물 문의] ${d.get('company') || ''}`;
      location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join('\n'))}`;
    });
  }

  requestAnimationFrame(() => document.documentElement.classList.add('is-ready'));
})();

/* 연필 그림(건물 도면, 약과, 상자) : 스크롤에 맞춰 그려진다 (앞으로도 뒤로도, 영상을 돌리듯) */
(() => {
  const figs = [...document.querySelectorAll('[data-sketch]')];
  if (!figs.length) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { figs.forEach((f) => f.classList.add('is-drawn')); return; }
  const clamp = (v) => Math.min(1, Math.max(0, v));
  figs.forEach((fig) => {
    const pencil = fig.querySelector('.sk-pencil');
    // 그리는 순서와 속도 : 긴 선은 조금 더 오래, 빗금과 비늘은 빠르게. 앞 선이 끝나기 전에 다음 선이 시작된다
    let t = 0;
    const items = [...fig.querySelectorAll('.sk-all path')].map((el) => {
      const len = el.getTotalLength();
      const scale = el.closest('.sk--scale'), quick = scale || el.closest('.sk--hatch');
      const d = Math.pow(len, 0.55) * (quick ? (scale ? 0.5 : 1.5) : 1);
      const it = { el, len, t0: t, d, f: 0 };
      t += d * (scale ? 0.35 : 0.72);
      el.style.strokeDasharray = len; el.style.strokeDashoffset = len;
      return it;
    });
    const total = items.length ? items[items.length - 1].t0 + items[items.length - 1].d : 1;
    let P = 0, S = 0, raf = 0;
    function frame() {
      raf = 0;
      S += (P - S) * 0.09;
      if (Math.abs(P - S) < 0.0004) S = P;
      const now = S * total;
      fig.style.setProperty('--p', S.toFixed(3));
      let tip = null;
      for (const it of items) {
        const f = clamp((now - it.t0) / it.d);
        if (f > 0 && f < 1) tip = [it, f];
        if (f === it.f) continue;                      // 이미 다 그렸거나 아직 차례가 아닌 선은 건드리지 않는다
        it.f = f; it.el.style.strokeDashoffset = (it.len * (1 - f)).toFixed(1);
      }
      if (pencil) {
        if (tip && S > 0.002 && S < 0.998) {
          const pt = tip[0].el.getPointAtLength(tip[0].len * tip[1]);
          pencil.setAttribute('transform', `translate(${pt.x.toFixed(1)} ${pt.y.toFixed(1)})`);
          pencil.style.opacity = 1;
        } else pencil.style.opacity = 0;
      }
      if (S !== P) raf = requestAnimationFrame(frame);
    }
    function onScroll() {
      const r = fig.getBoundingClientRect(), vh = innerHeight;
      const from = vh * 0.9, to = Math.max(vh * 0.14, Math.min(vh * 0.45, vh - r.height - 40));
      P = clamp((from - r.top) / (from - to));
      if (!raf) raf = requestAnimationFrame(frame);
    }
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', onScroll);
    onScroll();
  });
})();

/* 공급가 표 : 좁은 화면에서는 줄마다 카드로 풀어 보여 준다 (칸 이름을 각 칸에 붙여 둔다) */
(() => {
  document.querySelectorAll('.ptable').forEach((t) => {
    const heads = [...t.querySelectorAll('thead th')].map((th) => [...th.childNodes].map((n) => n.textContent.trim()).filter(Boolean).join(' '));
    t.querySelectorAll('tbody tr').forEach((tr) => [...tr.children].forEach((c, i) => c.setAttribute('data-label', heads[i] || '')));
  });
})();
