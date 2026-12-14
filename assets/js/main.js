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

  /* 머리말 : 히어로에서는 투명, 그 뒤로는 내릴 때 숨고 올릴 때 나온다 */
  const head = $('[data-head]');
  const hero = $('[data-hero]');
  let lastY = scrollY;
  const onScroll = () => {
    const y = scrollY;
    const heroEnd = hero ? hero.offsetTop + hero.offsetHeight - innerHeight * 0.5 : 40;
    head.classList.toggle('is-solid', y > heroEnd);
    head.classList.toggle('is-hidden', y > heroEnd + 200 && y > lastY + 2 && !document.body.classList.contains('menu-open'));
    if (y < lastY - 2) head.classList.remove('is-hidden');
    lastY = y;
  };
  addEventListener('scroll', onScroll, { passive: true });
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
