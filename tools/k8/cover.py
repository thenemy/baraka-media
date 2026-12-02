import sys; sys.argv=['x','A']; sys.path.insert(0,'/home/claude/k8')
import render_k8 as R
from PIL import ImageDraw
cv=R.background(3.0); d=ImageDraw.Draw(cv)
R.rr(d,[60,70,300,128],29,R.GREEN); d.text((180,99),'BARAKA EDU',font=R.F(28,700),fill=R.GOLD,anchor='mm')
d.text((540,300),"Bitta kofe —",font=R.F(100,700),fill=R.INK,anchor='mm')
d.text((540,415),"1 yilda qancha?",font=R.F(100,700),fill=R.INK,anchor='mm')
R.paste_c(cv,R.CUP,540,900,1.7)
R.bignum(cv,540,1360,"6 500 000 so'm",.85,col=R.RED,size=110)
cv.convert('RGB').save('/home/claude/k8/cover_K8.jpg',quality=92)
