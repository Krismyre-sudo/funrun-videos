import * as L from '../lib.js';
const {T,S,box,grp,guy,mat,sm,lerp,cl,hsh}=L;
/** Snowed-in cabin, table for six. Table runs along z, the sixth seat is the near end (0,0,5.2). */
export function cabin(){L.sky().visible=false;S.background=new T.Color(0x060509);S.fog=new T.Fog(0x0a0706,18,46);const w={};
w.room=grp(S);const logs=[0x7a4a2a,0x6b3f24,0x835233];
for(let i=0;i<11;i++)box(1.2,.3,24,[0x5b3a24,0x65422a,0x523320][i%3],-6+i*1.2,-.15,1,.04,w.room);
for(let i=0;i<14;i++){const y=.5+i;for(const s of[1,-1])box(.8,1.02,24,logs[(i+1)%3],s*6.3,y,1,.3,w.room);
 // back wall with a door hole (x .9..3.7, y<6) and a window hole (x -3.9..-1.1, y 3..6)
 const seg=(a,b)=>box(b-a,1.02,.8,logs[i%3],(a+b)/2,y,-10,.3,w.room);
 if(i>=6)seg(-6.3,6.3);else if(i>=3){seg(-6.3,-3.9);seg(-1.1,.9);seg(3.7,6.3)}else{seg(-6.3,.9);seg(3.7,6.3)}}
for(let i=0;i<3;i++)box(13,.6,.6,0x4a2c1a,0,9.6,-8+i*6,.08,w.room);
const fr=0xb98250;box(.3,6.2,1,fr,.85,3,-10,.06,w.room);box(.3,6.2,1,fr,3.75,3,-10,.06,w.room);box(3.2,.35,1,fr,2.3,6.1,-10,.06,w.room);
box(3.2,.3,1,fr,-2.5,2.95,-10,.06,w.room);box(3.2,.3,1,fr,-2.5,6.05,-10,.06,w.room);box(.25,3.2,1,fr,-4,4.5,-10,.06,w.room);box(.25,3.2,1,fr,-1,4.5,-10,.06,w.room);box(.14,3,.3,fr,-2.5,4.5,-9.8,.03,w.room);box(2.9,.14,.3,fr,-2.5,4.5,-9.8,.03,w.room);
{const n=new T.Mesh(new T.PlaneGeometry(3.1,3.1),new T.MeshBasicMaterial({color:0x24406e,toneMapped:false}));n.position.set(-2.5,4.5,-10.3);w.room.add(n)}
box(3,1.1,.5,0xdfeaff,-2.5,3.45,-10.1,.3,w.room);
w.flakes=[...Array(26)].map((_,i)=>{const m=new T.Mesh(new T.BoxGeometry(.09,.09,.02),new T.MeshBasicMaterial({color:0xffffff}));w.room.add(m);return m});
w.door=grp(w.room,1,0,-9.7);box(2.6,5.85,.28,0x8d5a34,1.3,2.95,0,.06,w.door);for(const y of[1.2,4.6])box(2.4,.3,.12,0x3b3b42,1.3,y,.18,.03,w.door);box(.25,.25,.3,0xd7b56a,2.3,2.9,.25,.08,w.door);
w.snow=grp(w.room,2.3,0,-10.2);box(2.8,5.7,.6,0xe6f0ff,0,2.85,0,.25,w.snow);for(let i=0;i<12;i++)box(.5+hsh(i,1)*.6,.4+hsh(i,2)*.5,.5,0xf4f8ff,(hsh(i,3)-.5)*2.1,.4+hsh(i,4)*4.7,.25,.18,w.snow);
// table
w.table=grp(S);box(2.7,.28,8.6,0xa8703f,0,2.3,.4,.08,w.table);for(const s of[1,-1])for(const z of[-3.2,4])box(.35,2.2,.35,0x7a4a2a,s*1,1.1,z,.05,w.table);box(1.1,.03,8.7,0xb3323a,0,2.455,.4,.01,w.table);
const chair=(x,z,r)=>{const g=grp(S,x,0,z);g.rotation.y=r;box(1.7,.22,1.6,0x8a5a34,0,1.05,0,.06,g);for(const a of[1,-1])for(const b of[1,-1])box(.2,1,.2,0x6b4226,a*.7,.5,b*.65,.04,g);for(const a of[1,-1])box(.2,2.7,.2,0x6b4226,a*.72,2.3,-.75,.05,g);for(const y of[2.1,2.8,3.45])box(1.5,.32,.14,0x9a683d,0,y,-.75,.05,g);return g};
const P=[[0,-4.9,0],[-2.3,-2.3,.85],[2.3,-2.3,-.85],[-2.75,2.0,1.2],[2.75,2.0,-1.2],[0,5.6,Math.PI]];w.seats=P;w.chair=P.map(p=>chair(...p));
const pl=[[0,-3.3],[-.85,-1.9],[.85,-1.9],[-.85,1.8],[.85,1.8],[0,3.9]];
w.plate=pl.map(([x,z],i)=>{const g=grp(w.table,x,2.46,z);const cyl=(a,b,h,c,y,o)=>{const m=L.sh(new T.Mesh(new T.CylinderGeometry(a,b,h,36),mat(c,o)));m.position.y=y;g.add(m);return m};cyl(.62,.5,.1,0xf4f1ea,.05,{roughness:.35});cyl(.48,.34,.24,0xd9e4ee,.18,{roughness:.35});g.soup=cyl(.42,.42,.03,0xe0792a,.29);g.empty=cyl(.4,.4,.03,0xaebccb,.291);g.half=grp(g);for(let k=0;k<5;k++)box(.1,.05,.1,k%2?0xf2c94c:0x6fae4a,Math.cos(k*2.2)*.22,.31,Math.sin(k*2.2)*.22,.02,g.half);g.spoon=grp(g,.72,.06,0);box(.08,.05,.62,0xc9ced6,0,0,.1,.02,g.spoon);box(.17,.06,.22,0xc9ced6,0,0,-.28,.03,g.spoon);return g});
w.salt=grp(w.table,.32,2.46,.55);box(.28,.45,.28,0xffffff,0,.22,0,.06,w.salt);box(.3,.14,.3,0x9aa4b1,0,.5,0,.05,w.salt);
w.candle=grp(w.table,-.1,2.46,-.35);box(.3,.8,.3,0xf6ead0,0,.4,0,.08,w.candle);w.flame=new T.Mesh(new T.ConeGeometry(.12,.42,6),new T.MeshBasicMaterial({color:0xffb63d,toneMapped:false}));w.flame.position.y=1.05;w.candle.add(w.flame);
w.cl=new T.PointLight(0xffa04a,60,26,1.4);S.add(w.cl);w.fill=new T.PointLight(0xffc890,40,30,1.3);S.add(w.fill);w.cold=new T.PointLight(0x7fa8ff,0,22,1.4);S.add(w.cold);
const mk=(k,o)=>{const g=guy({key:k,...o});g.home=0;return g};
w.p=[mk('T',{shirt:0x3d7a4f,trim:0xe9dcc0,hair:0x2d1c16,skin:0xc98b62}),mk('M',{shirt:0xe0a52c,trim:0x7a3b1d,hair:0x5a2d18,long:1,skin:0xe8b48c}),mk('J',{shirt:0x3a6fb8,trim:0xffffff,hair:0xd9a441,cap:0x2b4f86,skin:0xe6aa84}),mk('V',{shirt:0x8b3fa0,trim:0xf0c0ff,hair:0x18131c,long:1,skin:0x9a6242}),mk('S',{shirt:0xc94b3a,trim:0x2a2a33,hair:0x7a7a80,skin:0xf0c39c})];
w.sit=(o,i)=>{const[x,z,r]=P[i];o.root.visible=true;o.root.position.set(x,-.28,z);o.root.rotation.y=r;o.leg.forEach(l=>{l.rotation.x=-1.5;l.e.rotation.x=1.45});L.arms(o,-.55,.08,-1.0)};
w.front=new T.PointLight(0xffd8a8,0,14,1.2);S.add(w.front);
w.reset=t=>{w.front.intensity=0;P.forEach((p,i)=>{w.chair[i].visible=true;w.chair[i].position.set(p[0],0,p[1]);w.chair[i].rotation.y=p[2]});w.plate.forEach(p=>{p.soup.visible=p.half.visible=true;p.empty.visible=false;p.soup.scale.set(1,1,1);p.spoon.rotation.y=0});w.table.visible=true;w.door.rotation.y=0;
 w.flakes.forEach((m,i)=>{const f=(t*.22+hsh(i,1))%1;m.position.set(-3.8+hsh(i,2)*2.6+Math.sin(t+i)*.15,6-f*2.4,-10.2)});w.light(1,t);w.cold.intensity=0;w.cold.position.set(-2.5,5,-8)};
w.light=(k,t)=>{const f=.88+.12*L.noise(t*8,3);w.cl.position.set(-.1,4.6,-.35);w.cl.intensity=70*k*f;w.fill.position.set(0,7.5,5);w.fill.intensity=46*k;w.flame.visible=k>.05;w.flame.scale.set(1,.8+.4*L.noise(t*9,4),1)};
w.steam=(t,x,y,z,n=16,op=.35)=>L.dust.slice(0,n).forEach((s,i)=>{const p=(t*.55+i/n)%1;s.visible=true;s.material.color.set(0xffffff);s.position.set(x+Math.sin(t*2+i*1.7)*.16*p+(hsh(i,1)-.5)*.35,y+p*1.7,z);const k=.35+p*.8;s.scale.set(k,k,1);s.material.opacity=op*Math.sin(p*3.14)});
return w}
