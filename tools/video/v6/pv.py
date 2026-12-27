import intro as I,partp as pp,reel as r,cv2,numpy as np
A=[I.frame(3),I.frame(48),pp.frame(1.),pp.frame(4.7),I.pre(-14),I.pre(-5),r.frame(3),r.frame(60),r.frame(120),r.frame(200),r.frame(225),r.frame(290),r.frame(700),r.frame(835)]
A=[cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA) for x in A]; cv2.imwrite('t.jpg',np.vstack([np.hstack(A[:7]),np.hstack(A[7:])]))
