#!/usr/bin/env python3
"""First-person narration, timings (salt_timeline.json) and sound for: what if all salt vanished from the ocean."""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here=Path(__file__).resolve().parent; K=here.parent/'voices/kokoro'; VOICE=sys.argv[1] if len(sys.argv)>1 else 'am_michael'
# Sources: NOAA Ocean Service / USGS Water Science School (seawater ~3.5% salt, ~35 g/kg; salt spread over land = layer >500 ft / ~166 m,
# about a 40-storey building); NOAA (seawater freezes ~-1.9 C, fresh water 0 C); thermohaline circulation = heat + salt driven.
# Fresh water ~1000 kg/m3 vs seawater ~1025 kg/m3 (ships float ~2.5% deeper). Osmotic shock kills most marine organisms.
SEG=[('3.5%','SALT','Salt vanishes','SEAWATER ≈ 35 g PER kg',["What if all the salt vanished from the ocean in an instant?","Seawater is about three and a half percent salt. Suddenly, every ocean is fresh water."]),
('166 m','THICK','Where did it go?','SALT SPREAD OVER ALL LAND',["That's a lot of salt. Spread over every continent, it would make a layer as tall as a forty storey building.","And now, it's simply gone."]),
('MOST','SEA LIFE','A silent reef','SALT SHOCK',["For sea life, it's a disaster. Fish, coral and plankton are built for salty water.","Fresh water floods their cells, and most of them die within days."]),
('~2.5%','DEEPER','Ships sit lower','FRESH WATER IS LESS DENSE',["Fresh water is less dense, so every ship floats a little lower.","Heavily loaded freighters suddenly ride dangerously deep."]),
('0°C','FREEZES','Ice everywhere','SEAWATER FREEZES AT −1.9°C',["Salt also kept the sea from freezing. Fresh water freezes at zero degrees, about two degrees sooner.","Winter harbours ice over, and polar ice spreads further."]),
('SLOW','CURRENTS','Currents stall','THERMOHALINE = HEAT + SALT',["The great ocean currents are driven by heat and salt. Without salt, part of that engine stalls.","Weather and climate could shift all around the world."]),
('∞','FRESH WATER','Drink the sea','NO DESALINATION NEEDED',["But there's one huge upside. The whole ocean is now drinkable.","Dry coastal cities would never run short of water again."]),
('NEW','OCEAN','A new sea','FRESHWATER LIFE MOVES IN',["Over time, river fish and plants would swim out and claim the open sea.","So, would a fresh ocean be a gift, or a catastrophe?"])]
k=Kokoro(str(K/'models/kokoro-v1.0.onnx'),str(K/'voices-michael-bella.npz')); sr=24000; P=[np.zeros(int(.35*sr),'float32')]; t=.35; out=[]
for n_,u_,cap,fact,ss in SEG:
    st=t; L=[]
    for s in ss:
        x,sr=k.create(s,voice=VOICE,speed=1.02,lang='en-us'); d=len(x)/sr; L.append({'t':round(t,3),'d':round(d,3),'text':s}); P+=[x,np.zeros(int(.2*sr),'float32')]; t+=d+.2
    P.append(np.zeros(int(.3*sr),'float32')); t+=.3; out.append({'start':round(st,3),'end':round(t,3),'num':n_,'unit':u_,'caption':cap,'fact':fact,'lines':L})
P.append(np.zeros(int(2.5*sr),'float32')); t+=2.5; n=np.concatenate(P); N=len(n); T=np.arange(N)/sr; DUR=N/sr; S=[o['start'] for o in out]
json.dump({'duration':round(DUR,3),'segments':out},open(here/'salt_timeline.json','w'),indent=1)
rng=np.random.default_rng(88)
def pad(f,g): return sum(np.sin(2*np.pi*f*d*T+p) for d,p in ((1,0),(1.004,1.1),(.996,2.3)))*g
deep=np.interp(T,S+[DUR],[0,.1,.25,.4,.55,.75,.9,1,1])
m=(pad(196,.34)+pad(246.9,.22)+pad(293.7,.14))*(1-deep)+(pad(98,.4)+pad(146.8,.24)+pad(155.6,.1)+pad(49,.35))*deep
m*=np.minimum(1,T/1.2)*np.minimum(1,(DUR-T)/2.5)*(.85+.15*np.sin(2*np.pi*T/8)); m=m/np.abs(m).max()*10**(-25/20)
wh=np.zeros(N)
for a in S[1:]:
    i=int((a-.5)*sr); l=min(int(1.1*sr),N-i); tt=np.arange(l)/sr; f=900-700*tt/1.1; wh[i:i+l]+=np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*tt/1.1)**2*.5+np.convolve(rng.standard_normal(l),np.ones(30)/30,'same')*np.sin(np.pi*tt/1.1)**2*2
w=rng.standard_normal(N); amb=np.convolve(w,np.ones(60)/60,'same'); amb/=np.abs(amb).max(); ab=np.interp(T,S+[DUR],[.3,.4,.7,.4,.5,.7,.3,.5,.5])
nn=n/np.abs(n).max()*10**(-1.5/20); mix=nn+m+wh/np.abs(wh).max()*10**(-22/20)+amb*ab*10**(-33/20)
mix=np.tanh(mix*1.03)/1.03; mix=mix/np.abs(mix).max()*10**(-1/20); (here/'out/audio').mkdir(parents=True,exist_ok=True); sf.write(here/'out/audio/salt_mix.wav',mix,sr)
print(DUR); [print(o['start'],o['caption']) for o in out]
