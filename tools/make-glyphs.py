"""작은 연필 그림 모음 — 재료(히어로), 원재료·공정·위생(만듦새), 선물 구성, 문의하기 페이지의 이유·배송·진행 순서.
모두 100×100 칸에 선으로만 그린다. 화면에 들어오면(.is-in / .is-on) 선이 그려진다 (main.css 의 .gl).
python3 tools/make-glyphs.py  →  index.html, b2b.html 의 <!--gl:이름--> … <!--/gl--> 자리를 채운다"""
import re, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
def ell(cx, cy, rx, ry=None): ry = rx if ry is None else ry; return f"M{f(cx-rx)} {f(cy)}a{f(rx)} {f(ry)} 0 1 0 {f(2*rx)} 0a{f(rx)} {f(ry)} 0 1 0 {f(-2*rx)} 0"
def rect(x, y, w, h): return f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z"
def seed(x, y, a=0): c, s = math.cos(a) * 4, math.sin(a) * 4; return f"M{f(x-c)} {f(y-s)}q{f(c-s)} {f(s+c)} {f(2*c)} {f(2*s)}q{f(-c+s)} {f(-s-c)} {f(-2*c)} {f(-2*s)}"
def cube(x, y, s): a, b = s * .87, s * .5; return [f"M{f(x)} {f(y)}l{f(a)} {f(-b)}l{f(a)} {f(b)}l{f(-a)} {f(b)}Z", f"M{f(x)} {f(y)}v{f(s)}l{f(a)} {f(b)}v{f(-s)}", f"M{f(x+2*a)} {f(y)}v{f(s)}l{f(-a)} {f(b)}"]
def flower(cx, cy, r0, r1, n, inner=True):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n; d = math.pi / n * .86
        P = lambda r, t: f"{f(cx + r*math.cos(t))} {f(cy + r*math.sin(t))}"
        out.append(f"M{P(r0, a-d)}C{P(r1*1.06, a-d*1.15)} {P(r1*1.06, a+d*1.15)} {P(r0, a+d)}")
    if inner:
        out.append(ell(cx, cy, r0 * .94)); b = r0 * .2
        out += [ell(cx, cy, b)] + [ell(cx + r0*.52*math.cos(k*math.pi/3), cy + r0*.52*math.sin(k*math.pi/3), b) for k in range(6)]
    return out
def grain():
    out = ["M50 96V34", "M50 80C40 74 34 64 32 52"]
    for i in range(5):
        y = 62 - i * 11
        out += [f"M50 {y}C40 {y-3} 38 {y-12} 43 {y-17}C50 {y-13} 52 {y-6} 50 {y}", f"M50 {y}C60 {y-3} 62 {y-12} 57 {y-17}C50 {y-13} 48 {y-6} 50 {y}"]
    return out + ["M50 18C45 12 47 5 50 2C53 5 55 12 50 18"]
def box(n, oranda=0):
    """선물 상자를 위에서 본 그림 : 약과 n 구, 오란다 줄"""
    cols = n // 2; w = 16 * cols + 8; ow = 13 * (1 if oranda else 0); x0 = 50 - (w + ow) / 2
    out = [rect(x0, 26, w + ow, 48)]
    for r in range(2):
        for c in range(cols):
            cx, cy = x0 + 12 + c * 16, 39 + r * 22; out += [ell(cx, cy, 6.4), ell(cx, cy, 3)]
    if oranda:
        out.append(f"M{f(x0+w)} 26v48")
        for k in range(oranda): h = 40 / oranda; out.append(rect(x0 + w + 2.5, 30 + k * h, ow - 5, h - 3))
    return out
def wall():
    out = ["M6 30C30 22 70 22 94 30", "M6 36C30 28 70 28 94 36"]
    for r, y in enumerate((42, 58, 74)):
        x = 6 - (9 if r % 2 else 0)
        while x < 92:
            w = 20 + (r * 7 + x) % 7; a, b = max(x, 6), min(x + w, 94)
            if b - a > 6: out.append(f"M{f(a+3)} {y}H{f(b-3)}q3 0 3 3v8q0 3 -3 3H{f(a+3)}q-3 0 -3 -3v-8q0 -3 3 -3")
            x += w + 2
    return out
