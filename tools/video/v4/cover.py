from comp import *
T={k:pre(cv2.imread(f'cov/{k}.png',-1)) for k in 'ab'}
def make(items,z,rot,name,yc=960,c0=0):
    global YC
    import comp; comp.YC=yc
    fr=BG.copy(); cm=(c0,z,rot); sh=np.full((H//8,W//8),255,np.uint8); p=[scr(cm,x,y) for x,y in((-500,-1700),(500,-1700),(500,1700),(-500,1700))]; cv2.fillPoly(sh,[(np.array(p)/8+[2,4]).astype(np.int32)],110); sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),4),(W,H)); fr=cv2.multiply(fr,cv2.merge([sh]*3),scale=1/255)
    for s,(im,ov) in items.items():
        blit(fr,im,cm,0,s*640)
        for o in ov: blit(fr,o,cm,0,s*640)
    for k,s in enumerate(range(-2,3)): blit(fr,TP[k%3],cm,0,s*640+320,[-1.4,1.1,-.8][k%3],al=.95)
    cv2.imwrite(name,fr)
peeves=filled(CL[2][round((1.2+.76+.35)*F)]); hair=filled(CL[6][round((1.52+1.1+.5)*F)]); boys=filled(CL[4][round(1.0*F)])
BC=PC['bot'].copy(); BC[50:750,87:1162,:3]=cv2.convertScaleAbs(BC[50:750,87:1162,:3],alpha=1.35)
def fimg(t):
    im=face(int(t*F)); return cv2.resize(im[455:1155],(1075,697)) 
best=cv2.resize(fimg(19.05),(1075,700))
make({-2:(PC['castle'],[]),-1:(PC['blank'],[T['a']]),0:(peeves,[]),1:(BC,[WR['q']]),2:(PC['train'],[])},.8,-1.4,'cov/sq.jpg',960,-.5)
