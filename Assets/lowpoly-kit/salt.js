import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { rng, flat, shadow, ss, person, woman, skyDome, house, rock, roundTree, palm, umbrella, textSign } from './kit.js';
import { makeLighting } from './lighting.js';
const TL=await (await fetch('/salt_timeline.json')).json(), SEG=TL.segments, R=rng(35), $=id=>document.getElementById(id), DUR=TL.duration, NS=SEG.length;
const renderer=new THREE.WebGLRenderer({canvas:$('c'),antialias:true,preserveDrawingBuffer:true}); renderer.setSize(1080,1920,false); renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const cam=new THREE.PerspectiveCamera(50,1080/1920,.05,5000), D=new THREE.Object3D(), V=(x,y,z)=>new THREE.Vector3(x,y,z), lg=(a,b,u)=>a+(b-a)*Math.max(0,Math.min(1,u));
const sc=new THREE.Scene(); const sky=skyDome(sc,0xbcd4f0,0xf2f4f6);
const composer=new EffectComposer(renderer); composer.setSize(1080,1920); composer.addPass(new RenderPass(sc,cam)); const bloom=new UnrealBloomPass(new THREE.Vector2(540,960),.3,.5,.85); composer.addPass(bloom); composer.addPass(new OutputPass());
const L=makeLighting(sc,renderer,{sky,bloom,size:40});
const bx=(p,w,h,d,c,x,y,z)=>{ const m=shadow(new THREE.Mesh(new THREE.BoxGeometry(w,h,d),typeof c==='number'?flat(c):c)); m.position.set(x,y,z); p.add(m); return m; };
const glowM=(c,o={})=>new THREE.MeshBasicMaterial({color:c,...o});
const rk=(m)=>shadow(new THREE.Mesh(rock(1,0,R),m));
// ---------- characters
const face=p=>{ const h=p.children[1], dk=flat(0x1a1210), f=(w,hh,x,y,m=dk)=>{ const b=new THREE.Mesh(new THREE.BoxGeometry(w,hh,.02),m); b.position.set(x,y,.18); h.add(b); return b; }; const br=[];
 for(const s of [-1,1]){ f(.065,.055,s*.085,.035); const w=f(.022,.02,s*.085+.012,.045,flat(0xffffff)); w.position.z=.192; br.push(f(.09,.025,s*.085,.095)); } p.userData.brows=br; p.userData.mouth=f(.09,.025,0,-.085,flat(0x6a3a30)); return p; };
