from comp import *
f=lambda t:frame(int(t*F))
for i,t in enumerate([2.0,14.0,43.9]): cv2.imwrite(f'cn/a{i}.jpg',f(t))
for i,t in enumerate([8.6,15.6,48.0]): cv2.imwrite(f'cn/h{i}.png',talk(t))
for n,R,s in [('hall',I2,306.5),('kit',I1,303.0),('smile',I2,416.6),('expl',I1,48.8),('scr',I1,302.6),('dum',I2,324.6),('alley',I2,37.5),('vern',I1,411)]: cv2.imwrite(f'cn/{n}.png',R(s*R.fps)[72:648])
