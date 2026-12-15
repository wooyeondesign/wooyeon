"""서라방 건물 연필 도면 — 건축가가 그리는 순서대로 : 보조선 → 몸체(두 번 긋기) → 개구부 → 빗금(사사삭) → 비늘 → 소품·나무·이웃 → 바닥"""
import re, random, math
random.seed(11)
exec(open('' + __file__.replace('make-sketch.py', 'make-sketch-base.py') + '', encoding='utf-8').read().split('# 비늘 슬레이트')[0].split('random.seed(7)')[1])

def pts(d):
    """M/L/Z 로만 된 경로를 점 목록으로. 곡선이 있으면 None"""
    if re.search(r'[CcAaQqSs]', d): return None
    n = [float(x) for x in re.findall(r'-?\d+\.?\d*', d)]
    p = list(zip(n[0::2], n[1::2]))
    if d.strip().endswith('Z'): p.append(p[0])
    return p

def stroke(a, b, over=6, wob=1.2):
    """손으로 그은 직선 한 줄 : 양 끝을 살짝 지나치고, 가운데가 아주 조금 휜다"""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    o0, o1 = random.uniform(.4, 1) * over, random.uniform(.4, 1) * over
    j = lambda s=1: random.uniform(-wob, wob) * s
    sx, sy = x0 - ux * o0 + j(.5), y0 - uy * o0 + j(.5)
    ex, ey = x1 + ux * o1 + j(.5), y1 + uy * o1 + j(.5)
    mx, my = (x0 + x1) / 2 - uy * j(min(1.6, L / 90)), (y0 + y1) / 2 + ux * j(min(1.6, L / 90))
    return f"M{sx:.1f} {sy:.1f} Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}"

def hand(paths, over=6, wob=1.2, twice=0.0):
    out = []
    for d in paths:
        p = pts(d)
        if p is None: out.append(d); continue
        for a, b in zip(p, p[1:]):
            out.append(stroke(a, b, over, wob))
            if random.random() < twice: out.append(stroke(a, b, over * .5, wob * 1.4))   # 한 번 더 덧긋기
    return out

def zig(x0, y0, x1, y1, gap, slope=1.0, jitter=2.5):
    """사사삭 : 끊지 않고 왕복하는 빗금 한 줄 (영역은 clipPath 로 자른다)"""
    h = y1 - y0; d = []; x = x0 - h * slope; up = False
    while x < x1 + gap:
        a = (x + random.uniform(-jitter, jitter), y1 + 4); b = (x + h * slope + random.uniform(-jitter, jitter), y0 - 4)
        d += [b, a] if up else [a, b]; up = not up; x += gap * random.uniform(.8, 1.25)
    return 'M' + ' L'.join(f'{px:.1f} {py:.1f}' for px, py in d)

# 보조선 : 수평·수직 기준선과 소실 방향
guides = [stroke((60, 194), (640, 194), 26, .6), stroke((190, 150), (190, 800), 22, .6), stroke((527, 150), (527, 812), 22, .6),
          stroke((70, 762), (640, 762), 24, .6), stroke((527, 198), (640, 277), 10, .6), stroke((190, 198), (60, 302), 10, .6),
          stroke((237, 330), (237, 540), 8, .5), stroke((412, 330), (412, 540), 8, .5), stroke((215, 358), (436, 358), 8, .5), stroke((215, 515), (436, 515), 8, .5)]
scales = []
def patch(x0, x1, y0, y1, w=22, h=15, keep=.8):
    r = 0; y = y0
    while y < y1:
        x = x0 + (w / 2 if r % 2 else 0)
        while x + w <= x1:
            if random.random() < keep:
                jx, jy = random.uniform(-1, 1), random.uniform(-.8, .8)
                scales.append(f"M{x+jx:.1f} {y+jy:.1f} a{w/2:.1f} {h*.8+random.uniform(-1,1):.1f} 0 0 0 {w+random.uniform(-1.5,1.5):.1f} {random.uniform(-.8,.8):.1f}")
            x += w
        y += h; r += 1
