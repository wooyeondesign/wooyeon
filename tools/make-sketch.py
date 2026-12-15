"""서라방 건물 투시도 (연필) — 건축가의 2점 투시 스케치.
3차원 좌표로 건물을 세우고 카메라로 투영한다. 수직선은 수직으로 유지(시프트 렌즈처럼 시선을 기울이지 않는다).
그리는 순서 : 소실점 보조선 → 매스 윤곽(덧긋기) → 개구부 → 비늘 슬레이트(줄 단위로 끝까지) → 음영 빗금 → 나무·이웃 한옥·사람 → 바닥"""
import re, random, math, os
random.seed(21)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── 카메라 ──
C = (5.4, 1.55, -12.5); TG = (-1.6, 1.55, 0.0); F = 1.0
def norm(v): l = math.sqrt(sum(a * a for a in v)); return tuple(a / l for a in v)
fw = norm(tuple(t - c for t, c in zip(TG, C))); rt = norm((fw[2], 0, -fw[0])); up = (0, 1, 0)
def proj(p):
    d = tuple(a - b for a, b in zip(p, C)); z = sum(a * b for a, b in zip(d, fw))
    return (sum(a * b for a, b in zip(d, rt)) / z, -sum(a * b for a, b in zip(d, up)) / z)

W, DP, H = 7.0, 5.2, 7.5            # 정면 폭, 측면 깊이, 높이 (비례용 추정치. 도면에 치수로 적지 않는다)
VB = (14, 56, 606, 396)
raw = [proj(p) for p in [(-W - 3.5, 0, -3), (DP * 0 + 5.5, 0, 6), (0, H + 1.2, 0), (-W, 0, 0)]]
xs = [p[0] for p in raw]; ys = [p[1] for p in raw]
S = 560 / (max(xs) - min(xs)); OX = 70 - min(xs) * S; OY = 80 - min(ys) * S
def P(x, y, z): a, b = proj((x, y, z)); return (a * S + OX, b * S + OY)
fr = lambda x, y, z=0.0: P(x, y, z)          # 정면 (z=0)
sd = lambda z, y, x=0.0: P(x, y, z)          # 측면 (x=0)
f1 = lambda v: f'{v:.1f}'
pt = lambda p: f'{f1(p[0])} {f1(p[1])}'

def stroke(a, b, over=6, wob=1.0):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    o0, o1 = random.uniform(.4, 1) * over, random.uniform(.4, 1) * over; j = lambda s=1: random.uniform(-wob, wob) * s
    mx, my = (x0 + x1) / 2 - uy * j(min(1.4, L / 120)), (y0 + y1) / 2 + ux * j(min(1.4, L / 120))
    return f"M{f1(x0-ux*o0+j(.4))} {f1(y0-uy*o0+j(.4))} Q{f1(mx)} {f1(my)} {f1(x1+ux*o1+j(.4))} {f1(y1+uy*o1+j(.4))}"
def poly(ps, over=5, wob=.9, twice=0.0, close=True):
    out = []; ps = list(ps) + ([ps[0]] if close else [])
    for a, b in zip(ps, ps[1:]):
        out.append(stroke(a, b, over, wob))
        if random.random() < twice: out.append(stroke(a, b, over * .5, wob * 1.3))
    return out
def area(ps): return 'M' + ' L'.join(pt(p) for p in ps) + 'Z'
def hatch(ps, gap, ang=58, jitter=1.2, skip=0.0):
    """다각형의 경계 상자를 덮는 빗금을 한 줄씩 (영역은 clipPath 로 자른다). 왕복하지 않고 한 방향으로 긋는다 : 설계 스케치의 톤"""
    xs = [p[0] for p in ps]; ys = [p[1] for p in ps]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    t = math.tan(math.radians(90 - ang)); h = y1 - y0; out = []; x = x0 - h * t
    while x < x1:
        if random.random() >= skip:
            a = (x + random.uniform(-jitter, jitter), y1 + 2); b = (x + h * t + random.uniform(-jitter, jitter), y0 - 2)
            out.append(f"M{pt(a)} L{pt(b)}")
        x += gap * random.uniform(.82, 1.2)
    return out

