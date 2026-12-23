import json,numpy as np,soundfile as sf
F=30; R=48000
P=[(.62,1.30,.18),(1.46,4.20,.18),(4.44,6.34,.3),(7.06,7.48,.75),(7.78,8.54,1.1),(9.18,12.30,.2),(12.48,13.12,.55),(13.74,16.66,.2),(16.92,17.80,1.6),(18.38,20.26,.4),(20.92,21.78,.6),(22.64,23.42,.3),(24.02,27.28,2.0),(28.0,28.56,.3),(28.84,31.92,.35),(32.44,33.66,1.3),(34.38,35.02,.3)]
x,_=sf.read('a.wav'); t=0; S=[]; out=[]
for a,b,g in P:
    s=round(a*F); n=round((b-a)*F); k=round(g*F); y=x[s*1600:(s+n)*1600].copy(); y[:240]*=np.linspace(0,1,240); y[-480:]*=np.linspace(1,0,480); out+=[y,np.zeros(k*1600)]; S.append([s,n,k,t]); t+=n+k
json.dump(S,open('seg.json','w')); v=np.concatenate(out); sf.write('cut.wav',v,R); print('משך דיבור',t/F)
W=json.load(open('w.json'))
for i,(s,n,k,t0) in enumerate(S): print(i,f'{t0/F:.2f}-{(t0+n)/F:.2f} (+{k/F:.2f})',' '.join(f'{w[2]}@{t0/F+w[0]-s/F:.2f}' for w in W if s/F-.5<=(w[0]+w[1])/2<(s+n)/F+.02))
