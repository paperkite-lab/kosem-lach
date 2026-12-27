s=open('score5.py').read(); a=s.index("# Q: שאלת המנחה"); b=s.index("# ===== צ'לסטה ומקהלה")
import re
h=s[:a].replace("TOT=43.02","TOT=8.0"); i=h.index("SEC=dict("); j=h.index("\n",i); h=h[:i]+"SEC=dict(P=(0,4.98,3))"+h[j:]
new='''HP=[(50,[62,65,69]),(55,[62,67,70]),(57,[61,64,67])]
waltz('P',0,HP,.5); mel('vpz','P',0,[TH2[4],TH2[5],TH2[6]],0,.5,.6); cmel('P',0,[TH2[4],TH2[5],TH2[6]],12,.5)
whoosh(3.6,.3); gliss(3.45,4.0,62,98,.4,(0,2,3,5,7,8,11)); [n('gl',4.0+d,p,1.4,.4) for p,d in((86,0),(93,.12),(98,.24))]; n('vtr',4.0,[81,85],1.0,.25,.6)
'''
t=s[b:]; t=re.sub(r"mix=mix/np\.sqrt.*?; sf\.write\('music_raw\.wav'","sf.write('p_raw.wav'",t); t=t[:t.index("e=[20*np.log10")]
open('score_p.py','w').write(h+new+t)