# ── 매스 ──
A0, A1 = fr(-W, 0), fr(-W, H); B0, B1 = fr(0, 0), fr(0, H); C0, C1 = sd(DP, 0), sd(DP, H)
front = [A1, B1, B0, A0]; side = [B1, C1, C0, B0]
cap = [fr(-W - .08, H + .1), P(.08, H + .1, -.08), sd(DP, H + .1, .08)]
# 소실점 보조선 : 윗변과 아랫변을 건물 밖으로 길게
def ext(a, b, k0, k1): return ((a[0] + (b[0] - a[0]) * -k0, a[1] + (b[1] - a[1]) * -k0), (a[0] + (b[0] - a[0]) * (1 + k1), a[1] + (b[1] - a[1]) * (1 + k1)))
guides = [stroke(*ext(A1, B1, .35, .25), 0, .5), stroke(*ext(A0, B0, .35, .2), 0, .5), stroke(*ext(B1, C1, .2, 1.1), 0, .5), stroke(*ext(B0, C0, .15, 1.3), 0, .5),
          stroke((B0[0], B0[1] + 26), (B1[0], B1[1] - 44), 0, .4), stroke((A0[0], A0[1] + 16), (A1[0], A1[1] - 30), 0, .4),
          stroke(fr(-W - .6, 1.55), sd(DP + 3, 1.55), 0, .4)]                       # 눈높이선
body = poly(front, 7, .9, .9) + poly([B1, C1, C0], 6, .9, .9, close=False) + [stroke(B0, C0, 6, .9)] + poly(cap, 5, .7, .5, close=False)
body += [stroke(fr(-W, .28), fr(0, .28), 3, .6), stroke(sd(0, .28), sd(DP, .28), 3, .6)]   # 기단

# ── 개구부 ──
def rect_f(x0, x1, y0, y1, z=0.0): return [fr(x0, y1, z), fr(x1, y1, z), fr(x1, y0, z), fr(x0, y0, z)]
def rect_s(z0, z1, y0, y1, x=0.0): return [sd(z0, y1, x), sd(z1, y1, x), sd(z1, y0, x), sd(z0, y0, x)]
win = rect_f(-5.7, -2.3, 3.9, 6.5); win_in = rect_f(-5.7, -2.3, 3.9, 6.5, .32)      # 2층 정사각 창 (깊은 창틀)
door = rect_f(-3.7, -.55, 0, 3.05); door_in = rect_f(-3.7, -.55, 0, 3.05, .18)
swin = rect_s(1.7, 3.0, 4.2, 5.6); swin_in = rect_s(1.7, 3.0, 4.2, 5.6, -.3)
canopy = [fr(-3.95, 3.2, -.75), fr(-.3, 3.2, -.75), fr(-.3, 3.08, -.75), fr(-3.95, 3.08, -.75)]
openings = (poly(win, 4, .7, .8) + poly(win_in, 2, .6, .2) + [stroke(win[i], win_in[i], 0, .4) for i in range(4)]
            + [stroke(fr(-4.0, 3.9, .32), fr(-4.0, 6.5, .32), 1, .5)]
            + poly(door, 4, .7, .7, close=False) + poly(door_in, 2, .6, .1, close=False)
            + [stroke(fr(-2.1, 0, .18), fr(-2.1, 3.05, .18), 2, .5), stroke(fr(-2.02, 0, .18), fr(-2.02, 3.05, .18), 2, .5),
               stroke(fr(-2.3, 1.0, .18), fr(-2.3, 1.5, .18), 0, .3), stroke(fr(-1.82, 1.0, .18), fr(-1.82, 1.5, .18), 0, .3)]
            + poly(canopy, 3, .6, .5) + [stroke(fr(-3.95, 3.2, -.75), fr(-3.95, 3.2, 0), 2, .5), stroke(fr(-.3, 3.2, -.75), fr(-.3, 3.2, 0), 2, .5),
                                         stroke(fr(-3.95, 3.2, 0), fr(-.3, 3.2, 0), 2, .5)]
            + poly(swin, 3, .6, .7) + poly(swin_in, 2, .5, .1) + [stroke(swin[i], swin_in[i], 0, .3) for i in range(4)]
            + poly(rect_f(-4.2, -3.9, 2.25, 2.6, -.04), 1, .4))                          # 작은 간판