DOC = ["M26 12H62L76 26V88H26Z", "M62 12V26H76"]
G = {
 'jar': ["M34 38C20 52 22 82 38 90H62C78 82 80 52 66 38", "M31 33H69", "M34 38H66", ell(50, 27, 13, 5), "M50 22V16", "M45 16H55", "M30 60C40 66 60 66 70 60"],
 'sesame': [seed(22, 30, .4), seed(48, 18, 1.2), seed(74, 34, -.5), seed(34, 62, 2.0), seed(62, 70, .2), seed(82, 62, 1.0), seed(18, 82, -.9), seed(52, 46, 2.6)],
 'choco': ["M16 40L62 24L86 56L40 74Z", "M39 32L63 65", "M28 57L74 40", "M16 40V46L40 80V74", "M40 80L86 62V56", "M10 84l13 -4l5 9l-13 4z", "M72 84l8 -3l3 6l-8 3z"],
 'pumpkin': [ell(50, 60, 36, 26), "M50 34C39 46 39 74 50 86", "M50 34C61 46 61 74 50 86", "M35 39C21 52 23 72 33 82", "M65 39C79 52 77 72 67 82", "M47 34C46 25 50 20 57 18", "M53 34C53 28 57 24 61 23"],
 'salt': cube(14, 46, 16) + cube(50, 30, 13) + cube(56, 66, 10) + [ell(30, 22, 1.6), ell(84, 54, 1.6), ell(38, 84, 1.6), ell(90, 80, 1.4), ell(46, 60, 1.3)],
 'citrus': [ell(48, 60, 30), "M38 33C38 20 58 20 58 33", "M56 24C66 10 82 10 90 18C82 30 68 32 56 24", "M56 24L88 18", ell(38, 56, 1.3), ell(56, 70, 1.3), ell(62, 50, 1.3), ell(44, 76, 1.3), ell(30, 68, 1.3)],
 'leaf': ["M50 96C50 72 47 50 52 22", "M50 62C30 58 18 42 20 28C36 30 48 44 50 62", "M20 28L50 62", "M51 48C70 46 84 32 82 16C66 18 54 32 51 48", "M82 16L51 48", "M52 22C45 14 47 7 53 2C58 8 58 15 52 22"],
 'peanut': ["M32 14C16 14 12 34 24 42C16 52 20 74 36 76C52 78 58 60 48 48C60 38 52 14 32 14Z", "M22 28C30 33 40 33 47 27", "M24 60C32 65 42 65 50 59", "M34 16V74", ell(76, 70, 11, 15), "M76 56V84", "M68 66C72 70 80 70 84 66"],
 'grain': grain(),
 'flower': flower(50, 50, 20, 40, 14),
 'glove': ["M34 94V62L23 45C20 39 27 35 31 41L38 52V23C38 16 46 16 46 23V46", "M46 46V17C46 10 54 10 54 17V46", "M54 46V21C54 14 62 14 62 21V48", "M62 48V31C62 24 70 24 70 31V68C70 82 64 94 64 94", "M32 84H66"],
 'box4': box(4), 'box4o': box(4, 3), 'box8': box(8), 'box8o': box(8, 4),
 'wall': wall(),
 'package': [rect(18, 36, 64, 46), "M18 48H82", rect(43, 36, 14, 46), "M50 36C40 22 28 24 30 32C32 38 44 38 50 36", "M50 36C60 22 72 24 70 32C68 38 56 38 50 36"],
 'globe': [ell(50, 50, 33), "M17 50H83", ell(50, 50, 14, 33), "M23 31C40 39 60 39 77 31", "M23 69C40 61 60 61 77 69"],
 'sample': ["M18 46L50 32L82 46L50 60Z", "M18 46V72L50 86V60", "M82 46V72L50 86", "M18 46L8 34L40 20L50 32", "M82 46L92 34L60 20L50 32"] + [ell(50, 46, 6.5, 3.6)],
 'chat': ["M12 18H62V48H34L24 58V48H12Z", "M24 29H50", "M24 37H42", "M42 58H88V84H78V93L67 84H42Z", "M52 68H78", "M52 75H68"],
 'doc': DOC + ["M36 42H66", "M36 54H66", "M36 66H56"],
 'doccheck': DOC + ["M36 40H66", "M36 50H60", "M36 72L46 82L68 58"],
 'truck': ["M6 34H58V72H6Z", "M58 46H78L93 59V72H58", "M64 51H76L84 59H64Z", ell(24, 74, 8), ell(76, 74, 8), "M18 46H46", "M18 55H38"],
 'seal': DOC + ["M34 40H66", "M34 50H58", ell(60, 70, 11), "M32 74C37 62 41 82 46 68"],
}
def svg(name, cls=''):
    k = 0; body = ''
    for d in G[name]:
        body += f'<path pathLength="1" style="--k:{k}" d="{d}"/>'; k += 1
    return f'<svg class="gl gl--{name}{(" " + cls) if cls else ""}" viewBox="0 0 100 100" aria-hidden="true">{body}</svg>'

MOTIF = ['original', 'brownie', 'pumpkin', 'salt', 'hallabong', 'matcha', 'peanut']
def motifs():
    """히어로의 재료 소묘 : 서라방 정물 사진을 연필 소묘로 바꾼 그림 (assets/img/motif). 떠오른 약과 뒤에 옅게 깔린다"""
    return ''.join(f'<div class="mo"><img src="assets/img/motif/{n}.webp" alt="" loading="lazy" decoding="async"></div>' for n in MOTIF)

for page in ('index.html', 'b2b.html'):
    p = os.path.join(ROOT, page); h = open(p, encoding='utf-8').read()
    def fill(m):
        name = m.group(1)
        return f'<!--gl:{name}-->' + (motifs() if name == 'motifs' else svg(name)) + '<!--/gl-->'
    h, n = re.subn(r'<!--gl:([\w]+)-->.*?<!--/gl-->', fill, h, flags=re.S)
    open(p, 'w', encoding='utf-8').write(h); print(page, n)
