import os; W=os.environ['OSECHI']
"""subset the fonts to the characters the site uses"""
import re, glob, subprocess, sys
base = W+'/npm/node_modules/@expo-google-fonts/'; out = W+'/site/fonts/'
txt = ''.join(open(f, encoding='utf8').read() for f in glob.glob(W+'/site/js/text.js')+glob.glob(W+'/site/js/main.js')+glob.glob(W+'/site/*.html'))
chars = ''.join(sorted(set(txt)))+''.join(map(chr, range(32, 127)))
latin = 'U+0020-007E,U+00A0-024F,U+0300-0309,U+0323,U+1EA0-1EF9,U+2010-2026,U+20AB'
def sub(src, dst, extra=None):
    a = [sys.executable, '-m', 'fontTools.subset', base+src, '--output-file='+out+dst, '--flavor=woff2', '--layout-features=*', '--text='+chars]
    if extra: a.append('--unicodes='+extra)
    subprocess.run(a, check=True)
sub('shippori-mincho-b1/600SemiBold/ShipporiMinchoB1_600SemiBold.ttf', 'mincho.woff2')
sub('noto-serif-display/500Medium/NotoSerifDisplay_500Medium.ttf', 'serif.woff2', latin)
for w, n in ((400, 'Regular'), (600, 'SemiBold')): sub(f'be-vietnam-pro/{w}{n}/BeVietnamPro_{w}{n}.ttf', f'beviet-{w}.woff2', latin)
for w, n in ((400, 'Regular'), (700, 'Bold')): sub(f'zen-kaku-gothic-new/{w}{n}/ZenKakuGothicNew_{w}{n}.ttf', f'zenkaku-{w}.woff2')
