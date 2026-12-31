import * as L from '../lib.js';
const {T,S,box,grp,guy,sign,mat,sm,lerp,cl,arms,runPose,hsh}=L;
export function world(){L.sky().visible=false;S.background=new T.Color(0x07060a);S.fog=new T.Fog(0x07060a,14,48);const w={};
w.lift=grp(S);const wall=0x7d8794,dk=0x4b5563;
box(6.4,.3,6,0x3a3f4b,0,-.15,0,.05,w.lift);box(6.4,.3,6,0xb9c0c8,0,8.3,0,.05,w.lift);
w.backW=grp(w.lift);box(6.4,8.6,.3,wall,0,4.1,-3,.05,w.backW);for(let i=0;i<5;i++)box(1.1,3.6,.12,0x96a2b0,-2.4+i*1.2,5.7,-2.82,.06,w.backW);box(6,.18,.35,0xd7b56a,0,3.3,-2.6,.08,w.backW);box(6.1,2.8,.1,0x8a4a3a,0,1.6,-2.82,.05,w.backW);
for(const s of[1,-1]){box(.3,8.6,6,dk,s*3.15,4.1,0,.05,w.lift);box(.35,.18,5,0xd7b56a,s*2.85,3.3,0,.08,w.lift);box(.12,2.8,5.6,0x8a4a3a,s*2.98,1.6,0,.05,w.lift)}
w.lamp=new T.Mesh(new T.BoxGeometry(3,.1,1.6),new T.MeshBasicMaterial({color:0xfff3d6}));w.lamp.position.set(0,8.1,0);w.lift.add(w.lamp);w.pl=new T.PointLight(0xfff0d0,60,22,1.5);w.pl.position.set(0,7.2,.8);w.lift.add(w.pl);
w.front=grp(w.lift);for(const s of[1,-1])box(1.1,8.6,.4,dk,s*2.7,4.1,3,.05,w.front);box(6.4,1.5,.4,dk,0,7.7,3,.05,w.front);w.num=sign(1.7,.95);w.num.mesh.position.set(0,7.65,2.78);w.num.mesh.rotation.y=Math.PI;w.front.add(w.num.mesh);
w.door=[-1,1].map(s=>{const g=grp(w.front);box(2.16,7,.2,0x9aa4b1,s*1.08,3.5,3,.04,g);box(.1,7,.24,0x5b6470,s*.06,3.5,3,.03,g);return g});w.open=k=>w.door.forEach((d,i)=>d.position.x=(i?1:-1)*2.05*k);
// button panel (close-up set)
w.panel=grp(S,0,0,60);box(5,8.6,.3,0xaab3bf,0,4,0,.12,w.panel);w.btn=[];for(let i=0;i<12;i++){const x=i%2?.95:-.95,y=1.3+Math.floor(i/2)*.98;const b=new T.Mesh(new T.CylinderGeometry(.4,.44,.22,28),mat(0xf2ecd8,{emissive:0xffd27a,emissiveIntensity:.15}));b.rotation.x=Math.PI/2;b.position.set(x,y,.22);w.panel.add(b);const s=sign(.44,.44,128);s.set(String(i+1),'#2a2430','#f2ecd8');s.mesh.position.set(x,y,.345);w.panel.add(s.mesh);w.btn.push(b)}
w.b13=grp(w.panel,0,7.25,.22);{const b=new T.Mesh(new T.CylinderGeometry(.52,.57,.26,28),new T.MeshBasicMaterial({color:0xe01526,toneMapped:false}));b.rotation.x=Math.PI/2;w.b13.add(b);const s=sign(.6,.6,128);s.set('13','#fff','#e01526');s.mesh.position.z=.145;w.b13.add(s.mesh)}w.rl=new T.PointLight(0xff2030,0,12);w.rl.position.set(0,7.1,1.8);w.panel.add(w.rl);w.wl=new T.PointLight(0xfff0d0,30,20);w.wl.position.set(2,6,6);w.panel.add(w.wl);
// corridor
w.hall=grp(S);for(let i=0;i<9;i++){const z=6+i*5;box(8,.3,5,i%2?0x5a2030:0x64283a,0,-.15,z,.02,w.hall);for(const s of[1,-1]){box(.3,9,5,0x5d5566,s*4,4.3,z,.02,w.hall);box(.2,5,2.1,0x3a2a2a,s*3.85,2.5,z,.05,w.hall);box(.24,.22,.22,0xd7b56a,s*3.7,2.4,z+.7,.06,w.hall)}box(8,.3,5,0x37333f,0,8.8,z,.02,w.hall)}box(8,9,.3,0x1b1720,0,4.3,49,.02,w.hall);
w.hl=[14,27,40].map(z=>{const m=new T.Mesh(new T.BoxGeometry(1.6,.12,.5),new T.MeshBasicMaterial({color:0xff3b3b,toneMapped:false}));m.position.set(0,8.55,z);w.hall.add(m);const p=new T.PointLight(0xff3a3a,60,20,1.4);p.position.set(0,7.6,z);w.hall.add(p);return{m,p}});
w.reset=()=>{w.pl.position.set(0,7.2,.8);w.lift.visible=w.backW.visible=w.front.visible=true;w.panel.visible=w.hall.visible=false;w.open(0);w.pl.intensity=60;w.lamp.material.color.set(0xfff3d6);w.rl.intensity=0;w.b13.visible=false;w.num.set('9')};
w.light=k=>{w.pl.intensity=60*k;w.lamp.material.color.set(0xfff3d6).multiplyScalar(.12+.88*k)};w.red=k=>w.hl.forEach(h=>{h.p.intensity=60*k;h.m.material.color.set(0xff3b3b).multiplyScalar(.1+.9*k)});return w}
export const flick=(t,s=0)=>hsh(Math.floor(t*18),s)>.42?1:.12;
export function pizza(p){const g=grp(p);box(2,.36,2,0xe9dcc0,0,0,0,.05,g);box(2.02,.1,2.02,0xc8372d,0,.02,0,.03,g);const s=sign(1.3,.5,128);s.set('PIZZA','#c8372d','#e9dcc0');s.mesh.rotation.x=-Math.PI/2;s.mesh.position.y=.19;g.add(s.mesh);return g}
export const milo=k=>guy({key:k,shirt:0xd6402f,trim:0xffd23f,pants:0x2f3550,cap:0xd6402f,hair:0x3a2318});
