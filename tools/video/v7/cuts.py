import numpy as np,cv2,re
src=open('vid.py').read().split("lut=lambda")[0]; exec(src)
for a,b,s,t,sp,cx,*_ in SH:
    V=clip(s,t-.4,(b-a)*sp+.7); q=[cv2.resize(x,(96,43),interpolation=cv2.INTER_AREA).astype(int) for x in V]; d=[np.abs(q[i+1]-q[i]).mean() for i in range(len(q)-1)]; m=np.median(d)
    print(a,s,'טווח',round(t,2),round(t+(b-a)*sp,2),'חיתוכים',[(round(t-.4+(i+1)/30,2),round(x)) for i,x in enumerate(d) if x>max(9,4*m)])
