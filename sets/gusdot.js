import * as L from '../lib.js';
const {T,S,box,grp,mat,sign,cl,hsh,lerp}=L,e=.03;
/** bright block world over a lava sea. w.gus w.dot w.btn(talking red button, key U) w.duck(key Q) w.lava(y) w.press(k) */
export function world(){const w={};S.fog=new T.Fog(0x9fd4f5,45,130);
w.gus=L.cube({key:'G'});w.dot=L.cube({key:'D',skin:0xa9683f,shirt:0xf2c230,pants:0x6b3fa0,hair:0x4a2c86,style:'buns'});
// floating checker island
w.isle=grp(S);for(let x=-4;x<4;x++)for(let z=-3;z<3;z++){const k=hsh(x+9,z+5);box(1,1,1,(x+z)&1?0x7fd36a:0x69bf58,x+.5,-.5,z+.5,e,w.isle);box(1,.8+k*1.6,1,0xa8744a,x+.5,-1.4-k*.8,z+.5,e,w.isle)}
// pedestal + button
w.ped=grp(S,0,0,1.1);box(1.9,1.5,1.7,0x5b6478,0,.75,0,e,w.ped);box(2.1,.25,1.9,0xffc933,0,1.55,0,e,w.ped);const sg=sign(1.75,1.0,256);sg.set('DO NOT','#fff','#d3202c');sg.mesh.position.set(0,.98,.87);sg.mesh.scale.y=.55;const s2=sign(1.75,1.0,256);s2.set('PRESS!','#fff','#d3202c');s2.mesh.position.set(0,.42,.87);s2.mesh.scale.y=.55;w.ped.add(sg.mesh,s2.mesh);
w.btn=grp(w.ped,0,1.68,0);box(1.5,1.1,1.4,0xf0202e,0,.55,0,e,w.btn);
// button face: bored square eyes and a mouth that opens when it talks
w.eye=[-1,1].map(s=>{const g=grp(w.btn,s*.36,.7,.71);box(.5,.46,.06,0xffffff,0,0,0,.01,g);box(.2,.24,.06,0x1c1230,0,-.06,.03,.01,g);const l=box(.56,.28,.1,0xb3121e,0,.14,.04,.01,g);g.lid=l;return g});w.mo=box(.5,.1,.06,0x4a0810,0,.26,.71,.01,w.btn);
w.press=(k,t,talk=0)=>{const v=Math.max(0,L.ev('U',t));w.btn.scale.y=1-.62*k;w.mo.scale.y=talk?1+v*2.6:1;w.btn.rotation.z=talk?.05*Math.sin(t*9)*v:0};
// duck, looks along +x ; w.duck.h = head
const D=w.duck=grp(S),Y=0xffd21f;box(5,1.9,3.4,Y,0,.5,0,e,D);box(1.5,1.2,2.4,Y,-2.7,1.3,0,e,D);box(.8,.8,1.6,Y,-3.5,2.1,0,e,D);for(const s of[1,-1])box(2.6,1,.35,0xf0b400,-.5,.7,s*1.8,e,D);
D.h=grp(D,2.5,1.3,0);box(2.3,2.3,2.3,Y,0,1.1,0,e,D.h);D.up=box(1.3,.34,1.7,0xff7b1a,1.5,1.0,0,e,D.h);D.lo=grp(D.h,1.0,.72,0);box(1.2,.26,1.6,0xe0600c,.5,0,0,e,D.lo);
D.eyes=[1,-1].map(s=>{const g=grp(D.h,.93,1.72,s*.93);box(.66,.66,.66,0xffffff,0,0,0,.01,g);const q=new T.Mesh(new T.BoxGeometry(.4,.42,.4),new T.MeshBasicMaterial({color:0x1c1230,toneMapped:false}));q.position.set(.16,0,s*.16);g.add(q);g.q=q;return g});
D.b=grp(D.h,0,2.25,0);box(1.5,.2,1.5,0xffffff,0,.1,0,e,D.b);D.red=box(1.1,.55,1.1,0xf0202e,0,.42,0,e,D.b);
// lava sea
const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');for(let x=0;x<32;x++)for(let y=0;y<32;y++){const n=L.noise(x*.35,y*.35)*.6+hsh(x,y)*.4;g.fillStyle=n>.66?'#ffe14a':n>.5?'#ff9a1f':n>.3?'#ff5a12':'#d9300a';g.fillRect(x*2,y*2,2,2)}
const tx=new T.CanvasTexture(c);tx.magFilter=T.NearestFilter;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.repeat.set(7,7);tx.colorSpace=T.SRGBColorSpace;w.sea=new T.Mesh(new T.PlaneGeometry(220,220),new T.MeshBasicMaterial({map:tx,toneMapped:false}));w.sea.rotation.x=-Math.PI/2;S.add(w.sea);w.glow=new T.PointLight(0xff6a1a,0,30,1.2);S.add(w.glow);
w.bub=[...Array(14)].map((_,i)=>box(.7,.7,.7,i%2?0xffb52e:0xff6a14,0,0,0,e,S));w.bub.forEach(b=>{b.material=new T.MeshBasicMaterial({color:b.material.color,toneMapped:false});b.castShadow=false});
w.lava=(y,t,on=1)=>{w.sea.visible=!!on;w.sea.position.y=y;tx.offset.set(Math.sin(t*.25)*.15,t*.03);w.glow.intensity=on?18:0;w.glow.position.set(0,y+1.5,5);w.bub.forEach((b,i)=>{const p=(t*.7+i*.37)%1,a=i*2.4;b.visible=!!on;b.position.set(Math.cos(a)*(5+i*.7),y-.5+Math.sin(p*3.14)*1.3,Math.sin(a)*(5+i*.6)-1);b.scale.setScalar(.5+.7*hsh(i,2))})};
// distant block towers and clouds
for(let i=0;i<16;i++){const a=i/16*6.28+.2,r=26+hsh(i,1)*26,h=4+hsh(i,3)*14,x=Math.cos(a)*r,z=-Math.abs(Math.sin(a)*r)-12;box(4,h,4,[0x6fb6e8,0x8fd0a0,0xd9a1e0,0xf2c08a][i%4],x,h/2-9,z,.05,S);box(4.4,1,4.4,0x8ad873,x,h-8.6,z,.05,S)}
for(let i=0;i<9;i++){const g=grp(S,-26+i*6.5,13+hsh(i,7)*9,-38-hsh(i,8)*10);for(const[x,y,s]of[[0,0,3],[2.4,.4,2.4],[-2.2,-.2,2]]){const m=box(s*1.5,s*.8,s,0xffffff,x,y,0,.05,g);m.castShadow=false}}
w.reset=t=>{w.isle.visible=w.ped.visible=true;w.isle.position.y=0;w.ped.position.y=0;w.press(0,t);w.eye.forEach(g=>{g.visible=false});w.mo.visible=false;D.visible=false;D.scale.setScalar(1.35);w.ped.scale.y=.78;D.rotation.set(0,0,0);D.position.set(0,0,0);D.h.rotation.set(0,0,0);D.lo.rotation.z=-.02;D.red.position.y=.42;D.b.visible=false;D.eyes.forEach(g=>{g.q.scale.set(1,1,1);g.q.material.color.set(0x1c1230)});w.lava(-9,t,0);w.glow.intensity=0};
w.face=(on,lid=.14)=>{w.eye.forEach(g=>{g.visible=on;g.lid.position.y=lid});w.mo.visible=on};
return w}
