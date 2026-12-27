import sys,subprocess,numpy as np,json
from faster_whisper import WhisperModel
f,o=sys.argv[1:3]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('ivrit-ai/whisper-large-v3-turbo-ct2',device='cpu',compute_type='int8')
s,_=m.transcribe(a,language='he',word_timestamps=True,beam_size=3,vad_filter=True); R=[]
for x in s:
    R.append(dict(s=x.start,e=x.end,t=x.text,w=[(w.start,w.end,w.word,round(w.probability,2)) for w in x.words])); print(f'{x.start:.1f}-{x.end:.1f} {x.text}',flush=True)
json.dump(R,open(o,'w'),ensure_ascii=False)
