#!/usr/bin/env python3
"""First-person narration, timings (smart_timeline.json) and sound for: what if all animals as intelligent as humans."""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here=Path(__file__).resolve().parent; K=here.parent/'voices/kokoro'; VOICE=sys.argv[1] if len(sys.argv)>1 else 'am_michael'
# Sources: FAO via WEF/Economist (~19B chickens, 1.5B cattle, 1B sheep, 1B pigs: farm animals ~3x the number of people);
# Nestle Purina via Statista (2018: ~470 million pet dogs, ~370 million pet cats). Rest is speculative fiction.
SEG=[('ALL','ANIMALS','Wake up','HUMAN-LEVEL MINDS',["What if every animal on Earth woke up as smart as us?","On the farm, the rooster doesn't crow. He clears his throat and asks what day it is."]),
('3×','OUTNUMBER US','The farm talks back','CHICKENS · COWS · SHEEP · PIGS',["Farm animals outnumber humans about three to one, and now every one of them can think.","The cows stop working, and they want a contract."]),
('470M','PET DOGS','Pets with opinions','PLUS ~370M PET CATS',["Your dog finally tells you how it really feels about the vet.","And your cat? It could always talk. It just still chooses not to."]),
('NEW','LANGUAGES','First words','CROWS · PARROTS · PIGS',["Talking is hard without human vocal cords, so parrots become translators overnight.","And crows teach each other to read the street signs."]),
('???','DINNER','The hard question','CAN YOU EAT A THINKER?',["Then the hardest question. If a pig is as smart as you, can you still eat bacon?","Butcher shops close, and the world argues about what's for dinner."]),
('1','VOTE EACH','The town council','ANIMALS DEMAND RIGHTS',["At the town hall, a horse, a goat and a very loud goose demand a vote.","Fences become borders, barns become homes, and nobody agrees who owns the field."]),
('BILLIONS','OF CITIZENS','Sharing the planet','HUMANS AREN\'T ALONE',["Forests turn into nations, and the oceans are run by whales.","For the first time, humans are not the only minds in charge."]),
('?','THE FUTURE','A crowded table','EARTH, SHARED',["So, would the world be better, or just a lot more complicated?","Which animal would you most want to talk to?"])]
k=Kokoro(str(K/'models/kokoro-v1.0.onnx'),str(K/'voices-michael-bella.npz')); sr=24000; P=[np.zeros(int(.35*sr),'float32')]; t=.35; out=[]
for n_,u_,cap,fact,ss in SEG:
    st=t; L=[]
    for s in ss:
        x,sr=k.create(s,voice=VOICE,speed=1.02,lang='en-us'); d=len(x)/sr; L.append({'t':round(t,3),'d':round(d,3),'text':s}); P+=[x,np.zeros(int(.2*sr),'float32')]; t+=d+.2
    P.append(np.zeros(int(.3*sr),'float32')); t+=.3; out.append({'start':round(st,3),'end':round(t,3),'num':n_,'unit':u_,'caption':cap,'fact':fact,'lines':L})
P.append(np.zeros(int(2.5*sr),'float32')); t+=2.5; n=np.concatenate(P); N=len(n); T=np.arange(N)/sr; DUR=N/sr; S=[o['start'] for o in out]
json.dump({'duration':round(DUR,3),'segments':out},open(here/'smart_timeline.json','w'),indent=1)
rng=np.random.default_rng(88)
def pad(f,g): return sum(np.sin(2*np.pi*f*d*T+p) for d,p in ((1,0),(1.004,1.1),(.996,2.3)))*g
deep=np.interp(T,S+[DUR],[0,.1,.25,.4,.55,.75,.9,1,1])
m=(pad(196,.34)+pad(246.9,.22)+pad(293.7,.14))*(1-deep)+(pad(98,.4)+pad(146.8,.24)+pad(155.6,.1)+pad(49,.35))*deep
m*=np.minimum(1,T/1.2)*np.minimum(1,(DUR-T)/2.5)*(.85+.15*np.sin(2*np.pi*T/8)); m=m/np.abs(m).max()*10**(-25/20)
wh=np.zeros(N)
for a in S[1:]:
    i=int((a-.5)*sr); l=min(int(1.1*sr),N-i); tt=np.arange(l)/sr; f=900-700*tt/1.1; wh[i:i+l]+=np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*tt/1.1)**2*.5+np.convolve(rng.standard_normal(l),np.ones(30)/30,'same')*np.sin(np.pi*tt/1.1)**2*2
w=rng.standard_normal(N); amb=np.convolve(w,np.ones(60)/60,'same'); amb/=np.abs(amb).max(); ab=np.interp(T,S+[DUR],[.4,.4,.3,.4,.6,.5,.6,.5,.5])
nn=n/np.abs(n).max()*10**(-1.5/20); mix=nn+m+wh/np.abs(wh).max()*10**(-22/20)+amb*ab*10**(-33/20)
mix=np.tanh(mix*1.03)/1.03; mix=mix/np.abs(mix).max()*10**(-1/20); (here/'out/audio').mkdir(parents=True,exist_ok=True); sf.write(here/'out/audio/smart_mix.wav',mix,sr)
print(DUR); [print(o['start'],o['caption']) for o in out]
