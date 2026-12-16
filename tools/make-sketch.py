"""서라방 건물 연필 스케치 — 대표가 준 정면 사진(1127×1396)의 좌표를 그대로 따라 그린다.
정면(큰 정사각 창, 오른쪽 아래 출입문과 캐노피), 왼쪽으로 물러나는 옆면, 오른쪽 모서리를 깎은 좁은 면, 오른쪽 한옥, 왼쪽 가로수.
그리는 순서 : 보조선 → 매스 윤곽(덧긋기) → 개구부 → 비늘 슬레이트(줄 단위) → 음영 빗금 → 소품 → 나무 → 한옥 → 바닥"""
import re, random, math, os
random.seed(21)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f1 = lambda v: f'{v:.1f}'
pt = lambda p: f'{f1(p[0])} {f1(p[1])}'

# ── 사진에서 읽은 꼭짓점 ──
FR = [(338, 368), (803, 366), (803, 1147), (338, 1137)]      # 정면 : 좌상, 우상, 우하, 좌하
LF = [(206, 476), (338, 368), (338, 1137), (200, 1092)]      # 왼쪽 옆면
RT = [(803, 366), (892, 421), (890, 1136), (803, 1147)]      # 오른쪽 깎인 면
def quad(Q):
    tl, tr, br, bl = Q
    return lambda u, v: ((tl[0] + (tr[0] - tl[0]) * u) * (1 - v) + (bl[0] + (br[0] - bl[0]) * u) * v, (tl[1] + (tr[1] - tl[1]) * u) * (1 - v) + (bl[1] + (br[1] - bl[1]) * u) * v)
fr, lf, rt = quad(FR), quad(LF), quad(RT)

def stroke(a, b, over=6, wob=1.0):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    o0, o1 = random.uniform(.4, 1) * over, random.uniform(.4, 1) * over; j = lambda s=1: random.uniform(-wob, wob) * s
    mx, my = (x0 + x1) / 2 - uy * j(min(1.6, L / 120)), (y0 + y1) / 2 + ux * j(min(1.6, L / 120))
    return f"M{f1(x0-ux*o0+j(.4))} {f1(y0-uy*o0+j(.4))} Q{f1(mx)} {f1(my)} {f1(x1+ux*o1+j(.4))} {f1(y1+uy*o1+j(.4))}"
def poly(ps, over=5, wob=.9, twice=0.0, close=True):
    out = []; ps = list(ps) + ([ps[0]] if close else [])
    for a, b in zip(ps, ps[1:]):
        out.append(stroke(a, b, over, wob))
        if random.random() < twice: out.append(stroke(a, b, over * .5, wob * 1.3))
    return out
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def area(ps): return 'M' + ' L'.join(pt(p) for p in ps) + 'Z'
def hatch(ps, gap, ang=58, jitter=1.2, skip=0.0):
    xs = [p[0] for p in ps]; ys = [p[1] for p in ps]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    t = math.tan(math.radians(90 - ang)); h = y1 - y0; out = []; x = x0 - h * t
    while x < x1:
        if random.random() >= skip: out.append(f"M{pt((x + random.uniform(-jitter, jitter), y1 + 2))} L{pt((x + h * t + random.uniform(-jitter, jitter), y0 - 2))}")
        x += gap * random.uniform(.82, 1.2)
    return out
def blob(cx, cy, r, n=9, k=.34, sy=.82):
    a0 = random.uniform(0, 6.28); ps = []
    for i in range(n + 2):
        a = a0 + i * 6.283 / n; rr = r * random.uniform(1 - k, 1 + k); ps.append((cx + rr * math.cos(a), cy + rr * sy * math.sin(a)))
    d = f"M{pt(ps[0])}"
    for i in range(1, len(ps) - 1): d += f" Q{pt(ps[i])} {pt(((ps[i][0] + ps[i + 1][0]) / 2, (ps[i][1] + ps[i + 1][1]) / 2))}"
    return d
def branch(x, y, ang, ln, dep, out, spread=(.26, .58)):
    x1, y1 = x + ln * math.sin(ang), y - ln * math.cos(ang)
    out.append(f"M{f1(x)} {f1(y)} Q{f1((x + x1) / 2 + random.uniform(-.12, .12) * ln)} {f1((y + y1) / 2)} {f1(x1)} {f1(y1)}")
    if dep:
        for k in range(2 if dep > 1 else random.choice((1, 2))):
            branch(x1, y1, ang + random.uniform(*spread) * (1 if k else -1) + random.uniform(-.1, .1), ln * random.uniform(.62, .78), dep - 1, out, spread)

