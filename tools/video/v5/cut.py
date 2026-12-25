import json,numpy as np,soundfile as sf
R=48000;F=30
x,_=sf.read('talk.wav');e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'))[::480]
print('floor',np.percentile(e,[5,15,30,60,90]).round(4))
th=max(np.percentile(e,12)*2.2,.012)
def snap(a,b):
    i=int(a*100);j=i
    while j>max(0,i-30) and e[j]>th: j-=1
    k=int(b*100);m=k
    while m<min(len(e)-1,k+35) and e[m]>th: m+=1
    return max(0,j/100-.03),min(len(x)/R,m/100+.05)
P=[(.05,4.63,.40),(5.45,13.77,.40),(14.53,17.33,.12),(17.85,20.55,.30),(20.93,23.77,.18),(24.35,26.51,.35),(27.31,29.65,.05),(31.71,37.71,.38),(38.63,44.27,.28),(44.63,50.13,.40),(50.67,52.71,0),(53.66,58.13,0),(59.12,63.05,.30),(63.8,67.77,.25),(68.15,75.05,.55),(76.12,78.13,.22),(78.68,79.83,.22),(80.43,81.17,.12)]
BAR=1.2
S=[];t=0;out=[];prev=0
for i,(a,b,g) in enumerate(P):
    a2,b2=snap(a,b); a2=max(a2,prev); prev=b2
    s=round(a2*F);n=round((b2-a2)*F)
    if i==10: # end of 'boats' -> drop on barline, 2 bars
        e1=(t+n)/F; drop=np.ceil((e1+.05)/BAR)*BAR; k=round((drop+2*BAR-.12)*F)-t-n
    elif i==11: e1=(t+n)/F; k=round((np.ceil((e1+.7)/BAR)*BAR)*F)-t-n
    elif i==17: e1=(t+n)/F; k=round((np.ceil((e1+.1)/BAR)*BAR)*F)-t-n
    else: k=round(g*F)
    y=x[s*1600:(s+n)*1600].copy();y[:360]*=np.linspace(0,1,360);y[-600:]*=np.linspace(1,0,600)
    out+=[y,np.zeros(k*1600)];S.append(dict(s=s,n=n,k=k,t=t));t+=n+k
    if i==10: DROP=drop
W=json.load(open('words.json'));WW=[]
for w in W:
    c=(w[0]+w[1])/2
    for i,q in enumerate(S):
        if q['s']/F-.05<=c<(q['s']+q['n'])/F+.05: o=q['t']/F-q['s']/F;WW.append([round(max(w[0]+o,q['t']/F),2),round(min(w[1]+o,(q['t']+q['n'])/F),2),w[2],i]);break
    else: print('MISSING',w)
json.dump(dict(S=S,W=WW,VT=t,DROP=DROP),open('edl.json','w'),ensure_ascii=False)
sf.write('cut.wav',np.concatenate(out),R)
print('VT',t/F,'drop',DROP)
for i,q in enumerate(S): print(i,round(q['t']/F,2),round((q['t']+q['n'])/F,2),round(q['k']/F,2),' '.join(w[2] for w in WW if w[3]==i))
