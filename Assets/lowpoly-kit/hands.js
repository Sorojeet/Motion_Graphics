import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { rng, flat, shadow, ss, person, woman, skyDome, house, rock, roundTree } from './kit.js';
import { makeLighting } from './lighting.js';
const TL=await (await fetch('/hands_timeline.json')).json(), SEG=TL.segments, R=rng(27), $=id=>document.getElementById(id), DUR=TL.duration, NS=SEG.length;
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
const reset=p=>{ p.visible=true; p.rotation.set(0,0,0); p.userData.pose(0,0); arms(p,0); p.children[1].rotation.set(0,0,0); p.children[0].position.y=1.25; p.children[0].rotation.set(0,0,0); mood(p,'calm'); p.userData.hands.forEach(h=>h.visible=true); };
const mk=(fn,o)=>{ const p=face(fn(o)); sc.add(p); p.userData.hands=[5,6].map(i=>{ const h=new THREE.Group(); h.position.set(0,-.78,0); p.children[i].add(h); bx(h,.16,.14,.12,o.skin,0,0,0); for(let f=0;f<4;f++) bx(h,.03,.1,.03,o.skin,-.055+f*.037,-.11,.02); bx(h,.04,.08,.04,o.skin,.09,-.03,.06); return h; }); return p; };
const hero=mk(person,{shirt:0x3f78c4,pants:0x3a3f49,hair:0x3a2418,skin:0xd9a27a});
const friend=mk(woman,{shirt:0xe8a03a,pants:0x4a3a2a,hair:0x2a1a12,skin:0xb8805a});
const anc=[...Array(5)].map((_,i)=>mk(i%2?woman:person,{shirt:[0x8a6a42,0x7a5a3a,0x9a7a4a,0x6a4a2a,0xa8885a][i],pants:0x6a5030,hair:[0x1a120c,0x2a1a10,0x3a2418][i%3],skin:[0x7a4a2a,0x6a4028,0x8a5a3a,0x5a3420,0x9a6a48][i]}));
const towns=[...Array(6)].map((_,i)=>mk(i%2?woman:person,{shirt:[0xd64f4f,0x4fa28f,0xb8a2e6,0xefc14d,0x7ec4bc,0xf0a79d][i],pants:[0x3a4a6a,0x5a4a3a][i%2],skin:[0xd9a27a,0x8a5a3a,0xe8c09a,0xb8805a][i%4],hair:[0x2a1a12,0x6a3a20,0x1a1a1a][i%3]}));
const stone=bx(anc[0].userData.hands[1],.16,.12,.16,0x8a8478,0,-.02,.1);
// ---------- giant bone hand (27 bones)
const boneHand=new THREE.Group(); sc.add(boneHand); const boneM=flat(0xf2ecdc), bones=[];
for(let i=0;i<8;i++){ const b=bx(boneHand,.42,.36,.3,boneM,-.66+(i%4)*.44,.3+Math.floor(i/4)*.42,0); bones.push(b); }
const fingers=[[-.75,3,0],[-.25,3.3,0],[.25,3.1,0],[.75,2.7,0]];
fingers.forEach(([x,len],f)=>{ const mc=bx(boneHand,.22,1.3,.22,boneM,x*.8,1.55,0); bones.push(mc); let y=2.3; [.75,.5,.38].forEach((l,j)=>{ const ph=bx(boneHand,.2,l*(len/3),.2,boneM,x,y+l*(len/3)/2,0); bones.push(ph); y+=l*(len/3)+.08; }); });
{ const g=new THREE.Group(); g.position.set(-.9,.9,0); g.rotation.z=.75; boneHand.add(g); bones.push(bx(g,.24,1.0,.24,boneM,0,.5,0)); bones.push(bx(g,.22,.6,.22,boneM,0,1.35,0)); bones.push(bx(g,.2,.45,.2,boneM,0,1.9,0)); }
// ---------- world
const world=new THREE.Group(); sc.add(world);
const groundM=flat(0x8ab85a); bx(world,1600,.04,1600,groundM,0,-.05,-100).castShadow=false;
// modern small town (around origin)
const townG=new THREE.Group(); world.add(townG); bx(townG,120,.06,8,0x5a5c62,0,0,0).castShadow=false; bx(townG,120,.2,3,0xd8d0c4,0,.1,-5.5); bx(townG,120,.2,3,0xd8d0c4,0,.1,5.5);
[0xf6b172,0xf2e6c8,0xa9b4d8,0xeaa985,0xd8e4ec,0xb8a2e6,0xf0a79d].forEach((c,i)=>{ const h=house(c,[0x9a4f3a,0x4b5a78,0x6b4a3a][i%3]); h.position.set(-36+i*12,0,-13); townG.add(h); });
for(let i=0;i<12;i++){ const t=roundTree(R,[flat(0x4f8a3a),flat(0x5a9a48)],flat(0x6b4a33),.8); t.position.set(-40+i*7.5,0,-7.4); townG.add(t); }
// wild valley (east, x 200): river, rocks, bushes, hamlet
const wild=new THREE.Group(); wild.position.set(200,0,0); world.add(wild); bx(wild,200,.05,200,0xa8b85a,0,.005,0).castShadow=false;
const river=new THREE.Mesh(new THREE.PlaneGeometry(200,6),new THREE.MeshLambertMaterial({color:0x4f8fb8})); river.rotation.x=-Math.PI/2; river.position.set(0,.08,8); wild.add(river);
for(let i=0;i<24;i++){ const r=rk(flat([0x8a8478,0x9a9488,0x7a746a][i%3])); r.position.set(-40+R()*80,0,4+R()*2+(i%2?6:-1)); r.scale.setScalar(.4+R()*.9); wild.add(r); }
const bushes=[]; for(let i=0;i<10;i++){ const g=new THREE.Group(); g.position.set(-10+i*3,0,-4-(i%2)*2); wild.add(g); const b=shadow(new THREE.Mesh(new THREE.IcosahedronGeometry(1.1,0),flat(0x3f7a38))); b.position.y=.9; g.add(b); for(let j=0;j<7;j++){ const m=new THREE.Mesh(new THREE.IcosahedronGeometry(.1,0),flat(0xd63a5a)); const a=j*.9; m.position.set(Math.cos(a)*.95,.9+Math.sin(j*2)*.5,Math.sin(a)*.95); g.add(m); } bushes.push(g); }
for(let i=0;i<30;i++){ const t=roundTree(R,[flat(0x3f7a38),flat(0x4f8a3a)],flat(0x6b4a33),1.1); t.position.set(-80+R()*160,0,-20-R()*50); wild.add(t); }
const huts=[]; for(let i=0;i<7;i++){ const g=new THREE.Group(); const a=i/7*Math.PI*2; g.position.set(30+Math.cos(a)*7,0,-10+Math.sin(a)*7); wild.add(g); const b=shadow(new THREE.Mesh(new THREE.CylinderGeometry(1.6,1.8,1.6,7),flat(0xb89a6a))); b.position.y=.8; g.add(b); const r=shadow(new THREE.Mesh(new THREE.ConeGeometry(2.2,1.8,7),flat(0xd8c070))); r.position.y=2.4; g.add(r); huts.push(g); }
// flakes (stone chips) and ghost objects
const FN=40, flakes=new THREE.InstancedMesh(new THREE.TetrahedronGeometry(.06,0),flat(0x9a9488),FN); flakes.frustumCulled=false; sc.add(flakes); const fd=[...Array(FN)].map(()=>[R(),R(),R()]);
const ghostM=new THREE.MeshBasicMaterial({color:0xd8f4ff,wireframe:true,transparent:true,opacity:.85});
const gm=(geo,x,y,z,p)=>{ const m=new THREE.Mesh(geo,ghostM); m.position.set(x,y,z); p.add(m); return m; };
const ghostTools=new THREE.Group(); world.add(ghostTools); { const sp=gm(new THREE.CylinderGeometry(.04,.04,2.6,6),0,1.6,0,ghostTools); sp.rotation.z=.4; gm(new THREE.ConeGeometry(.1,.3,4),-.52,2.8,0,ghostTools).rotation.z=.4; gm(new THREE.CylinderGeometry(.45,.35,.6,8),1.4,.9,0,ghostTools); gm(new THREE.ConeGeometry(.25,.7,6),-1.4,1.4,0,ghostTools); }
const ghostBooks=new THREE.Group(); world.add(ghostBooks); for(let i=0;i<5;i++) gm(new THREE.BoxGeometry(.8,1.1,.18),-1.6+i*.8,2.6+Math.sin(i)*.3,0,ghostBooks).rotation.z=(i-2)*.15;
const ghostMach=new THREE.Group(); world.add(ghostMach); { const w=gm(new THREE.TorusGeometry(1.6,.2,6,16),-6,1.8,0,ghostMach); gm(new THREE.BoxGeometry(6,4,4),4,2,-2,ghostMach); gm(new THREE.CylinderGeometry(.6,.8,9,8),7,4.5,-3,ghostMach); }
// foot painter: easel + canvas
const easel=new THREE.Group(); world.add(easel); bx(easel,.08,1.6,.08,0x6b4a33,-.4,.8,0).rotation.z=.12; bx(easel,.08,1.6,.08,0x6b4a33,.4,.8,0).rotation.z=-.12; const canvas=bx(easel,1.2,.9,.06,0xf6f2ea,0,1.2,.06); const paint=[]; for(let i=0;i<8;i++) paint.push(bx(easel,.18,.08,.02,[0xd64f4f,0x3f78c4,0xefc14d,0x4fa28f][i%4],-.4+(i%4)*.25,1.0+Math.floor(i/4)*.3,.1));
const brush=new THREE.Group(); bx(brush,.03,.03,.5,0x9a6b42,0,0,0); bx(brush,.05,.05,.08,0xd64f4f,0,0,.27);
// fireflies (glow + fog night)
const FF=50, flies=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.05,0),glowM(0xffe890),FF); flies.frustumCulled=false; sc.add(flies); const ffd=[...Array(FF)].map(()=>[R(),R(),R(),R()]);
const nightGlows=[L.glow([200,2.4,-22],0xffd27a,22,12,0),L.glow([200-3,2,-25],0x9ae8ff,8,8,0)];
// brain
const brain=new THREE.Group(); sc.add(brain); brain.position.set(-200,6,0); const brM=flat(0xe8a0b0); for(let i=0;i<40;i++){ const m=new THREE.Mesh(new THREE.IcosahedronGeometry(.9+R()*.4,0),brM); const a=R()*Math.PI*2,b=R()*Math.PI; m.position.set(Math.cos(a)*Math.sin(b)*2.4,Math.cos(b)*1.5,Math.sin(a)*Math.sin(b)*1.8); brain.add(m); }
const strip=new THREE.Group(); brain.add(strip); const stripM=glowM(0xc8602a); for(let i=0;i<9;i++){ const m=new THREE.Mesh(new THREE.IcosahedronGeometry(.42,0),stripM); const a=-1.2+i*.3; m.position.set(Math.sin(a)*2.6,Math.cos(a)*1.9,.4); strip.add(m); }
const brainGlow=L.glow([-200,7,3],0xffa040,14,12,0);
// ======================= timeline
const SH=[]; SEG.forEach((s,i)=>{ const a=i?s.start:0, b=i<NS-1?SEG[i+1].start:DUR; SH.push([a,b]); }); window.SHOTS=SH; window.DURATION=DUR;
let ZF=1.6; const P=(a,b,c,d,u)=>{ const tg=V(...c).lerp(V(...(d||c)),u); cam.position.lerpVectors(V(...a),V(...b),u); cam.position.sub(tg).multiplyScalar(ZF).add(tg); cam.lookAt(tg); };
// lighting per shot: FLAT / KEY / FILL+RIM / GLOW+FOG
const LT=[[0,'flat'],[SH[1][0],'key',.6],[SH[2][0],'fill-rim',.6],[SH[3][0],'key',.6],[SH[4][0],'glow-fog',.6],[SH[5][0],'flat',.6],[SH[6][0],'glow-fog',.6],[SH[7][0],'fill-rim',.6]];
window.renderAt=t=>{ ZF=1.6; let k=SH.findIndex(s=>t<s[1]); if(k<0)k=NS-1; const T0=SH[k][0], u=(t-T0)/(SH[k][1]-T0), sub=(a,b)=>ss(0,1,(u-a)/(b-a));
 let handOn=false, chips=0, ghostT=0, ghostB=0, ghostMc=0, flyOn=0, brainOn=false, easelOn=false, groundC=0x8ab85a;
 [hero,friend,...anc,...towns].forEach(reset); [friend,...anc,...towns].forEach(p=>p.visible=false); stone.visible=false; brush.parent&&brush.parent.remove(brush);
 switch(k){
 case 0: { handOn=true; hero.position.set(0,0,-4.8); arms(hero,-1.4+Math.sin(t*1.5)*.1,-1.2); hero.children[1].rotation.x=.3; mood(hero,'calm'); boneHand.position.set(1.3,2.0,-5.4); boneHand.rotation.set(0,Math.sin(t*.6)*.6,-.15); boneHand.scale.setScalar(.5); if(u<.45) P([3,2.2,1],[2.6,2.2,.4],[.4,2.1,-5],[.6,2.2,-5.2],sub(0,.45)); else P([2.6,2.4,.6],[2.4,2.5,0],[.7,2.2,-5.2],[.8,2.3,-5.2],sub(.45,1)); } break;
 case 1: { const q=u; anc.slice(0,1).forEach(p=>{ p.visible=true; p.userData.sit(); p.children[0].position.y=1.25; p.position.set(200,-.35,4); p.rotation.y=.4; }); const a0=anc[0]; stone.visible=q<.55; arms(a0,-1.2+(q<.55?Math.abs(Math.sin(t*6))*.6:0),-1.3+(q<.55?Math.abs(Math.sin(t*6+1))*.5:0)); a0.children[1].rotation.x=.4; mood(a0,q<.55?'calm':'shock'); a0.userData.hands.forEach(h=>{ h.visible=q<.55; h.scale.setScalar(Math.max(.01,1-sub(.5,.62))); }); chips=q<.55?1:0; P([203,1.8,7.8],[202.6,1.7,7.4],[200.2,.7,4.6],[200.2,.7,4.6],q); } break;
 case 2: { ghostT=1-sub(.15,.55); anc.forEach((p,i)=>{ p.visible=true; p.userData.hands.forEach(h=>h.visible=false); const b=bushes[i+2]; p.position.set(200+b.position.x,0,b.position.z+1.6); p.rotation.y=Math.PI; p.children[0].rotation.x=.45; p.children[0].position.y=1.1; p.children[1].rotation.x=Math.sin(t*3+i)*.15+.2; mood(p,'flat'); }); ghostTools.position.set(200+4,0,1.5); if(u<.5) P([208,3.6,10],[206,3,9],[204,1.2,-3],[204,1.2,-3.4],sub(0,.5)); else P([203.2,1.9,1.8],[203.6,1.8,1.4],[201.5,1.2,-2.6],[201.5,1.2,-2.6],sub(.5,1)); } break;
 case 3: { easelOn=true; const p=hero; p.userData.hands.forEach(h=>h.visible=false); p.position.set(200+14,.0,1); p.userData.sit(); p.children[0].position.y=1.25; p.position.y=-.35; p.rotation.y=Math.PI*.15; p.children[4].rotation.x=-1.45-.6+Math.sin(t*2.2)*.15; p.children[4].add(brush); brush.position.set(0,-.82,.1); brush.rotation.x=1.2; mood(p,'happy'); p.children[1].rotation.x=.25; paint.forEach((m,i)=>m.visible=i<Math.floor(u*9)); if(u<.5) P([216.6,2,5],[216.2,1.9,4.6],[214.6,1,1.4],[214.6,1,1.4],sub(0,.5)); else P([217.8,1.6,3.2],[217.5,1.5,2.8],[214.6,1,.6],[214.6,1,.6],sub(.5,1)); } break;
 case 4: { flyOn=1; ghostB=1-sub(.5,.85); anc.forEach((p,i)=>{ p.visible=true; p.userData.hands.forEach(h=>h.visible=false); const a=i/5*Math.PI*2; p.position.set(200+Math.cos(a)*2.2,0,-22+Math.sin(a)*2.2); p.rotation.y=Math.atan2(-Math.cos(a),-Math.sin(a)); p.userData.sit(); p.children[0].position.y=1.25; p.position.y=-.35; p.children[1].rotation.x=-.2+Math.sin(t*2+i)*.1; p.userData.mouth.scale.y=1.4+Math.abs(Math.sin(t*5+i))*1.6; }); ghostBooks.position.set(200,0,-22); if(u<.5) P([205,3.4,-14],[204,3,-15],[200,1,-22],[200,1.2,-22],sub(0,.5)); else P([200,2.6,-17],[200.4,2.4,-17.6],[200,2.8,-22],[200,3,-22],sub(.5,1)); } break;
 case 5: { ghostMc=1-sub(.4,.8); ghostMach.position.set(230,0,-2); towns.forEach((p,i)=>{ p.visible=true; p.userData.hands.forEach(h=>h.visible=false); const a=i/6*Math.PI*2+t*.12; p.position.set(230+Math.cos(a)*3.2,0,-10+Math.sin(a)*3.2); p.rotation.y=-a; p.userData.pose(t*3+i,.3); mood(p,'calm'); }); ZF=1; if(u<.55) P([250,30,40],[240,18,24],[230,0,-10],[230,1,-10],sub(0,.55)); else P([230,5,7],[231,4.4,6],[230,1,-10],[230,1.2,-10],sub(.55,1)); } break;
 case 6: { brainOn=true; ZF=1; brain.rotation.y=t*.25; strip.children.forEach((m,i)=>m.scale.setScalar(1+.25*Math.sin(t*4+i))); P([-200,7,12],[-200,6.5,10],[-200,6,0],[-200,6,0],u); } break;
 case 7: { handOn=true; hero.position.set(-1,0,-4.8); friend.visible=true; friend.position.set(.6,0,-4.8); hero.rotation.y=1.2; friend.rotation.y=-1.2; arms(hero,0,-1.2); arms(friend,-1.2,0); mood(hero,'happy'); mood(friend,'happy'); const shake=Math.sin(t*8)*.12; hero.children[6].rotation.x=-1.2+shake; friend.children[5].rotation.x=-1.2+shake; towns.slice(0,4).forEach((p,i)=>{ p.visible=true; p.position.set(-6+i*4,0,-6.2+(i%2)*.6); p.rotation.y=.2; arms(p,i%2?0:-2.6+Math.sin(t*6+i)*.3,i%2?-2.6+Math.sin(t*6)*.3:0); mood(p,'happy'); }); if(u<.55) P([-.2,2.2,.6],[0,2,0],[-.2,1.6,-4.8],[-.2,1.7,-4.8],sub(0,.55)); else { ZF=1; P([0,4,4],[10,40,50],[0,1.5,-5],[0,6,-30],sub(.55,1)); } } break; }
 // ---- states
 boneHand.visible=handOn&&k===0;
 fd.forEach((q,i)=>{ const f=(t*1.2+q[0])%1; D.position.set(200.3+(q[1]-.5)*f*1.6,.6+f*.8-f*f*1.4,4.6+(q[2]-.5)*f*1.6); D.scale.setScalar(chips?1:.0001); if(!chips) D.position.set(0,-50,0); D.rotation.set(t*5+i,t*3,0); D.updateMatrix(); flakes.setMatrixAt(i,D.matrix); }); flakes.instanceMatrix.needsUpdate=true;
 ghostTools.visible=k===2; ghostBooks.visible=k===4; ghostMach.visible=k===5; ghostM.opacity=(k===2?ghostT:k===4?ghostB:ghostMc)*(.85+.15*Math.sin(t*20));
 easel.visible=easelOn; easel.position.set(214.6,0,-.6); easel.rotation.y=0;
 ffd.forEach((q,i)=>{ const on=flyOn>0; D.position.set(200+(q[0]-.5)*10+Math.sin(t*.7+i)*.6,1+q[1]*4+Math.sin(t*1.3+i*2)*.4,-22+(q[2]-.5)*10); D.scale.setScalar(on?(.7+.5*Math.sin(t*5+i)):.0001); if(!on) D.position.set(0,-50,0); D.rotation.set(0,0,0); D.updateMatrix(); flies.setMatrixAt(i,D.matrix); }); flies.instanceMatrix.needsUpdate=true;
 brain.visible=brainOn;
 huts.forEach(h=>h.visible=true);
 if(cam.position.distanceTo(hero.getWorldPosition(V()).add(V(0,1.5,0)))<.5) hero.visible=false;
 // ---- lighting presets
 L.update(cam, L.blend(t, LT));
 composer.render();
 // ---- HUD
 const seg=SEG[k]; $('title').style.opacity=(1-ss(SEG[0].end-.5,SEG[0].end-.05,t))*ss(0,.3,t); $('n').textContent=seg.num; $('u').textContent=seg.unit; $('stage').textContent=seg.caption; $('r').innerHTML=seg.fact; $('el').textContent=''; $('wt').textContent='';
 let txt=''; for(const s of SEG) for(const l of s.lines){ if(t>=l.t&&t<l.t+l.d+.16){ const c=[]; let cur=[]; for(const x of l.text.split(' ')){ cur.push(x); if(cur.length>=6||(/[.,?:]$/.test(x)&&cur.length>=2)){ c.push(cur.join(' ')); cur=[]; } } if(cur.length)c.push(cur.join(' ')); const tot=c.reduce((a,b)=>a+b.length,0); let acc=0,p=(t-l.t)/l.d*tot; txt=c.at(-1); for(const q of c){ acc+=q.length; if(p<=acc){ txt=q; break; } } } } $('cap').textContent=t<SEG[0].lines[1].t?'':txt;
 const dip=k>0?1-ss(0,.45,t-SH[k][0]):0; $('fla').style.background='#000'; $('fla').style.opacity=dip*.7; $('fade').style.opacity=ss(DUR-.8,DUR,t); };
window.renderAt(0); window.ready=true;
