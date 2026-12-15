"""연필로 그린 약과 한 알(메인 기업 선물 섹션)과 약과 상자(문의하기 페이지). 그리는 순서 : 보조선 → 윤곽 → 안쪽 무늬 → 빗금"""
import re, random, math, os
random.seed(5)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f1 = lambda v: f'{v:.1f}'

def stroke(a, b, over=6, wob=1.2):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    o0, o1 = random.uniform(.4, 1) * over, random.uniform(.4, 1) * over; j = lambda s=1: random.uniform(-wob, wob) * s
    mx, my = (x0 + x1) / 2 - uy * j(min(1.6, L / 90)), (y0 + y1) / 2 + ux * j(min(1.6, L / 90))
    return f"M{f1(x0-ux*o0+j(.5))} {f1(y0-uy*o0+j(.5))} Q{f1(mx)} {f1(my)} {f1(x1+ux*o1+j(.5))} {f1(y1+uy*o1+j(.5))}"

def ring(cx, cy, rx, ry, a0=0, a1=360, n=40, wob=.8, over=14):
    """손으로 돌려 그린 원(타원) : 시작과 끝이 살짝 겹친다"""
    pts = []
    for i in range(n + 1):
        t = math.radians(a0 - over / 2 + (a1 - a0 + over) * i / n)
        k = 1 + random.uniform(-wob, wob) / 100
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    return 'M' + ' L'.join(f'{f1(x)} {f1(y)}' for x, y in pts)