# ── 보조선 : 지붕선·바닥선을 건물 밖으로, 모서리 기준선 ──
def ext(a, b, k0, k1): return ((a[0] + (b[0] - a[0]) * -k0, a[1] + (b[1] - a[1]) * -k0), (a[0] + (b[0] - a[0]) * (1 + k1), a[1] + (b[1] - a[1]) * (1 + k1)))
guides = [stroke(*ext(FR[0], FR[1], .22, .2), 0, .5), stroke(*ext(FR[3], FR[2], .2, .18), 0, .5), stroke(*ext(LF[1], LF[0], .1, .55), 0, .5), stroke(*ext(RT[0], RT[1], .2, 1.0), 0, .5),
          stroke((338, 330), (338, 1170), 0, .4), stroke((803, 330), (803, 1180), 0, .4), stroke((400, 540), (400, 840), 0, .4), stroke((643, 540), (643, 840), 0, .4),
          stroke((360, 583), (690, 583), 0, .4), stroke((360, 800), (690, 800), 0, .4)]
# ── 매스 ──
cap = [(204, 468), (330, 360), (808, 358), (897, 414)]
body = poly(FR, 7, .9, .9) + poly([LF[1], LF[0], LF[3], LF[2]], 6, .9, .7, close=False) + poly([RT[0], RT[1], RT[2], RT[3]], 6, .9, .7, close=False) + poly(cap, 4, .7, .6, close=False)
# ── 개구부 ──
WIN = rect(400, 583, 643, 800); WIN_IN = rect(408, 591, 636, 793)
DOOR = rect(531, 872, 765, 1130); CAN = [(521, 857), (780, 857), (780, 869), (521, 869)]
SW = [(831, 597), (868, 611), (868, 712), (831, 700)]; SW_IN = [(838, 606), (862, 615), (862, 704), (838, 694)]
LOP = [(228, 884), (300, 876), (300, 1112), (228, 1096)]                      # 왼쪽 옆면의 밝은 개구부
PLATE = rect(497, 903, 526, 934)
openings = (poly(WIN, 4, .7, .9) + poly(WIN_IN, 2, .6, .2) + [stroke(WIN[i], WIN_IN[i], 0, .3) for i in range(4)] + [stroke((520, 591), (520, 793), 1, .5)]
            + poly(CAN, 3, .6, .6) + poly(DOOR, 3, .7, .7) + [stroke((630, 872), (630, 1130), 2, .5), stroke((637, 872), (637, 1130), 2, .5), stroke((637, 915), (765, 915), 1, .5), stroke((637, 1022), (765, 1022), 1, .5),
                                                             stroke((614, 985), (614, 1060), 0, .3), stroke((539, 880), (539, 1124), 1, .4), stroke((757, 880), (757, 1124), 1, .4)]
            + poly(SW, 3, .6, .7) + poly(SW_IN, 2, .5, .1) + [stroke(SW[i], SW_IN[i], 0, .3) for i in range(4)]
            + poly(LOP, 3, .6, .5) + [stroke((240, 1010), (296, 1004), 1, .5), stroke((240, 1010), (240, 1094), 1, .5)]
            + poly(PLATE, 1, .4, .3) + [stroke((806, 838), (826, 846), 0, .3), stroke((826, 846), (812, 856), 0, .3), stroke((812, 856), (806, 838), 0, .3)])
# ── 비늘 슬레이트 : 세 면 모두, 줄마다 한 번에 ──
def rows(face, cols, nrows, v0=.012, v1=.985):
    out = []; rh = (v1 - v0) / nrows
    for j in range(nrows):
        v = v0 + j * rh; w = 1 / cols; u = -(w / 2 if j % 2 else 0); d = ''; pen = False
        while u < 1 - 1e-6:
            a, b = max(u, 0), min(u + w, 1)
            if b - a > w * .25:
                jv = random.uniform(-.0008, .0008); frac = (b - a) / w
                p0, p1, c = face(a, v + jv), face(b, v + jv), face((a + b) / 2, v + rh * 1.9 * frac ** .6 * random.uniform(.92, 1.03))
                if random.random() < .035: pen = False
                else: d += (f"M{pt(p0)} " if not pen else '') + f"Q{pt(c)} {pt(p1)} "; pen = True
            u += w
        if d: out.append(d.strip())
    return out
