"""pale cypress boards for the table: growth rings cut lengthwise, fine pores along the grain"""
import os; W_ = os.environ['OSECHI']
from lib import *
from PIL import Image
W, Hh = 2048, 1024; LX, LY = 64., 32.      # cm
x, y = np.meshgrid((np.arange(W)+.5)/W*LX, (np.arange(Hh)+.5)/Hh*LY); x = x.ravel(); y = y.ravel(); P = np.c_[x*.018, y*.10, 0*x]
def f(sx, sy, o, s): return fbm(np.c_[x*sx, y*sy, 0*x], 1., o, seed=s)
wx = 2.2*fbm(np.c_[x*.03, 0*y, 0*x], 1., 2, seed=1)+.5*f(.05, .12, 3, 2); cy = -13+3.0*fbm(np.c_[x*.02, 0*y, 0*x], 1., 2, seed=4); h = 9.+5.5*fbm(np.c_[x*.022+7, 0*y, 0*x], 1., 2, seed=5)+.55*f(.05, .35, 3, 6)
rho = np.sqrt((y+wx*.5-cy)**2+h*h)+.10*f(.10, 1.3, 3, 7); t = rho/(.40+.12*fbm(np.c_[y*.06, 0*y, 0*x], 1., 2, seed=12)); n = np.floor(t); u = t-n; k = np.random.default_rng(2).random(400)[n.astype(int) % 400]
late = smooth(.45, .93, u)*smooth(1., .965, u)*(.55+.55*k); por = f(.35, 17, 4, 8); pore2 = f(1.2, 48, 2, 9); fig = f(.05, .22, 4, 10)
c = mix(srgb('#dcc197'), srgb('#cfae7e'), np.clip(.5+1.1*fig, 0, 1)); c = mix(c, srgb('#b48653'), .55*late); c = c*(1+.10*por+.07*pore2)[:, None]; dark = smooth(.42, .75, por+.35*pore2); c = mix(c, srgb('#a37a4c'), .30*dark)
im = (enc(np.clip(c, 0, 1))*255+.5).astype(np.uint8).reshape(Hh, W, 3); Image.fromarray(im).save('/tmp/wood.png'); Image.fromarray(im).save((W_+'/site/assets/wood.webp'), quality=82, method=6)