def petal(cx, cy, ang, r0, r1, w, sy=1.0):
    """꽃잎 한 장 : 안쪽 r0 에서 바깥 r1 까지 볼록한 고리"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def P(r, off):  # 반지름 r, 접선 방향 off
        return (cx + (r * ca - off * sa), cy + (r * sa + off * ca) * sy)
    j = lambda: random.uniform(-1.2, 1.2)
    p0, p1 = P(r0 + j(), -w * .42), P(r0 + j(), w * .42)
    c1, c2, tip1, tip2 = P(r1 * .97, -w * .62), P(r1 * .97, w * .62), P(r1 + 5 + j(), -w * .2), P(r1 + 5 + j(), w * .2)
    return (f"M{f1(p0[0])} {f1(p0[1])} C{f1(c1[0])} {f1(c1[1])} {f1(tip1[0])} {f1(tip1[1])} {f1(P(r1+j(),0)[0])} {f1(P(r1,0)[1])} "
            f"C{f1(tip2[0])} {f1(tip2[1])} {f1(c2[0])} {f1(c2[1])} {f1(p1[0])} {f1(p1[1])}")

def zig(x0, y0, x1, y1, gap, slope=1.0, jitter=2.5):
    h = y1 - y0; d = []; x = x0 - h * slope; up = False
    while x < x1 + gap:
        a = (x + random.uniform(-jitter, jitter), y1 + 4); b = (x + h * slope + random.uniform(-jitter, jitter), y0 - 4)
        d += [b, a] if up else [a, b]; up = not up; x += gap * random.uniform(.8, 1.25)
    return 'M' + ' L'.join(f'{f1(px)} {f1(py)}' for px, py in d)

P = lambda d: f'<path d="{d}"/>'
def g(cls, paths, sw, extra=''): return f'<g class="sk {cls}" stroke-width="{sw}"{extra}>' + ''.join(P(d) for d in paths) + '</g>'
def filt(i): return (f'<filter id="sk-pencil{i}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{4+i}" result="w"/>'
  '<feDisplacementMap in="SourceGraphic" in2="w" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/>'
  f'<feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="{9+i}" result="g"/>'
  '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.42" result="m"/><feComposite in="d" in2="m" operator="in"/></filter>')
PENCIL = ('<g class="sk-pencil" aria-hidden="true"><g transform="rotate(38)">'
          '<path d="M0 0L5.5 -15H-5.5Z" fill="#e9dcc3" stroke="#555" stroke-width=".7"/><path d="M0 0L2 -5.4H-2Z" fill="#333" stroke="none"/>'
          '<path d="M-5.5 -15H5.5V-96H-5.5Z" fill="#8a8680" stroke="#8a8680" stroke-width=".7"/><path d="M-1.6 -15V-96" stroke="#b9b5ae" stroke-width="1.2"/></g></g>')

def yakgwa(cx, cy, R, sy=1.0, n=16, detail=True):
    """약과 한 알의 선들 (보조선, 윤곽, 무늬) 을 나눠서 돌려준다"""
    guide = [ring(cx, cy, R, R * sy, wob=.4, n=48), ring(cx, cy, R * .56, R * .56 * sy, wob=.4)]
    rot = random.uniform(0, 360 / n)
    outline = [petal(cx, cy, rot + i * 360 / n, R * .56, R, 2 * math.pi * R / n * .92, sy) for i in range(n)]
    inner = [ring(cx, cy, R * .53, R * .53 * sy, wob=1.2)]
    if detail:
        b = R * .105
        inner.append(ring(cx, cy, b, b * sy, wob=3, n=16, over=30))
        for i in range(6):
            t = math.radians(rot + i * 60); inner.append(ring(cx + R * .27 * math.cos(t), cy + R * .27 * math.sin(t) * sy, b, b * sy, wob=3, n=16, over=30))
        for i in range(n):  # 꽃잎 결 : 안쪽에서 바깥으로 짧게 한 줄
            t = math.radians(rot + i * 360 / n + random.uniform(-2, 2))
            inner.append(stroke((cx + R * .66 * math.cos(t), cy + R * .66 * math.sin(t) * sy), (cx + R * .86 * math.cos(t), cy + R * .86 * math.sin(t) * sy), 2, .8))
    return guide, outline, inner

# ── 1. 약과 한 알 ──
cx, cy, R = 250, 240, 170
gd, ol, inn = yakgwa(cx, cy, R)
gd = [stroke((cx - R - 46, cy), (cx + R + 46, cy), 10, .5), stroke((cx, cy - R - 46), (cx, cy + R + 46), 10, .5)] + gd
clip = (f'<defs><clipPath id="skc-yg"><path d="M{cx-R*.9} {cy+R*.15}A{R} {R} 0 0 0 {cx+R*.95} {cy+R*.1}L{cx+R*1.2} {cy+R*1.25}H{cx-R}Z"/></clipPath>'
        f'<clipPath id="skc-ygf"><ellipse cx="{cx+10}" cy="{cy+R+34}" rx="{R*1.05}" ry="20"/></clipPath>{filt(1)}</defs>')
svg1 = ('<svg viewBox="20 20 470 460" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + clip
        + '<g class="sk-all" filter="url(#sk-pencil1)">' + g('sk--guide', gd, .6) + g('sk--body', ol, 1.5) + g('sk--open', inn, 1.1)
        + g('sk--hatch', [zig(cx - R, cy - R * .2, cx + R * 1.1, cy + R * 1.2, 9, .8)], .9, ' clip-path="url(#skc-yg)" mask="url(#none)"')
        + g('sk--hatch sk--hatch2', [zig(cx - R * 1.1, cy + R + 14, cx + R * 1.2, cy + R + 54, 8, 1.4, 2)], .8, ' clip-path="url(#skc-ygf)"')
        + '</g>' + PENCIL + '</svg>')
svg1 = svg1.replace(' mask="url(#none)"', '')
fig1 = ('<figure class="sketch sketch--light bond__sketch" data-sketch aria-label="연필로 그린 약과 한 알">\n      ' + svg1 + '\n    </figure>')

# ── 2. 약과 상자 : 속상자에 네 알, 슬리브는 반쯤 빠져 있다 ──
T = [(70, 150), (410, 150), (470, 290), (10, 290)]            # 속상자 윗면 (뒤 왼, 뒤 오, 앞 오, 앞 왼)
D = 34
tray = [stroke(T[0], T[1], 7), stroke(T[1], T[2], 6), stroke(T[2], T[3], 8), stroke(T[3], T[0], 6),
        stroke(T[3], (T[3][0], T[3][1] + D), 4), stroke(T[2], (T[2][0], T[2][1] + D), 4), stroke((T[3][0], T[3][1] + D), (T[2][0], T[2][1] + D), 8),
        stroke((86, 162), (394, 162), 3, .8), stroke((394, 162), (444, 278), 3, .8), stroke((444, 278), (36, 278), 3, .8), stroke((36, 278), (86, 162), 3, .8)]
sleeve = [stroke((300, 138), (560, 138), 6), stroke((560, 138), (632, 300), 6), stroke((632, 300), (352, 300), 6), stroke((352, 300), (300, 138), 6),
          stroke((352, 300), (352, 338), 4), stroke((632, 300), (632, 338), 4), stroke((352, 338), (632, 338), 7)]
ygs = [[], [], []]
for (x, y) in [(118, 222), (212, 222), (306, 222)]:
    a, b, c = yakgwa(x, y, 40, .5, 14, False); ygs[0] += a[:1]; ygs[1] += b; ygs[2] += c
clip2 = ('<defs><clipPath id="skc-bx"><path d="M10 290H470V324H10Z"/></clipPath><clipPath id="skc-sl"><path d="M352 300H632V338H352Z"/></clipPath>'
         f'<clipPath id="skc-bf"><path d="M0 332H650V362H40Z"/></clipPath>{filt(2)}</defs>')
svg2 = ('<svg viewBox="-10 110 670 270" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + clip2
        + '<g class="sk-all" filter="url(#sk-pencil2)">'
        + g('sk--guide', [stroke((-4, 290), (650, 290), 6, .5), stroke((40, 150), (600, 150), 6, .5)] + ygs[0], .6)
        + g('sk--body', tray, 1.4) + g('sk--open', ygs[1] + ygs[2], 1.0) + g('sk--body', sleeve, 1.4)
        + g('sk--hatch', [zig(10, 290, 470, 324, 6, .5, 1.5)], .9, ' clip-path="url(#skc-bx)"')
        + g('sk--hatch sk--hatch2', [zig(352, 300, 632, 338, 9, .5, 1.5)], .8, ' clip-path="url(#skc-sl)"')
        + g('sk--hatch sk--hatch3', [zig(0, 332, 650, 362, 9, 1.6, 2)], .8, ' clip-path="url(#skc-bf)"')
        + '</g>' + PENCIL + '</svg>')
fig2 = ('<figure class="sketch inq__sketch" data-sketch aria-label="연필로 그린 서라방 약과 상자">\n          ' + svg2 + '\n        </figure>')

def put(path, pattern, fig, anchor, before=True):
    h = open(path, encoding='utf-8').read()
    h, n = re.subn(pattern, lambda m: fig, h, flags=re.S)
    if not n:
        assert anchor in h, anchor
        h = h.replace(anchor, (fig + '\n    ' + anchor) if before else (anchor + '\n        ' + fig), 1)
    open(path, 'w', encoding='utf-8').write(h)
put(ROOT + '/index.html', r'<figure class="sketch sketch--light bond__sketch".*?</figure>', fig1, '<header class="chapter chapter--light" data-reveal>\n      <span class="chapter__no">03</span>')
put(ROOT + '/b2b.html', r'<figure class="sketch inq__sketch".*?</figure>', fig2, '<div><dt>본사</dt><dd>서울 종로구 서순라길 121, 1층</dd></div>\n        </dl>', before=False)
print('ok', svg1.count('<path'), svg2.count('<path'))