scale_f = rows(fr, 18, 35); scale_l = rows(lf, 7, 35); scale_r = rows(rt, 4, 35)
# ── 소품 : 벤치, 화분 ──
bench = poly(rect(357, 1098, 519, 1110), 3, .6, .4) + [stroke((362, 1110), (362, 1152), 1, .4), stroke((372, 1110), (372, 1152), 1, .4), stroke((504, 1110), (504, 1152), 1, .4), stroke((514, 1110), (514, 1152), 1, .4)]
pot = poly([(820, 1102), (860, 1102), (858, 1162), (822, 1162)], 2, .5, .3) + [f"M840 1102 C838 1070 842 1040 846 1010", f"M846 1010 C820 990 800 1000 806 1024 C820 1034 838 1026 846 1010", f"M846 1010 C870 980 900 992 892 1018 C876 1030 856 1024 846 1010",
      f"M843 1050 C818 1040 800 1052 808 1072 C824 1078 838 1066 843 1050", f"M844 1040 C868 1024 894 1040 884 1062 C868 1068 850 1058 844 1040", f"M846 1010 C836 978 850 956 866 962 C872 984 862 1002 846 1010", f"M846 1010 C826 984 808 960 822 950 C840 958 848 984 846 1010"]
# ── 나무 (왼쪽 앞) : 수형을 잡고 잎 덩어리는 느슨하게 ──
trunk = ["M72 1224 C78 1120 86 1000 96 890", "M100 1224 C102 1120 108 1000 116 892", "M96 890 C86 800 70 700 40 600", "M116 892 C120 800 150 700 210 610", "M106 880 C104 780 112 660 130 540"]
tw = []
random.seed(8)
branch(40, 600, -.3, 120, 3, tw); branch(210, 610, .5, 120, 3, tw); branch(130, 540, .02, 150, 3, tw); branch(150, 700, .9, 110, 2, tw)
leaves = [blob(cx, cy, r, 9, .22) for cx, cy, r in [(60, 330, 78), (150, 250, 70), (40, 470, 62), (200, 400, 84), (290, 520, 70), (130, 470, 66), (250, 640, 62), (90, 600, 54), (20, 230, 50), (330, 690, 44)]]
# ── 한옥 (오른쪽) ──
hanok = ["M893 548 C940 540 1000 520 1046 478", "M1046 478 C1070 520 1092 590 1112 652", "M893 600 C960 606 1040 630 1112 652", "M893 562 C950 556 1004 538 1042 506",
         "M910 598 L932 548", "M936 602 L962 541", "M964 607 L990 532", "M994 614 L1016 520", "M1024 622 L1040 512", "M1056 632 L1064 546", "M1084 642 L1086 590",
         stroke((893, 610), (893, 1130), 2, .5), stroke((1048, 680), (1048, 1100), 2, .5), stroke((893, 668), (1050, 668), 2, .5), stroke((972, 620), (1090, 660), 2, .5)] \
        + poly(rect(978, 706, 1046, 822), 2, .5, .2) + [stroke((1001, 706), (1001, 822), 0, .3), stroke((1024, 706), (1024, 822), 0, .3), stroke((978, 745), (1046, 745), 0, .3), stroke((978, 784), (1046, 784), 0, .3)] \
        + [stroke((893, 840), (1104, 846), 2, .5), stroke((893, 868), (1106, 880), 2, .5), stroke((893, 884), (1106, 896), 2, .5)] + [stroke((900 + i * 26, 842), (900 + i * 26, 868), 0, .3) for i in range(8)] \
        + poly(rect(972, 946, 1038, 1112), 2, .5, .3) + [stroke((1005, 946), (1005, 1112), 0, .3), stroke((925, 900), (925, 1126), 1, .4), stroke((1062, 900), (1062, 1100), 1, .4)] \
        + [stroke((930, 930 + i * 30), (968, 930 + i * 30), 0, .3) for i in range(6)]
# ── 바닥 : 보도와 경계석, 점자 블록 ──
gnd = ["M0 1040 C120 1100 220 1128 338 1140", stroke((803, 1148), (1127, 1110), 0, .7), "M0 1300 C300 1372 700 1360 1127 1168", "M40 1340 C330 1404 720 1392 1127 1196",
       stroke((120, 1160), (330, 1250), 0, .6), stroke((330, 1250), (560, 1196), 0, .6), stroke((430, 1160), (700, 1240), 0, .6), stroke((700, 1240), (980, 1150), 0, .6), stroke((230, 1290), (520, 1330), 0, .6)] \
      + poly([(380, 1246), (470, 1216), (700, 1262), (850, 1246), (760, 1280), (560, 1340), (370, 1304), (450, 1270)], 0, .8, 0)
shadow = [(338, 1137), (803, 1147), (890, 1136), (930, 1160), (700, 1200), (360, 1176)]