# ── 비늘 슬레이트 : 줄마다 한 번에 긋는다. 위에서 아래로, 반 칸씩 어긋나게 ──
RH, SW = .36, .47
def rows(face, u0, u1, flip=False):
    out = []; j = 0; y = H - .12
    while y - RH > .3:
        n = int((u1 - u0) / SW); w = (u1 - u0) / n; off = (w / 2 if j % 2 else 0)
        d = ''; pen = False; u = u0 - off
        cells = []
        while u < u1 - 1e-6:
            a, b = max(u, u0), min(u + w, u1)
            if b - a > w * .25: cells.append((a, b, u + w / 2))
            u += w
        if flip: cells = [(u1 - (b - u0), u1 - (a - u0), u1 - (m - u0)) for a, b, m in cells][::1]
        for a, b, m in cells:
            jy = random.uniform(-.012, .012); dep = RH * random.uniform(.9, 1.02)
            p0, p1 = face(a, y + jy), face(b, y + jy)
            c = face(min(max(m, a), b) if (b - a) < w * .9 else (a + b) / 2, y - dep * 2 * ((b - a) / w) ** .6 + jy)
            if random.random() < .04: pen = False; continue
            d += (f"M{pt(p0)} " if not pen else '') + f"Q{pt(c)} {pt(p1)} "; pen = True
        if d: out.append(d.strip())
        y -= RH; j += 1
    return out
scale_f = rows(fr, -W, 0); scale_s = rows(sd, 0, DP)

# ── 주변 ──
def blob(cx, cy, r, n=9, k=.34):
    """잎 덩어리 : 끊지 않고 돌려 그린 느슨한 고리"""
    a0 = random.uniform(0, 6.28); ps = []
    for i in range(n + 2):
        a = a0 + i * 6.283 / n; rr = r * random.uniform(1 - k, 1 + k)
        ps.append((cx + rr * math.cos(a), cy + rr * .82 * math.sin(a)))
    d = f"M{pt(ps[0])}"
    for i in range(1, len(ps) - 1):
        m = ((ps[i][0] + ps[i + 1][0]) / 2, (ps[i][1] + ps[i + 1][1]) / 2); d += f" Q{pt(ps[i])} {pt(m)}"
    return d
tb = P(-W - .9, 0, -2.6); t1 = P(-W - .75, 3.3, -2.6); sc = (t1[1] - tb[1]) / -3.3
trunk = [f"M{f1(tb[0]-5)} {f1(tb[1])} C{f1(tb[0]-2)} {f1(tb[1]-sc)} {f1(t1[0]-6)} {f1(t1[1]+sc)} {f1(t1[0]-3)} {f1(t1[1])}",
         f"M{f1(tb[0]+6)} {f1(tb[1])} C{f1(tb[0]+7)} {f1(tb[1]-sc)} {f1(t1[0]+2)} {f1(t1[1]+sc)} {f1(t1[0]+4)} {f1(t1[1])}",
         f"M{pt(t1)} C{f1(t1[0]-8)} {f1(t1[1]-sc*.8)} {f1(t1[0]-30)} {f1(t1[1]-sc*1.3)} {f1(t1[0]-46)} {f1(t1[1]-sc*2.2)}",
         f"M{pt(t1)} C{f1(t1[0]+6)} {f1(t1[1]-sc)} {f1(t1[0]+22)} {f1(t1[1]-sc*1.7)} {f1(t1[0]+38)} {f1(t1[1]-sc*2.9)}",
         f"M{f1(t1[0]+2)} {f1(t1[1]-sc*.4)} C{f1(t1[0]-2)} {f1(t1[1]-sc*1.6)} {f1(t1[0]-8)} {f1(t1[1]-sc*2.6)} {f1(t1[0]-4)} {f1(t1[1]-sc*3.6)}"]
fc = (t1[0] - 4, t1[1] - sc * 2.9)
random.seed(8)
def branch(x, y, ang, ln, dep, out):
    """가지 : 위로 갈수록 가늘고 짧게 갈라진다. 잎은 그리지 않고 수형만 잡는다"""
    x1, y1 = x + ln * math.sin(ang), y - ln * math.cos(ang)
    cx, cy = (x + x1) / 2 + random.uniform(-.12, .12) * ln, (y + y1) / 2
    out.append(f"M{f1(x)} {f1(y)} Q{f1(cx)} {f1(cy)} {f1(x1)} {f1(y1)}")
    if dep:
        for k in range(2 if dep > 1 else random.choice((1, 2))):
            branch(x1, y1, ang + (random.uniform(.28, .6) * (1 if k else -1)) + random.uniform(-.1, .1), ln * random.uniform(.62, .78), dep - 1, out)
