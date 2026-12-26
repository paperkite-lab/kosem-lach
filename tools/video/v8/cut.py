import json,numpy as np,soundfile as sf
R=48000;F=30
x,_=sf.read('src/cam48.wav')
# start,end,gap-after
P=[(2.84,6.32,.10),(6.62,9.27,.16),(9.93,10.82,.42),(11.74,12.98,.14),(13.39,15.82,.28),(16.48,20.63,.34),(21.55,22.42,.18),(22.97,26.10,.10),(26.33,28.75,.30),(29.30,30.10,.16),(30.94,32.24,.26),(32.91,33.56,.12),(33.76,34.42,.10),(34.56,36.28,.34),(36.92,40.50,.36),(40.82,44.02,.08),(44.20,48.92,.12),(49.10,51.54,.36),(51.92,57.60,.50),(65.58,66.45,.36),(67.02,68.12,.22),(68.60,73.20,.24),(73.58,74.82,.28),(75.25,77.38,.42),(78.28,79.02,.12),(79.24,82.05,.12),(82.46,83.55,.26),(84.36,85.95,.5)]
S=[];t=0;out=[]
for a,b,g in P:
    s=round(a*F);n=round((b-a)*F);k=round(g*F);y=x[s*1600:(s+n)*1600].copy();y[:480]*=np.linspace(0,1,480);y[-720:]*=np.linspace(1,0,720)
    out+=[y,np.zeros(k*1600)];S.append(dict(s=s,n=n,k=k,t=t));t+=n+k
W=json.load(open('src/words.json'));WW=[]
for w in W:
    c=(w[1]+w[2])/2
    for i,q in enumerate(S):
        if q['s']/F-.1<=c<(q['s']+q['n'])/F+.05:
            o=q['t']/F-q['s']/F;WW.append([round(max(w[1]+o,q['t']/F),2),round(min(w[2]+o,(q['t']+q['n'])/F),2),w[0],i]);break
    else: print('out',w[0],w[1])
sf.write('cut.wav',np.concatenate(out),R);json.dump(dict(S=S,W=WW,VT=t),open('edl.json','w'),ensure_ascii=False)
print('VT',t/F)
for i,q in enumerate(S): print(i,round(q['t']/F,2),round((q['t']+q['n'])/F,2),' '.join(f'{w[2]}@{w[0]}' for w in WW if w[3]==i))
