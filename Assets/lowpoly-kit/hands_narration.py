#!/usr/bin/env python3
"""First-person narration, timings (hands_timeline.json) and sound for: what if a world without hands."""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here=Path(__file__).resolve().parent; K=here.parent/'voices/kokoro'; VOICE=sys.argv[1] if len(sys.argv)>1 else 'am_michael'
# Sources: IQWiG/NCBI InformedHealth (27 bones per hand; about a quarter of the body's bones are in the hands);
# Harmand et al. 2015 Nature (Lomekwi 3 stone tools, 3.3 million years old); motor homunculus (hands and lips get outsized cortex).
SEG=[('27','BONES','Look at your hands','EACH HAND · ¼ OF ALL YOUR BONES',["What if humans had never evolved hands?","Each of yours holds twenty seven bones, built for gripping, twisting and pinching."]),
('3.3M','YEARS AGO','The first tool','OLDEST STONE TOOLS · KENYA',["More than three million years ago, our ancestors chipped the first stone tools.","Without hands, that rock just stays a rock."]),
('0','TOOLS','Nothing to grip','NO SPEARS · NO BASKETS · NO FIRE',["No spears, no baskets, and no way to carry a burning branch.","Our ancestors would forage like other animals, eating only what they could reach."]),
('FEET','& MOUTHS','Other ways','LEARNING WITH WHAT\'S LEFT',["Maybe our feet would grow clever instead. People born without arms already write and paint with their toes.","Mouths and jaws would carry the rest."]),
('0','BOOKS','No written word','KNOWLEDGE LIVES IN SONG',["Writing would be painfully slow, so knowledge would live in memory and song.","No books, no maps, no libraries."]),
('TINY','TOWNS','A smaller world','NO WHEELS · NO MACHINES',["Building a wheel, a wall or an engine takes fingers that grip and turn.","So towns would stay tiny, and most of the planet would stay wild."]),
('HUGE','BRAIN MAP','Brains for hands','HANDS OWN A BIG SLICE OF MOTOR CORTEX',["Your hands control a huge slice of the brain area that moves your body.","Without them, our brains might have wired up for something else entirely."]),
('ALL','HAND-MADE','A different us','EVERYTHING WE BUILT',["Every city, every piano song, every handshake started with these.","So, what would you miss most without your hands?"])]
k=Kokoro(str(K/'models/kokoro-v1.0.onnx'),str(K/'voices-michael-bella.npz')); sr=24000; P=[np.zeros(int(.35*sr),'float32')]; t=.35; out=[]
for n_,u_,cap,fact,ss in SEG:
    st=t; L=[]
    for s in ss:
        x,sr=k.create(s,voice=VOICE,speed=1.02,lang='en-us'); d=len(x)/sr; L.append({'t':round(t,3),'d':round(d,3),'text':s}); P+=[x,np.zeros(int(.2*sr),'float32')]; t+=d+.2
    P.append(np.zeros(int(.3*sr),'float32')); t+=.3; out.append({'start':round(st,3),'end':round(t,3),'num':n_,'unit':u_,'caption':cap,'fact':fact,'lines':L})
P.append(np.zeros(int(2.5*sr),'float32')); t+=2.5; n=np.concatenate(P); N=len(n); T=np.arange(N)/sr; DUR=N/sr; S=[o['start'] for o in out]
json.dump({'duration':round(DUR,3),'segments':out},open(here/'hands_timeline.json','w'),indent=1)
rng=np.random.default_rng(88)
def pad(f,g): return sum(np.sin(2*np.pi*f*d*T+p) for d,p in ((1,0),(1.004,1.1),(.996,2.3)))*g
deep=np.interp(T,S+[DUR],[0,.1,.25,.4,.55,.75,.9,1,1])
m=(pad(196,.34)+pad(246.9,.22)+pad(293.7,.14))*(1-deep)+(pad(98,.4)+pad(146.8,.24)+pad(155.6,.1)+pad(49,.35))*deep
m*=np.minimum(1,T/1.2)*np.minimum(1,(DUR-T)/2.5)*(.85+.15*np.sin(2*np.pi*T/8)); m=m/np.abs(m).max()*10**(-25/20)
wh=np.zeros(N)
for a in S[1:]:
    i=int((a-.5)*sr); l=min(int(1.1*sr),N-i); tt=np.arange(l)/sr; f=900-700*tt/1.1; wh[i:i+l]+=np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*tt/1.1)**2*.5+np.convolve(rng.standard_normal(l),np.ones(30)/30,'same')*np.sin(np.pi*tt/1.1)**2*2
w=rng.standard_normal(N); amb=np.convolve(w,np.ones(60)/60,'same'); amb/=np.abs(amb).max(); ab=np.interp(T,S+[DUR],[.3,.5,.5,.3,.6,.4,.7,.5,.5])
nn=n/np.abs(n).max()*10**(-1.5/20); mix=nn+m+wh/np.abs(wh).max()*10**(-22/20)+amb*ab*10**(-33/20)
mix=np.tanh(mix*1.03)/1.03; mix=mix/np.abs(mix).max()*10**(-1/20); (here/'out/audio').mkdir(parents=True,exist_ok=True); sf.write(here/'out/audio/hands_mix.wav',mix,sr)
print(DUR); [print(o['start'],o['caption']) for o in out]