leaves = []
branch(t1[0], t1[1] + sc * .5, -.06, sc * 1.25, 4, leaves)
branch(t1[0] - 2, t1[1] + sc * .2, -.5, sc * 1.1, 3, leaves)
branch(t1[0] + 2, t1[1] + sc * .1, .46, sc * 1.05, 3, leaves)
crown = [blob(fc[0], fc[1] - sc * .1, sc * 2.25, 15, .1), blob(fc[0] + sc * .2, fc[1], sc * 2.1, 13, .13)]
# 이웃 한옥 지붕 (측면 뒤로)
hz = DP + .25
eave = [P(.3, 3.0, hz), P(1.5, 2.86, hz + .2), P(3.2, 2.95, hz + .4), P(4.6, 3.3, hz + .6)]
ridge = [P(.3, 4.5, hz + 1.5), P(2.2, 4.4, hz + 1.6), P(4.2, 4.62, hz + 1.8)]
def curve(ps): return f"M{pt(ps[0])} " + ' '.join(f"L{pt(p)}" for p in ps[1:])
hanok = [curve(eave), curve([(x, y + 4) for x, y in eave]), curve(ridge)] + [stroke(P(.3 + i * .48, 4.46, hz + 1.5 + i * .03), P(.3 + i * .5, 3.0 - (0.14 if 1 < i < 5 else 0), hz + i * .06), 1, .6) for i in range(1, 9)] \
        + [stroke(P(.9, 2.8, hz + .1), P(.9, 0, hz + .1), 2, .5), stroke(P(3.4, 2.8, hz + .4), P(3.4, 0, hz + .4), 2, .5), stroke(P(.9, 2.3, hz + .1), P(3.4, 2.3, hz + .4), 2, .5)]
# 벤치와 사람 (스케일)
bench = poly([fr(-6.5, .46, -1.0), fr(-4.5, .46, -1.0), fr(-4.5, .46, -.5), fr(-6.5, .46, -.5)], 3, .6, .3) + [stroke(fr(-6.4, .46, -1.0), fr(-6.4, 0, -1.0), 1, .4), stroke(fr(-4.6, .46, -1.0), fr(-4.6, 0, -1.0), 1, .4), stroke(fr(-6.5, .38, -1.0), fr(-4.5, .38, -1.0), 1, .4)]
hp = fr(-.2, 0, -2.4); hh = (hp[1] - fr(-.2, 1.7, -2.4)[1])
man = [f"M{f1(hp[0]-hh*.1)} {f1(hp[1])} L{f1(hp[0]-hh*.02)} {f1(hp[1]-hh*.48)} L{f1(hp[0]-hh*.13)} {f1(hp[1]-hh*.8)} L{f1(hp[0]+hh*.13)} {f1(hp[1]-hh*.8)} L{f1(hp[0]+hh*.03)} {f1(hp[1]-hh*.48)} L{f1(hp[0]+hh*.1)} {f1(hp[1])}",
       blob(hp[0], hp[1] - hh * .91, hh * .075, 7, .08)]
# 바닥 : 건물 앞 보도, 경계석, 소실점으로 모이는 줄눈
gnd = [stroke(fr(-W - 4, 0, -1.7), P(5, 0, -1.7), 0, .8), stroke(fr(-W - 4, 0, -1.85), P(5, 0, -1.85), 0, .8), stroke(fr(-W - 4.5, 0, -3.6), P(4, 0, -3.6), 0, 1),
       stroke(fr(-W - 2.6, 0), A0, 0, .7), stroke(C0, sd(DP + 3.2, 0), 0, .7)] + [stroke(fr(x, 0, -.02), fr(x, 0, -1.7), 0, .5) for x in (-8.4, -6.9, -5.4, -3.9, -2.4, -.9, .9, 2.4)]
shadow = [B0, C0, P(3.6, 0, DP - .6), P(3.2, 0, -1.2), P(0, 0, -.5)]

