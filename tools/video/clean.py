import sys,numpy as np,soundfile as sf,subprocess
i,o=sys.argv[1:3]
subprocess.run(f'ffmpeg -v error -y -i {i} -af adeclick=w=55:o=75:t=2 {o}.dc.wav',shell=True,check=True)
a,sr=sf.read(o+'.dc.wav'); h=int(.01*sr)
n=len(a)//h; e=np.array([np.sqrt(np.mean(a[k*h:(k+1)*h]**2)) for k in range(n)]); db=20*np.log10(e+1e-9)
act=db>-40
# close gaps <80ms
def runs(x):
  r=[];k=0
  while k<len(x):
    j=k
    while j<len(x) and x[j]==x[k]: j+=1
    r.append((x[k],k,j));k=j
  return r
for v,k,j in runs(act):
  if not v and j-k<8 and k>0 and j<len(act): act[k:j]=True
# drop isolated short bursts (<130ms) = clicks / lip smacks
for v,k,j in runs(act):
  if v and j-k<13: act[k:j]=False
# dilate 60ms
d=act.copy()
for k in np.where(act)[0]: d[max(0,k-6):k+7]=True
g=np.where(d,1.0,0.0); g=np.repeat(g,h); g=np.pad(g,(0,len(a)-len(g)),constant_values=g[-1])
# smooth 10ms ramps
w=int(.01*sr); g=np.convolve(g,np.ones(w)/w,'same')
sf.write(o,a*g,sr)
print('gated %.1f%%'%(100*(1-d.mean())))
