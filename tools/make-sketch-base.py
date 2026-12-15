"""서라방 건물 선 그림 — 대표님이 주신 실제 매장 사진의 윤곽을 따라 그린다. (비늘 슬레이트 외벽, 정사각 창, 깎인 모서리)"""
import re, random
random.seed(7)
P = lambda d, **k: f'<path d="{d}"/>'

body = [  # 건물 몸체
 "M190 198 L527 198", "M190 198 L190 756", "M527 198 L527 768", "M190 756 L330 762", "M497 767 L527 768",
 "M527 198 L590 242", "M590 242 L590 752", "M527 768 L590 752",
 "M190 198 L100 270", "M100 270 L96 736", "M96 736 L190 756",
 "M184 194 L531 194 L596 239",                                   # 지붕 두겁
]
openings = [
 "M237 358 L412 358 L412 515 L237 515 Z", "M243 364 L406 364 L406 509 L243 509 Z",     # 2층 큰 창
 "M548 370 L575 376 L575 452 L548 448 Z",                                               # 옆면 작은 창
 "M324 560 L506 560", "M324 566 L506 566", "M324 560 L324 566", "M506 560 L506 566",     # 캐노피
 "M330 568 L330 764", "M497 568 L497 767", "M402 568 L402 765", "M330 764 L497 767",     # 출입문
 "M402 600 L497 600", "M392 680 L392 752", "M330 596 L402 596",
 "M308 592 L326 592 L326 612 L308 612 Z",                                               # 작은 간판
 "M112 578 L165 574 L165 746 L112 738 Z",                                               # 옆면 개구부
]
props = [
 "M205 734 L322 736 L322 746 L205 744 Z", "M214 745 L214 768", "M313 747 L313 770",      # 벤치
 "M538 738 L564 738 L562 778 L540 778 Z",                                               # 화분
 "M551 738 C549 700 546 676 540 652", "M540 652 C524 640 522 660 536 668", "M546 676 C566 650 584 656 572 676",
 "M549 700 C530 690 524 706 540 714", "M550 712 C572 696 588 706 574 720", "M543 660 C548 634 566 630 562 650",
]
ground = [
 "M0 742 L96 736", "M590 752 L670 760", "M0 812 L330 790", "M330 790 L670 800",
 "M60 840 L300 824", "M380 830 L640 838", "M200 772 L200 800", "M440 772 L452 806", "M120 760 L96 800",
]
tree = [
 "M6 830 C10 700 2 600 18 470", "M18 470 C10 400 30 340 24 280", "M20 520 C50 470 70 430 84 380", "M22 380 C6 340 4 300 10 250",
 "M0 150 C30 110 70 130 60 170 C100 150 130 190 104 216 C150 220 170 270 136 292 C190 300 196 360 156 378 C200 400 190 460 150 466 C170 500 130 540 96 520 C80 560 30 560 20 524",
 "M40 240 C70 230 90 250 80 276", "M60 330 C96 322 116 346 100 370", "M30 420 C60 410 80 430 70 452",
]
hanok = [
 "M590 352 L670 318", "M590 364 L670 332", "M596 378 L670 350", "M620 380 L620 752", "M650 372 L650 756",
 "M590 540 L650 540", "M590 566 L650 566", "M600 540 L600 566", "M612 540 L612 566", "M632 540 L632 566", "M620 600 L650 600",
]
# 비늘 슬레이트 : 전부 그리지 않고 군데군데만
scales = []
def patch(x0, x1, y0, y1, w=22, h=15, keep=.8):
    r = 0
    y = y0
    while y < y1:
        x = x0 + (w / 2 if r % 2 else 0)
        while x + w <= x1:
            if random.random() < keep: scales.append(f"M{x:.0f} {y:.0f} a{w/2:.0f} {h*.8:.0f} 0 0 0 {w} 0")
            x += w
        y += h; r += 1
patch(198, 330, 214, 300, keep=.85); patch(198, 250, 300, 345, keep=.6)
patch(420, 522, 590, 700, keep=.8); patch(440, 522, 216, 262, keep=.6); patch(200, 300, 610, 690, keep=.45)

def g(cls, paths, sw): return f'<g class="sk {cls}" stroke-width="{sw}">' + ''.join(P(d) for d in paths) + '</g>'
svg = ('<svg viewBox="0 100 670 760" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
       + g('sk--body', body, 1.5) + g('sk--open', openings, 1.2) + g('sk--scale', scales, .7)
       + g('sk--props', props, 1.1) + g('sk--tree', tree, 1) + g('sk--hanok', hanok, .9) + g('sk--ground', ground, .9) + '</svg>')
fig = ('<figure class="sketch" data-reveal="draw" aria-label="비늘 모양 슬레이트 외벽의 2층 건물, 서라방 매장을 선으로 그린 그림">\n        '
       + svg + '\n        <figcaption>서라방 — 서울 종로구 서순라길 121</figcaption>\n      </figure>')
p = '/home/user/seorabang/index.html'
h = open(p, encoding='utf-8').read()
h, n = re.subn(r'<figure class="sketch".*?</figure>', lambda m: fig, h, flags=re.S)
open(p, 'w', encoding='utf-8').write(h)
print('replaced', n, 'scales', len(scales))