PATH = lambda d: f'<path d="{d}"/>'
def one(paths): return [' '.join(paths)]      # 빗금은 한 획으로 묶는다 : 화면이 매 프레임 다시 그릴 선의 수를 줄인다
def g(cls, paths, sw, extra=''): return f'<g class="sk {cls}" stroke-width="{sw}"{extra}>' + ''.join(PATH(d) for d in paths) + '</g>'
defs = ('<defs>'
  f'<clipPath id="skc-front"><path clip-rule="evenodd" d="{area(FR)}{area(WIN)}{area(DOOR)}{area(CAN)}{area(PLATE)}"/></clipPath>'
  f'<clipPath id="skc-left"><path clip-rule="evenodd" d="{area(LF)}{area(LOP)}"/></clipPath><clipPath id="skc-right"><path clip-rule="evenodd" d="{area(RT)}{area(SW)}"/></clipPath>'
  f'<clipPath id="skc-win"><path d="{area(WIN_IN)}"/></clipPath><clipPath id="skc-door"><path d="{area(DOOR)}"/></clipPath><clipPath id="skc-swin"><path d="{area(SW_IN)}"/></clipPath>'
  f'<clipPath id="skc-rev"><path clip-rule="evenodd" d="{area(WIN)}{area(WIN_IN)}"/></clipPath><clipPath id="skc-shadow"><path d="{area(shadow)}"/></clipPath>'
  '<filter id="sk-pencil" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="4" result="w"/>'
  '<feDisplacementMap in="SourceGraphic" in2="w" scale="2.4" xChannelSelector="R" yChannelSelector="G" result="d"/>'
  '<feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="2" seed="9" result="g"/>'
  '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.42" result="m"/>'
  '<feComposite in="d" in2="m" operator="in"/></filter></defs>')
pencil = ('<g class="sk-pencil" aria-hidden="true"><g transform="rotate(38) scale(1.6)">'
          '<path d="M0 0L5.5 -15H-5.5Z" fill="#e9dcc3" stroke="#555" stroke-width=".7"/><path d="M0 0L2 -5.4H-2Z" fill="#333" stroke="none"/>'
          '<path d="M-5.5 -15H5.5V-96H-5.5Z" fill="#2a2a2a" stroke="#2a2a2a" stroke-width=".7"/><path d="M-1.6 -15V-96" stroke="#555" stroke-width="1.2"/></g></g>')
svg = ('<svg viewBox="0 150 1127 1260" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + defs
       + '<g class="sk-all">'
       + g('sk--guide', guides, 1.0) + g('sk--body', body, 2.5) + g('sk--open', openings, 1.9)
       + g('sk--scale', scale_f, 1.1, ' clip-path="url(#skc-front)"') + g('sk--scale', scale_l, 1.1, ' clip-path="url(#skc-left)"') + g('sk--scale sk--scale2', scale_r, 1.1, ' clip-path="url(#skc-right)"')
       + g('sk--hatch sk--tone', one(hatch(RT, 8, 64, 1.4)), 1.2, ' clip-path="url(#skc-right)"')
       + g('sk--hatch sk--glass', one(hatch(WIN_IN, 7, 48, 1.2)), 1.3, ' clip-path="url(#skc-win)"') + g('sk--hatch sk--deep', one(hatch(WIN, 3.6, 70, .8)), 1.3, ' clip-path="url(#skc-rev)"')
       + g('sk--hatch sk--glass', one(hatch(SW_IN, 5, 62, 1)), 1.3, ' clip-path="url(#skc-swin)"') + g('sk--hatch sk--glass2', one(hatch(DOOR, 12, 48, 1.6, .25)), 1.1, ' clip-path="url(#skc-door)"')
       + g('sk--props', bench + pot, 1.7)
       + g('sk--tree', trunk + tw, 1.6) + g('sk--tree sk--crown', leaves, 1.2)
       + g('sk--hanok', hanok, 1.5) + g('sk--ground', gnd, 1.3) + g('sk--hatch sk--cast', one(hatch(shadow, 9, 22, 1.6)), 1.2, ' clip-path="url(#skc-shadow)"')
       + '</g>' + pencil + '</svg>')
fig = ('<figure class="sketch" data-sketch aria-label="비늘 모양 슬레이트로 감싼 2층 건물, 서라방 매장 정면을 연필로 그린 스케치">\n        '
       + svg + '\n        <figcaption>서라방 · 서울 종로구 서순라길 121</figcaption>\n      </figure>')
p = ROOT + '/index.html'
h = open(p, encoding='utf-8').read()
h, n = re.subn(r'<figure class="sketch" data-sketch.*?</figure>', lambda m: fig, h, count=1, flags=re.S)
open(p, 'w', encoding='utf-8').write(h)
print('replaced', n, 'paths', svg.count('<path'))