# ── 조립 ──
PATH = lambda d: f'<path d="{d}"/>'
def g(cls, paths, sw, extra=''): return f'<g class="sk {cls}" stroke-width="{sw}"{extra}>' + ''.join(PATH(d) for d in paths) + '</g>'
holes_f = area(front) + area(win) + area(door); holes_s = area(side) + area(swin)
defs = ('<defs>'
  f'<clipPath id="skc-front"><path clip-rule="evenodd" d="{holes_f}"/></clipPath><clipPath id="skc-side"><path clip-rule="evenodd" d="{holes_s}"/></clipPath>'
  f'<clipPath id="skc-win"><path d="{area(win_in)}"/></clipPath><clipPath id="skc-door"><path d="{area(door_in)}"/></clipPath><clipPath id="skc-swin"><path d="{area(swin_in)}"/></clipPath>'
  f'<clipPath id="skc-rev"><path clip-rule="evenodd" d="{area(win)}{area(win_in)}"/></clipPath>'
  f'<clipPath id="skc-shadow"><path d="{area(shadow)}"/></clipPath>'
  '<filter id="sk-pencil" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="4" result="w"/>'
  '<feDisplacementMap in="SourceGraphic" in2="w" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/>'
  '<feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="9" result="g"/>'
  '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.42" result="m"/>'
  '<feComposite in="d" in2="m" operator="in"/></filter></defs>')
pencil = ('<g class="sk-pencil" aria-hidden="true"><g transform="rotate(38)">'
          '<path d="M0 0L5.5 -15H-5.5Z" fill="#e9dcc3" stroke="#555" stroke-width=".7"/><path d="M0 0L2 -5.4H-2Z" fill="#333" stroke="none"/>'
          '<path d="M-5.5 -15H5.5V-96H-5.5Z" fill="#2a2a2a" stroke="#2a2a2a" stroke-width=".7"/><path d="M-1.6 -15V-96" stroke="#555" stroke-width="1.2"/></g></g>')
note1 = sd(DP * .62, 6.4); note2 = fr(-W + .9, 1.5)
notes = (f'<g class="sk-note"><path d="M{pt(note1)} L{f1(note1[0]+58)} {f1(note1[1]-64)} h36" stroke-width=".7"/><text x="{f1(note1[0]+60)}" y="{f1(note1[1]-70)}">천연 슬레이트 비늘 마감</text>'
         '</g>')
vb = f'{VB[0]} {VB[1]} {VB[2]} {VB[3]}'
svg = (f'<svg viewBox="{vb}" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + defs
       + '<g class="sk-all" filter="url(#sk-pencil)">'
       + g('sk--guide', guides, .55) + g('sk--body', body, 1.45) + g('sk--open', openings, 1.15)
       + g('sk--scale', scale_f, .7, ' clip-path="url(#skc-front)"') + g('sk--scale sk--scale2', scale_s, .7, ' clip-path="url(#skc-side)"')
       + g('sk--hatch sk--tone', hatch(side, 5.2, 62, 1.0), .75, ' clip-path="url(#skc-side)"')
       + g('sk--hatch sk--glass', hatch(win_in, 4.2, 48, .9, .0), .8, ' clip-path="url(#skc-win)"') + g('sk--hatch sk--deep', hatch(win, 2.4, 70, .6), .8, ' clip-path="url(#skc-rev)"')
       + g('sk--hatch sk--glass', hatch(swin_in, 3.2, 62, .7), .8, ' clip-path="url(#skc-swin)"')
       + g('sk--hatch sk--glass2', hatch(door_in, 7.5, 48, 1.2, .25), .7, ' clip-path="url(#skc-door)"')
       + g('sk--tree', trunk + leaves, .9) + g('sk--tree sk--crown', crown, .7) + g('sk--hanok', hanok, .9) + g('sk--props', bench + man, 1.0)
       + g('sk--ground', gnd, .8) + g('sk--hatch sk--cast', hatch(shadow, 5.5, 20, 1.2), .75, ' clip-path="url(#skc-shadow)"')
       + '</g>' + notes + pencil + '</svg>')
fig = ('<figure class="sketch" data-sketch aria-label="비늘 모양 슬레이트로 감싼 2층 건물, 서라방 매장을 연필로 그린 투시도">\n        '
       + svg + '\n        <figcaption>서라방 · 서울 종로구 서순라길 121</figcaption>\n      </figure>')
p = ROOT + '/index.html'
h = open(p, encoding='utf-8').read()
h, n = re.subn(r'<figure class="sketch" data-sketch.*?</figure>', lambda m: fig, h, count=1, flags=re.S)
open(p, 'w', encoding='utf-8').write(h)
print('replaced', n, 'paths', svg.count('<path'), 'rows', len(scale_f), len(scale_s))
