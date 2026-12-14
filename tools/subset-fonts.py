"""서체 서브셋 — 사이트에 실제로 쓰인 글자 + 상용 한글 2,350자만 남겨 woff2 로 굽는다.
   글을 고친 뒤 새 글자가 네모로 보이면 다시 실행:  python3 tools/subset-fonts.py <원본 ttf 폴더>
   원본: NotoSerifKR[wght].ttf (google/fonts), PretendardVariable.ttf (orioncactus/pretendard)"""
import sys, glob, os
from fontTools import subset
from fontTools.ttLib import TTFont
root = os.path.join(os.path.dirname(__file__), '..')
src = sys.argv[1]
used = set()
for f in glob.glob(root + '/*.html') + glob.glob(root + '/assets/js/*.js') + glob.glob(root + '/assets/css/*.css'):
    used |= set(open(f, encoding='utf-8').read())
ks = set()
for hi in range(0xB0, 0xC9):                      # KS X 1001 한글 2,350자
    for lo in range(0xA1, 0xFF):
        try: ks.add(bytes([hi, lo]).decode('euc-kr'))
        except UnicodeDecodeError: pass
basic = {chr(c) for c in range(0x20, 0x7F)} | set('·–—→←↓“”‘’…©×')
jobs = {'serif-kr.woff2': ('NotoSerifKR[wght].ttf', used | basic),          # 제목용 : 쓰인 글자만
        'sans-kr.woff2': ('PretendardVariable.ttf', used | basic | ks)}      # 본문용 : 상용 한글 전체
for out, (ttf, chars) in jobs.items():
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.notdef_outline = True
    font = TTFont(os.path.join(src, ttf))
    s = subset.Subsetter(opt); s.populate(text=''.join(chars)); s.subset(font)
    subset.save_font(font, os.path.join(root, 'assets/fonts', out), opt)
    print(out, os.path.getsize(os.path.join(root, 'assets/fonts', out)) // 1024, 'KB')