patch(198, 330, 214, 300, keep=.85); patch(198, 250, 300, 345, keep=.6)
patch(420, 522, 590, 700, keep=.8); patch(440, 522, 216, 262, keep=.6); patch(200, 300, 610, 690, keep=.45)

clips = ('<defs>'
  '<clipPath id="skc-win"><path d="M243 364H406V509H243Z"/></clipPath>'
  '<clipPath id="skc-side"><path d="M527 198L590 242V752L527 768Z"/></clipPath>'
  '<clipPath id="skc-door"><path d="M330 568H497V766H330Z"/></clipPath>'
  '<clipPath id="skc-floor"><path d="M96 770H640V800H60Z"/></clipPath>'
  '<filter id="sk-pencil" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="4" result="w"/>'
  '<feDisplacementMap in="SourceGraphic" in2="w" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="d"/>'
  '<feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="9" result="g"/>'
  '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.42" result="m"/>'
  '<feComposite in="d" in2="m" operator="in"/></filter></defs>')

P = lambda d: f'<path d="{d}"/>'
def g(cls, paths, sw, extra=''): return f'<g class="sk {cls}" stroke-width="{sw}"{extra}>' + ''.join(P(d) for d in paths) + '</g>'
hatch = (g('sk--hatch', [zig(243, 364, 406, 509, 7.5, .9)], .9, ' clip-path="url(#skc-win)"')
       + g('sk--hatch sk--hatch2', [zig(527, 198, 590, 768, 9, .12, 2)], .8, ' clip-path="url(#skc-side)"')
       + g('sk--hatch sk--hatch3', [zig(330, 568, 497, 766, 13, .5)], .7, ' clip-path="url(#skc-door)"'))
floor = g('sk--hatch sk--hatch3', [zig(60, 770, 640, 800, 11, 1.6, 3)], .8, ' clip-path="url(#skc-floor)"')
pencil = ('<g class="sk-pencil" aria-hidden="true"><g transform="rotate(38)">'
          '<path d="M0 0L5.5 -15H-5.5Z" fill="#e9dcc3" stroke="#555" stroke-width=".7"/><path d="M0 0L2 -5.4H-2Z" fill="#333" stroke="none"/>'
          '<path d="M-5.5 -15H5.5V-96H-5.5Z" fill="#2a2a2a" stroke="#2a2a2a" stroke-width=".7"/><path d="M-1.6 -15V-96" stroke="#555" stroke-width="1.2"/></g></g>')
svg = ('<svg viewBox="0 100 670 760" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + clips
       + '<g class="sk-all" filter="url(#sk-pencil)">'
       + g('sk--guide', guides, .6) + g('sk--body', hand(body, 7, 1.1, .75), 1.5) + g('sk--open', hand(openings, 4, .9, .45), 1.25)
       + hatch + g('sk--scale', scales, .8) + g('sk--props', hand(props, 3, .8, .3), 1.1) + g('sk--tree', tree, 1.05)
       + g('sk--hanok', hand(hanok, 5, 1, .2), .95) + g('sk--ground', hand(ground, 8, 1.4, .3), .95) + floor + '</g>' + pencil + '</svg>')
fig = ('<figure class="sketch" data-sketch aria-label="비늘 모양 슬레이트 외벽의 2층 건물, 서라방 매장을 연필로 그린 도면">\n        '
       + svg + '\n        <figcaption>서라방 · 서울 종로구 서순라길 121</figcaption>\n      </figure>')
p = '/home/user/seorabang/index.html'
h = open(p, encoding='utf-8').read()
h, n = re.subn(r'<figure class="sketch".*?</figure>', lambda m: fig, h, flags=re.S)
open(p, 'w', encoding='utf-8').write(h)
print('replaced', n, 'paths', svg.count('<path'))