const mood=(p,m)=>{ const rz={flat:0,sad:.4,happy:-.15,shock:-.1,calm:-.05}[m], my={flat:1,sad:1,happy:2.6,shock:3.2,calm:1.6}[m], mx={flat:1,sad:.7,happy:1.3,shock:.6,calm:1.2}[m]; p.userData.brows.forEach((q,i)=>{ q.rotation.z=(i?-1:1)*rz; }); p.userData.mouth.scale.set(mx,my,1); };
const arms=(p,a,b=a)=>{ p.children[5].rotation.set(a,0,0); p.children[6].rotation.set(b,0,0); };
const reset=p=>{ p.visible=true; p.rotation.set(0,0,0); p.userData.pose(0,0); arms(p,0); p.children[1].rotation.set(0,0,0); p.children[0].position.y=1.25; p.children[0].rotation.set(0,0,0); mood(p,'calm'); };
const mk=(fn,o)=>{ const p=face(fn(o)); sc.add(p); return p; };
const hero=mk(person,{shirt:0x3f78c4,pants:0x3a3f49,hair:0x3a2418,skin:0xd9a27a}); bx(hero.children[1],.42,.12,.42,0xd64f4f,0,.24,0);
const cup=bx(hero.children[6],.14,.18,.14,0xf6f2ea,0,-.82,.06); const coat=bx(hero,.62,.5,.36,0x2a4a6a,0,1.05,0);
const kids=[...Array(4)].map((_,i)=>mk(i%2?woman:person,{shirt:[0xefc14d,0xd64f4f,0x4fa28f,0xb8a2e6][i],pants:[0x3a4a6a,0x5a4a3a][i%2],skin:[0xd9a27a,0x8a5a3a,0xe8c09a,0xb8805a][i],hair:[0x2a1a12,0x6a3a20,0x1a1a1a][i%3]}));
kids.forEach(k=>k.scale.setScalar(.7));
// ---------- coast world
const world=new THREE.Group(); sc.add(world);
bx(world,600,.1,300,0x8ab85a,0,-.05,-142).castShadow=false;                 // land z < 8
const sand=bx(world,600,.12,10,0xf0dca0,0,0,3); sand.castShadow=false;      // beach z -2..8
const seaM=new THREE.MeshLambertMaterial({color:0x2f8fc8}); const sea=new THREE.Mesh(new THREE.PlaneGeometry(1600,1200),seaM); sea.rotation.x=-Math.PI/2; sea.position.set(0,-.12,600); sea.receiveShadow=true; world.add(sea);
const PAL=[0xf6b172,0xf2e6c8,0xa9b4d8,0xeaa985,0xd8e4ec,0xb8a2e6,0xf0a79d,0x7ec4bc];
for(let i=0;i<9;i++){ const h=house(PAL[i%8],[0x9a4f3a,0x4b5a78,0x6b4a3a][i%3]); h.position.set(-48+i*12,0,-14-(i%2)*3); world.add(h); }
for(let i=0;i<14;i++){ const p=palm(R,.9); p.position.set(-50+i*8,0,-4+(i%2)*1.2); world.add(p); }
for(let i=0;i<20;i++){ const t=roundTree(R,[flat(0x4f8a3a),flat(0x5a9a48)],flat(0x6b4a33),1); t.position.set(-80+R()*160,0,-30-R()*40); world.add(t); }
for(const [x,c] of [[-10,0xd64f4f],[10,0x3f78c4],[16,0xefc14d]]){ const u=umbrella(c); u.position.set(x,0,4); world.add(u); }
// lighthouse
const lh=new THREE.Group(); lh.position.set(30,0,7); world.add(lh); for(let i=0;i<5;i++){ const s=shadow(new THREE.Mesh(new THREE.CylinderGeometry(1.4-i*.12,1.5-i*.12,2.2,8),flat(i%2?0xd64f4f:0xf6f2ea))); s.position.y=1.1+i*2.2; lh.add(s); } const lamp_=new THREE.Mesh(new THREE.CylinderGeometry(.8,.8,1,8),glowM(0xfff0a0)); lamp_.position.y=11.6; lh.add(lamp_); const lhRoof=shadow(new THREE.Mesh(new THREE.ConeGeometry(1.1,1.2,8),flat(0x2a2c32))); lhRoof.position.y=12.7; lh.add(lhRoof);
const lhGlow=L.glow([30,11.6,7],0xfff0a0,40,30,0);
// pier + freighter
const pier=new THREE.Group(); pier.position.set(-22,0,8); world.add(pier); bx(pier,3,.3,22,0x9a6b42,0,.5,11); for(let i=0;i<8;i++) for(const s of [-1,1]) bx(pier,.25,1.6,.25,0x6b4a33,s*1.3,-.2,1+i*3);
const ship=new THREE.Group(); world.add(ship); const hull=new THREE.Group(); ship.add(hull); bx(hull,6,3,26,0x2a3a5a,0,0,0); bx(hull,6.05,.8,26.05,0xb8403a,0,-1.1,0); const shipLine=bx(hull,6.1,.12,26.1,0xf6f2ea,0,-.6,0);
for(let i=0;i<14;i++) bx(hull,2,1.8,2.6,[0xd64f4f,0x3f78c4,0xefc14d,0x4fa28f,0xf09a4a][i%5],(i%2?-1.1:1.1),2.4+Math.floor(i/7)*0,-9+Math.floor(i/2)*2.8);
bx(hull,5,4,4,0xf2f2ee,0,3.5,10.5); bx(hull,1,3,1,0x2a2c32,0,6.5,11);
// desalination plant
const desal=new THREE.Group(); desal.position.set(20,0,-8); world.add(desal); bx(desal,10,4,6,0xd8dce0,0,2,0); for(const x of [-3,0,3]){ const tk=shadow(new THREE.Mesh(new THREE.CylinderGeometry(1,1,3,10),flat(0xc8ccd2))); tk.position.set(x,1.5,4.4); desal.add(tk); }
const dsign=textSign('DESALINATION',4.6,.7,'#2a6a94','#ffffff'); dsign.position.set(0,3.4,3.04); desal.add(dsign); const doff=textSign('NOT NEEDED',3.2,.6,'#d64f4f','#ffffff'); doff.position.set(0,2.4,3.05); desal.add(doff);
// salt crystals leaving the sea
const CN=700, crys=new THREE.InstancedMesh(new THREE.BoxGeometry(.16,.16,.16),glowM(0xffffff),CN); crys.frustumCulled=false; sc.add(crys); const cd=[...Array(CN)].map(()=>[R(),R(),R(),R()]);
// ice floes
const IN=500, ice=new THREE.InstancedMesh(new THREE.BoxGeometry(1,.14,1),flat(0xe8f4fa),IN); ice.frustumCulled=false; ice.receiveShadow=true; world.add(ice); const icd=[...Array(IN)].map(()=>[R(),R(),R(),R()]);
const SN=400, snow=new THREE.InstancedMesh(new THREE.BoxGeometry(.05,.05,.05),glowM(0xffffff),SN); snow.frustumCulled=false; sc.add(snow); const snd=[...Array(SN)].map(()=>[R(),R(),R()]);
// currents ribbon (glowing loop over the sea)
const curve=new THREE.CatmullRomCurve3([V(-60,1,30),V(-20,1,70),V(40,1,80),V(70,1,40),V(40,1,15),V(-20,1,18)],true);
const ribbon=new THREE.Mesh(new THREE.TubeGeometry(curve,200,.5,6,true),glowM(0x2a90c0,{transparent:true,opacity:.6,fog:false})); world.add(ribbon);
const RN=120, rp=new THREE.InstancedMesh(new THREE.ConeGeometry(1.2,3.2,5),glowM(0x9ae8ff,{fog:false}),RN); rp.frustumCulled=false; world.add(rp);
const curGlow=[L.glow([10,6,45],0x57e0ff,30,60,0)];
// salt layer vs 40-storey building (far set, x=-300 z=-300)
const cmp=new THREE.Group(); cmp.position.set(-300,0,-300); cmp.scale.setScalar(.1); sc.add(cmp); bx(cmp,400,.1,400,0x8ab85a,0,-.05,0).castShadow=false;
const bldg=new THREE.Group(); cmp.add(bldg); bx(bldg,30,166,30,0xc8d4e0,-28,83,0); for(let f=4;f<166;f+=4.15) bx(bldg,30.2,.6,30.2,0x7fa8c8,-28,f,0);
const saltSlab=bx(cmp,260,166,120,new THREE.MeshLambertMaterial({color:0xffffff,emissive:0x5a5a5a}),130,83,-20); const saltCap=bx(cmp,260,.5,120,0xffffff,130,166,-20);
const hLab=textSign('166 m OF SALT',22,4,'#ffffff','#2a2c32'); hLab.position.set(60,172,41); cmp.add(hLab); const bLab=textSign('40 STOREYS',16,3.4,'#2a2c32','#ffffff'); bLab.position.set(-28,172,16); cmp.add(bLab);
const tiny=mk(person,{shirt:0xd64f4f,pants:0x2a2f3a,skin:0xd9a27a,hair:0x2a1a12});
// underwater reef set (x=300)
const reef=new THREE.Group(); reef.position.set(300,0,0); sc.add(reef); bx(reef,200,.2,200,0xe8d8a8,0,-.1,0).castShadow=false;
const coralMs=[0xff7a8a,0xffb050,0xb88aff,0x57d0c0,0xff9ad0].map(c=>flat(c)), corals=[];
for(let i=0;i<60;i++){ const g=new THREE.Group(); g.position.set((R()-.5)*30,0,(R()-.5)*24-4); reef.add(g); const m=coralMs[i%5]; const n=2+Math.floor(R()*3); for(let j=0;j<n;j++){ const c=shadow(new THREE.Mesh(j%2?new THREE.ConeGeometry(.25,1.4+R(),5):new THREE.CylinderGeometry(.12,.18,1.2+R(),5),m)); c.position.set((R()-.5)*.6,.7,(R()-.5)*.6); c.rotation.set((R()-.5)*.6,0,(R()-.5)*.6); g.add(c); } if(i%4===0){ const b=shadow(new THREE.Mesh(new THREE.IcosahedronGeometry(.7,0),m)); b.position.y=.5; g.add(b); } g.scale.setScalar(.8+R()*.8); corals.push(g); }
for(let i=0;i<20;i++){ const r=rk(flat(0x8a8478)); r.position.set((R()-.5)*34,0,(R()-.5)*30); r.scale.setScalar(.6+R()); reef.add(r); }
const fishG=new THREE.ConeGeometry(.18,.6,5); fishG.rotateZ(-Math.PI/2); const tailG=new THREE.ConeGeometry(.14,.24,3); tailG.rotateZ(Math.PI/2); tailG.translate(-.38,0,0);
const mkFish=(c)=>{ const g=new THREE.Group(); const m=flat(c); g.add(new THREE.Mesh(fishG,m)); g.add(new THREE.Mesh(tailG,m)); reef.add(g); return g; };
const fishes=[...Array(40)].map((_,i)=>({g:mkFish([0xffb050,0x57d0ff,0xffe050,0xff7a8a,0xb88aff][i%5]),a:R()*6.28,r:3+R()*9,y:1+R()*4,s:.3+R()*.4,ph:R()}));
const fresh=[...Array(30)].map((_,i)=>({g:mkFish([0x6a8a4a,0x8a7a4a,0x5a7a6a][i%3]),a:R()*6.28,r:2+R()*7,y:1+R()*3,s:.4+R()*.3,ph:R()}));
const weeds=[]; for(let i=0;i<30;i++){ const w=shadow(new THREE.Mesh(new THREE.ConeGeometry(.15,2+R()*2,4),flat(0x3f8a48))); w.position.set((R()-.5)*26,1,(R()-.5)*22-4); reef.add(w); weeds.push(w); }
const shaftM=new THREE.MeshBasicMaterial({color:0x3a8aa8,transparent:true,opacity:.18,side:THREE.DoubleSide,depthWrite:false,fog:false,blending:THREE.AdditiveBlending}); for(let i=0;i<8;i++){ const s=new THREE.Mesh(new THREE.PlaneGeometry(2.5,30),shaftM); s.position.set(-12+i*3.4,12,-6+(i%3)*3); s.rotation.set(0,i*.4,.25); reef.add(s); }
const reefGlow=L.glow([300,8,2],0x57e0ff,25,30,0);
// ======================= timeline
const SH=[]; SEG.forEach((s,i)=>{ const a=i?s.start:0, b=i<NS-1?SEG[i+1].start:DUR; SH.push([a,b]); }); window.SHOTS=SH; window.DURATION=DUR;
let ZF=1.6; const P=(a,b,c,d,u)=>{ const tg=V(...c).lerp(V(...(d||c)),u); cam.position.lerpVectors(V(...a),V(...b),u); cam.position.sub(tg).multiplyScalar(ZF).add(tg); cam.lookAt(tg); };
const LT=[[0,'flat'],[SH[1][0],'key',.6],[SH[2][0],{'glow-fog':.55,'fill-rim':.45},.6],[SH[3][0],'key',.6],[SH[4][0],'fill-rim',.6],[SH[5][0],'glow-fog',.6],[SH[6][0],'flat',.6],[SH[7][0],{'glow-fog':.5,'fill-rim':.5},.6],[SH[7][0]+(SH[7][1]-SH[7][0])*.5,'fill-rim',.4]];
window.renderAt=t=>{ ZF=1.6; let k=SH.findIndex(s=>t<s[1]); if(k<0)k=NS-1; const T0=SH[k][0], u=(t-T0)/(SH[k][1]-T0), sub=(a,b)=>ss(0,1,(u-a)/(b-a));
 let salty=1, rise=0, sink=0, iceA=0, snowOn=0, ribbonA=0, flow=1, dying=0, freshOn=0, saltFish=true, plantOff=false;
 [hero,...kids,tiny].forEach(reset); kids.forEach(k=>k.visible=false); tiny.visible=false; cup.visible=false; coat.visible=false; hero.position.set(0,.06,5);
 switch(k){
 case 0: { salty=1-sub(.5,.8); rise=sub(.35,.95); hero.position.set(1,.06,6.2); hero.rotation.y=Math.PI; mood(hero,u<.5?'calm':'shock'); if(u<.4){ ZF=1; } if(u<.4) P([3,4,-3],[2.6,3.6,-1],[1,1.6,12],[1,2,14],sub(0,.4)); else P([2.6,2,3.2],[2.4,2.2,2.6],[1,1.6,9],[1,2.4,12],sub(.4,1)); } break;
 case 1: { salty=0; tiny.visible=false; tiny.position.set(-300+2,0,-300+6); tiny.rotation.y=Math.PI*.8; tiny.scale.setScalar(1); ZF=1; if(u<.5) P([-300+24,9,-300+40],[-300+20,11,-300+38],[-300+4,8,-300],[-300+4,9,-300],sub(0,.5)); else P([-300-10,2,-300+16],[-300-9,4,-300+15],[-300-2.8,6,-300],[-300+2,14,-300],sub(.5,1)); } break;
 case 2: { salty=0; dying=sub(.2,1); ZF=1; if(u<.5) P([300+8,4,14],[300+5,3.5,11],[300,2,-2],[300,2,-2],sub(0,.5)); else P([300+3,2,6],[300+2,2.6,5],[300,3,-1],[300,4.5,-1],sub(.5,1)); } break;
 case 3: { salty=0; sink=sub(.15,.7); hero.position.set(-22,.65,12); hero.rotation.y=Math.PI*.75; mood(hero,u>.4?'shock':'calm'); if(u<.5) P([-6,6,8],[-8,5,10],[-30,1,30],[-30,1,30],sub(0,.5)); else P([-36,1.4,18],[-35,1.2,19],[-30,-.2,26],[-30,-.4,28],sub(.5,1)); } break;
 case 4: { salty=0; sink=1; iceA=sub(0,.7); snowOn=1; coat.visible=true; hero.position.set(-22,.65,14); hero.rotation.y=Math.PI*.85; arms(hero,-.8,-.8); hero.children[0].rotation.z=Math.sin(t*20)*.02; mood(hero,'sad'); if(u<.5) P([-14,5,4],[-16,4.4,6],[-22,1,20],[-22,1,22],sub(0,.5)); else P([-19.4,2,10.4],[-19.6,1.9,11],[-22,1.3,14],[-22,1.4,14],sub(.5,1)); } break;
 case 5: { salty=0; ribbonA=1; flow=lg(1,.05,sub(.3,.9)); hero.visible=false; ZF=1; P([5,110,-35],[8,120,-28],[5,0,47],[5,0,47],u); } break;
 case 6: { salty=0; plantOff=true; cup.visible=true; hero.position.set(2,.06,6.6); hero.rotation.y=Math.PI*.1; arms(hero,0,u>.3?-2.2:-1.2); hero.children[1].rotation.x=u>.3?-.35:0; mood(hero,'happy'); kids.forEach((p,i)=>{ p.visible=true; p.position.set(-3+i*2.2,.06,7.6+(i%2)*.6); p.rotation.y=Math.PI+Math.sin(t+i)*.3; arms(p,-2.4+Math.sin(t*6+i)*.4,-2.4+Math.cos(t*6+i)*.4); p.position.y=.06+Math.abs(Math.sin(t*5+i))*.25; mood(p,'happy'); }); if(u<.5) P([2,2,1.4],[2.2,2,1.8],[2,1.6,6.6],[2,1.6,6.6],sub(0,.5)); else P([18,3.6,6],[18.4,3.4,5.4],[20,2.4,-5],[20,2.4,-5],sub(.5,1)); } break;
 case 7: { salty=0; freshOn=1; saltFish=false; dying=1; ZF=1; if(u<.5) P([300+6,3,12],[300+4,3,10],[300,2.5,-2],[300,2.5,-2],sub(0,.5)); else { P([0,6,0],[-20,60,-60],[0,1,20],[0,0,80],sub(.5,1)); } } break; }
 // ---- states
 seaM.color.set(new THREE.Color(0x2f8fc8).lerp(new THREE.Color(0x58b0d0),1-salty).lerp(new THREE.Color(0xdceef6),iceA*.6));
 cd.forEach((q,i)=>{ const on=rise>0&&q[3]<rise; const f=((q[0]+t*.15)%1); D.position.set(-14+q[1]*30,on?f*10*rise:-50,9+q[2]*24); D.scale.setScalar(on?1-f*.6:.0001); D.rotation.set(t*2+i,t,i); D.updateMatrix(); crys.setMatrixAt(i,D.matrix); }); crys.instanceMatrix.needsUpdate=true;
 ship.position.set(-30,lg(.2,-.8,sink),30); ship.rotation.y=.12;
 icd.forEach((q,i)=>{ const on=iceA>0&&q[3]<iceA; D.position.set(-60+q[0]*100,-.05,9+q[1]*60); D.rotation.set(0,q[2]*3,0); D.scale.set(on?1.5+q[2]*3:.0001,1,on?1.2+q[0]*2.5:.0001); D.updateMatrix(); ice.setMatrixAt(i,D.matrix); }); ice.instanceMatrix.needsUpdate=true;
 snd.forEach((q,i)=>{ const f=(t*.12+q[1])%1; D.position.set(cam.position.x+(q[0]-.5)*16,cam.position.y+6-f*10,cam.position.z+(q[2]-.5)*16); D.scale.setScalar(snowOn?1:.0001); D.updateMatrix(); snow.setMatrixAt(i,D.matrix); }); snow.instanceMatrix.needsUpdate=true;
 ribbon.visible=rp.visible=ribbonA>0; ribbon.material.opacity=.6*(0.3+.7*flow); for(let i=0;i<RN;i++){ const s=((i/RN)+t*.03*flow)%1; const p=curve.getPointAt(s), tg=curve.getTangentAt(s); D.position.copy(p).add(V(0,.6,0)); D.quaternion.setFromUnitVectors(V(0,1,0),tg); D.scale.setScalar(ribbonA?1:.0001); D.updateMatrix(); rp.setMatrixAt(i,D.matrix); } rp.instanceMatrix.needsUpdate=true;
 doff.visible=plantOff; desal.visible=true;
 corals.forEach((g,i)=>g.children.forEach(c=>{ if(!c.userData.base) c.userData.base=c.material.color.clone(); }));
 coralMs.forEach((m,i)=>{ if(!m.userData.base) m.userData.base=m.color.clone(); m.color.copy(m.userData.base).lerp(new THREE.Color(0xf2f2ee),dying*.85); });
 fishes.forEach((f,i)=>{ f.g.visible=saltFish; const a=f.a+t*f.s*(1-dying*.9); const up=dying*Math.max(0,dying*1.2-f.ph*.4); f.g.position.set(Math.cos(a)*f.r,f.y+up*6,Math.sin(a)*f.r-4); f.g.rotation.set(dying*Math.PI*f.ph,-a-Math.PI/2+(1-dying)*0,0); });
 fresh.forEach((f,i)=>{ f.g.visible=freshOn>0; const a=f.a+t*f.s; f.g.position.set(Math.cos(a)*f.r,f.y+Math.sin(t+i)*.3,Math.sin(a)*f.r-2); f.g.rotation.set(0,-a-Math.PI/2,0); });
 weeds.forEach((w,i)=>{ w.rotation.z=Math.sin(t*1.2+i)*.15; w.visible=k===7; });
 cmp.visible=k===1; reef.visible=k===2||k===7; world.visible=!(k===1||k===2||(k===7&&u<.5));
 if(cam.position.distanceTo(hero.getWorldPosition(V()).add(V(0,1.5,0)))<.5) hero.visible=false;
 // ---- lighting presets
 L.update(cam, L.blend(t, LT));
 composer.render();
 // ---- HUD
 const seg=SEG[k]; $('title').style.opacity=(1-ss(SEG[0].end-.5,SEG[0].end-.05,t))*ss(0,.3,t); $('n').textContent=seg.num; $('u').textContent=seg.unit; $('stage').textContent=seg.caption; $('r').innerHTML=seg.fact; $('el').textContent=''; $('wt').textContent='';
 let txt=''; for(const s of SEG) for(const l of s.lines){ if(t>=l.t&&t<l.t+l.d+.16){ const c=[]; let cur=[]; for(const x of l.text.split(' ')){ cur.push(x); if(cur.length>=6||(/[.,?:]$/.test(x)&&cur.length>=2)){ c.push(cur.join(' ')); cur=[]; } } if(cur.length)c.push(cur.join(' ')); const tot=c.reduce((a,b)=>a+b.length,0); let acc=0,p=(t-l.t)/l.d*tot; txt=c.at(-1); for(const q of c){ acc+=q.length; if(p<=acc){ txt=q; break; } } } } $('cap').textContent=t<SEG[0].lines[1].t?'':txt;
 const dip=k>0?1-ss(0,.45,t-SH[k][0]):0; $('fla').style.background='#000'; $('fla').style.opacity=dip*.7; $('fade').style.opacity=ss(DUR-.8,DUR,t); };
window.renderAt(0); window.ready=true;
