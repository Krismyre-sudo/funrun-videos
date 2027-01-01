import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const W=1080,H=1920;
export const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
export const S=new T.Scene();
export const cam=new T.PerspectiveCamera(50,W/H,.1,200);
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
export const hsh=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)};
export const noise=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g);return (hsh(i,j)*(1-u)+hsh(i+1,j)*u)*(1-v)+(hsh(i,j+1)*(1-u)+hsh(i+1,j+1)*u)*v};
export const fbm=(x,y)=>noise(x,y)*.55+noise(x*2.1,y*2.1)*.28+noise(x*4.3,y*4.3)*.17;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},lerp=(a,b,k)=>a+(b-a)*k;
export const back=x=>{x=cl(x);const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
// lights
export const hemi=new T.HemisphereLight(0xcfe4ff,0x9a6a4a,1.5);S.add(hemi);
export const sun=new T.DirectionalLight(0xffe0b0,3.4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-13,right:13,top:15,bottom:-13,near:1,far:70});sun.shadow.bias=-.0006;sun.shadow.normalBias=.04;S.add(sun,sun.target);
// sky
let skyM;export const sky=()=>skyM;
{const c=document.createElement('canvas');c.width=4;c.height=512;const g=c.getContext('2d'),q=g.createLinearGradient(0,0,0,512);q.addColorStop(0,'#2b6fd6');q.addColorStop(.35,'#6db4ee');q.addColorStop(.52,'#ffd9a8');q.addColorStop(1,'#ffd9a8');g.fillStyle=q;g.fillRect(0,0,4,512);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;
skyM=new T.Mesh(new T.SphereGeometry(150,24,24),new T.MeshBasicMaterial({map:t,side:T.BackSide,fog:false,toneMapped:false}));S.add(skyM)}
export const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.75,...o});
export function sh(m){m.castShadow=m.receiveShadow=true;return m}
export const box=(w,h,d,c,x=0,y=0,z=0,r=.12,p)=>{const m=sh(new T.Mesh(new RoundedBoxGeometry(w,h,d,3,r),mat(c)));m.position.set(x,y,z);p&&p.add(m);return m};
export const grp=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g};
// faces
export const faces={},mouths={};let mg;export function face(n,f){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.lineCap='round';g.lineJoin='round';const mc=document.createElement('canvas');mc.width=mc.height=512;mg=mc.getContext('2d');mg.lineCap='round';f(g);const mk=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};faces[n]=mk(c);mouths[n]=mk(mc)}
export const eye=(g,x,y,rx,ry,px,py,pr)=>{g.fillStyle='#fff';g.strokeStyle='#2a1712';g.lineWidth=9;g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();g.stroke();g.fillStyle='#2a1712';g.beginPath();g.arc(x+px,y+py,pr,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x+px+pr*.3,y+py-pr*.35,pr*.3,0,7);g.fill()};
const brow=(g,p)=>{g.strokeStyle='#8c3413';g.lineWidth=34;g.beginPath();g.moveTo(p[0],p[1]);g.quadraticCurveTo(p[2],p[3],p[4],p[5]);g.stroke()};
const mouth=(g,x,y,w,h,teeth)=>{g=mg;g.fillStyle='#5a1518';g.strokeStyle='#2a1712';g.lineWidth=9;g.beginPath();g.roundRect(x-w/2,y,w,h,Math.min(w,h)/2.3);g.fill();g.save();g.clip();if(teeth){g.fillStyle='#fff';g.fillRect(x-w*.3,y,w*.27,h*.38);g.fillRect(x+w*.05,y,w*.27,h*.3)}g.fillStyle='#e8656b';g.beginPath();g.ellipse(x,y+h*1.02,w*.34,h*.3,0,0,7);g.fill();g.restore();g.stroke()};
face('happy',g=>{eye(g,165,215,52,62,8,6,30);eye(g,347,215,52,62,-8,6,30);brow(g,[90,130,256,70,422,130]);mouth(g,256,335,210,110,1)});
face('hungry',g=>{eye(g,165,225,52,46,22,12,26);eye(g,347,225,52,46,22,12,26);brow(g,[95,165,256,140,417,140]);mouth(g,256,330,190,75,1);g.fillStyle='#8fd4ff';g.beginPath();g.ellipse(335,425,14,30,0,0,7);g.fill()});
face('hm',g=>{eye(g,165,220,50,54,0,24,24);eye(g,347,215,50,64,0,28,24);brow(g,[95,150,200,165,256,140]);brow(g,[256,140,340,60,417,100]);mg.strokeStyle='#2a1712';mg.lineWidth=16;mg.beginPath();mg.moveTo(200,372);mg.quadraticCurveTo(256,345,312,375);mg.stroke()});face('talk',g=>mouth(g,256,335,165,135,1));
face('shock',g=>{eye(g,155,215,72,86,0,0,17);eye(g,357,215,72,86,0,0,17);brow(g,[85,85,256,30,427,85]);mouth(g,256,335,130,150,1)});
face('soft',g=>{g.strokeStyle='#2a1712';g.lineWidth=18;for(const x of [165,347]){g.beginPath();g.arc(x,240,45,Math.PI*1.1,Math.PI*1.9);g.stroke()}brow(g,[95,150,256,85,417,150]);mouth(g,256,335,170,80,1);g.fillStyle='rgba(240,90,90,.45)';for(const x of [85,427]){g.beginPath();g.ellipse(x,320,45,28,0,0,7);g.fill()}});
face('panic',g=>{eye(g,155,220,70,82,-6,4,15);eye(g,357,220,70,82,6,4,15);brow(g,[80,150,256,10,432,150]);mouth(g,256,325,250,165,1);g.fillStyle='#8fd4ff';for(const[x,y]of[[45,120],[470,150]]){g.beginPath();g.ellipse(x,y,16,34,0,0,7);g.fill()}});
// ---- characters. rig: root,b(ody),h(ead),f(ace),m(outh),arm[2].e,leg[2].e ----
export function caveman(){const o={root:new T.Group()};S.add(o.root);const sk=0xd98f63,fur=0x6b4fa8,fd=0x4c3580,hair=0xc4501e;
o.b=grp(o.root,0,1.5,0);
const zig=(p,w,d,y,n)=>{for(const s of [1,-1])for(let i=0;i<n;i++){const m=sh(new T.Mesh(new T.ConeGeometry(w/n*.62,.42,4),mat(fur)));m.rotation.set(Math.PI,Math.PI/4,0,'YXZ');m.scale.z=.5;m.position.set(-w/2+w/n*(i+.5),y,s*(d/2-.08));p.add(m)}};
box(2.3,1.9,1.35,sk,0,1,0,.22,o.b);box(2.42,1.15,1.47,fur,0,.55,0,.2,o.b);zig(o.b,2.3,1.45,-.12,5);
const st=box(.75,1.75,1.5,fur,-.55,1.15,0,.14,o.b);st.rotation.z=.38;
for(const[x,y,s]of[[.6,.7,.3],[-.35,1.25,.26],[.05,.45,.2],[-.8,.5,.22]])box(s,s*1.2,.06,fd,x,y,.745,.03,o.b);
const bone=box(.75,.14,.14,0xfff3dc,0,1.93,.72,.06,o.b);
o.h=grp(o.b,0,2,0);box(1.95,1.65,1.6,sk,0,.85,0,.3,o.h);
o.f=new T.Mesh(new T.PlaneGeometry(1.7,1.55),new T.MeshStandardMaterial({map:faces.happy,transparent:true,roughness:.8}));o.f.position.set(0,.88,.812);o.h.add(o.f);{const g=new T.PlaneGeometry(1.7,1.55);g.translate(0,.239,0);o.m=new T.Mesh(g,new T.MeshStandardMaterial({map:mouths.happy,transparent:true,depthWrite:false,roughness:.8}));o.m.position.set(0,.641,.818);o.f.renderOrder=1;o.m.renderOrder=2;o.f.material.depthWrite=false;o.h.add(o.m)}
box(.42,.34,.34,0xc97a50,0,.83,.92,.13,o.h);
for(let i=0;i<7;i++){const a=(i-3)/3;box(.42,.55-.12*Math.abs(a),.4,hair,a*.85,.02+.24*a*a-.16,.72-.1*a*a,.12,o.h).rotation.z=a*.3}
box(2.08,.5,1.75,hair,0,1.6,-.06,.2,o.h);box(2.05,1.3,.5,hair,0,1.0,-.68,.2,o.h);
for(let i=0;i<11;i++){const m=sh(new T.Mesh(new T.ConeGeometry(.3,.85,5),mat(i%2?hair:0xd8622a)));const a=i/11*6.28;m.position.set(Math.cos(a)*.7*(i%2?1:.55),1.95,Math.sin(a)*.55*(i%2?1:.55)-.1);m.rotation.set(Math.sin(a)*.55,0,-Math.cos(a)*.6);o.h.add(m)}
const b2=box(1.0,.16,.16,0xfff3dc,.25,2.15,.35,.07,o.h);b2.rotation.z=.3;for(const s of[1,-1])for(const u of[.09,-.09])box(.2,.2,.2,0xfff3dc,.25+s*.5*Math.cos(.3)-u*.3,2.15+s*.5*Math.sin(.3)+u,.35,.08,o.h);
o.arm=[-1,1].map(s=>{const g=grp(o.b,s*1.5,1.75,0);box(.72,1.15,.78,sk,0,-.4,0,.18,g);const e=grp(g,0,-.95,0);box(.76,.95,.82,sk,0,-.38,0,.2,e);box(.82,.24,.88,fd,0,-.12,0,.08,e);g.e=e;return g});
o.leg=[-1,1].map(s=>{const g=grp(o.root,s*.6,1.5,0);box(.88,.95,.95,sk,0,-.45,0,.18,g);const e=grp(g,0,-.8,0);box(.92,.75,1,sk,0,-.32,.03,.18,e);g.e=e;return g});o.key='B';return human(o)}
export function dino(big,c0,d0){const o={root:new T.Group()};S.add(o.root);const c=c0||(big?0x2f8f86:0x46c9b4),d=d0||(big?0x1f6a68:0x2fa493),bl=0xffe9bd,sp=0xff8a3c;
o.b=grp(o.root,0,1.0,0);box(1.5,1.6,1.7,c,0,.7,0,.3,o.b);box(1.05,1.25,.2,bl,0,.62,.8,.1,o.b);
let p=o.b,z=-.8;o.tail=[];for(let i=0;i<4;i++){const g=grp(p,0,i?0:.35,z);box(1.05-.22*i,.95-.2*i,.8,c,0,0,-.3,.16,g);if(i<3){const s=sh(new T.Mesh(new T.ConeGeometry(.17,.4,4),mat(sp)));s.position.set(0,.55-.1*i,-.3);g.add(s)}o.tail.push(g);p=g;z=-.6}
o.h=grp(o.b,0,1.45,.25);const lg=big?1.25:1;box(1.7,1.15,1.4,c,0,.65,0,.3,o.h);box(1.4,.62,1.1*lg,c,0,.5,.95,.2,o.h);
o.j=grp(o.h,0,.2,.3);box(1.3,.3,1.45*lg,d,0,-.1,.5,.1,o.j);box(1.05,.08,1.15*lg,0xe8656b,0,.07,.5,.03,o.j);
for(const s of[1,-1]){box(.12,.12,.08,0x123c3a,s*.3,.68,1.5*(big?1.06:1),.03,o.h);
const e=grp(o.h,s*.62,1.05,.45);o['e'+s]=e;const r=big?.58:.6;box(r,r,.42,0xffffff,0,.05,0,.16,e);const pu=box(r*.52,r*.62,.1,0x1c1230,-s*.03,.05,.2,.05,e);box(r*.16,r*.16,.05,0xffffff,.06,.16,.26,.02,e);if(big){const w=box(.62,.17,.56,d,-s*.02,.31,.05,.06,e);w.rotation.z=s*.36}}
for(let i=0;i<(big?5:2);i++)for(const s of[1,-1]){const m=sh(new T.Mesh(new T.ConeGeometry(.1,big?.34:.18,4),mat(0xffffff)));m.rotation.x=Math.PI;m.position.set(s*(big?.62:.4),.1,1.4-(big?.26:.2)*i);o.h.add(m)}
for(let i=0;i<3;i++){const s=sh(new T.Mesh(new T.ConeGeometry(.2,.5,4),mat(sp)));s.position.set(0,1.4-.0*i,.3-.42*i);s.rotation.x=-.25*i;o.h.add(s)}
o.arm=[-1,1].map(s=>{const g=grp(o.b,s*.78,.95,.55);box(.28,.62,.3,d,0,-.2,.1,.1,g);return g});
o.leg=[-1,1].map(s=>{const g=grp(o.root,s*.52,1.0,0);box(.62,.85,.75,d,0,-.4,0,.16,g);box(.68,.3,1.0,d,0,-.85,.2,.1,g);return g});o.key=big?'M':'P';o.kind='dino';return reg(o)}
const chars=[];function reg(o){chars.push(o);return o}
function human(o){o.kind='human';o.face='happy';return reg(o)}
/** Modern blocky person. opt:{key,skin,shirt,trim,pants,shoe,hair,cap(colour|0),long(bool)} */
export function guy(p={}){const o={root:new T.Group()};S.add(o.root);const sk=p.skin||0xe0a57c,sr=p.shirt||0x2f6fb5,tr=p.trim||0xffc83d,pa=p.pants||0x39405a,ha=p.hair||0x2d1c16;
o.b=grp(o.root,0,1.5,0);box(1.95,1.95,1.2,sr,0,1,0,.24,o.b);box(1.99,.28,1.24,tr,0,.72,0,.08,o.b);box(.85,.3,1.0,sk,0,1.98,0,.1,o.b);box(1.9,.5,1.22,pa,0,.02,0,.12,o.b);box(.5,.36,.08,0xffffff,.45,1.4,.6,.04,o.b);
o.h=grp(o.b,0,2.1,0);box(1.8,1.6,1.5,sk,0,.82,0,.34,o.h);
o.f=new T.Mesh(new T.PlaneGeometry(1.6,1.5),new T.MeshStandardMaterial({map:faces.happy,transparent:true,depthWrite:false,roughness:.8}));o.f.position.set(0,.84,.765);o.f.renderOrder=1;o.h.add(o.f);
{const g=new T.PlaneGeometry(1.6,1.5);g.translate(0,.231,0);o.m=new T.Mesh(g,new T.MeshStandardMaterial({map:mouths.happy,transparent:true,depthWrite:false,roughness:.8}));o.m.position.set(0,.609,.772);o.m.renderOrder=2;o.h.add(o.m)}
box(.3,.24,.26,new T.Color(sk).multiplyScalar(.86).getHex(),0,.8,.84,.1,o.h);
box(1.92,.55,1.66,ha,0,1.5,-.06,.2,o.h);box(1.9,p.long?1.9:1.1,.42,ha,0,p.long?.55:1.0,-.66,.18,o.h);for(const s of[1,-1])box(.22,p.long?1.5:.62,1.0,ha,s*.9,p.long?.75:1.15,-.2,.1,o.h);
if(p.cap){box(1.98,.55,1.72,p.cap,0,1.66,-.04,.24,o.h);box(1.5,.14,.95,p.cap,0,1.47,1.1,.07,o.h);box(.5,.34,.06,0xffffff,0,1.7,.83,.03,o.h)}else for(let i=0;i<4;i++)box(.42,.3,.5,ha,-.66+i*.44,1.36-(i%2)*.06,.68,.12,o.h).rotation.z=(i-1.5)*.12;
o.arm=[-1,1].map(s=>{const g=grp(o.b,s*1.3,1.75,0);box(.62,1.0,.7,sr,0,-.35,0,.17,g);const e=grp(g,0,-.85,0);box(.6,.85,.66,sk,0,-.34,0,.17,e);g.e=e;return g});
o.leg=[-1,1].map(s=>{const g=grp(o.root,s*.5,1.5,0);box(.82,.95,.85,pa,0,-.45,0,.15,g);const e=grp(g,0,-.8,0);box(.8,.5,.82,pa,0,-.2,0,.12,e);box(.88,.32,1.12,p.shoe||0xf3f3f3,0,-.52,.1,.12,e);g.e=e;return g});
o.key=p.key||'B';return human(o)}
/** Extra square person: sharp cubes, huge head, short legs. p:{key,skin,shirt,pants,hair,style:'flat'|'buns'} */
export function cube(p={}){const o={root:new T.Group()};S.add(o.root);const sk=p.skin||0xe8ae82,sr=p.shirt||0x16a394,pa=p.pants||0x27325e,ha=p.hair||0xff7a1f,e=.035;
o.b=grp(o.root,0,1.5,0);box(1.5,1.5,1.05,sr,0,.55,0,e,o.b);box(1.52,.3,1.07,pa,0,-.08,0,e,o.b);box(.62,.62,.06,0xffffff,0,.72,.53,.02,o.b);box(.34,.34,.06,ha,0,.72,.56,.02,o.b);
o.h=grp(o.b,0,1.3,0);box(2.3,2.1,2.1,sk,0,1.05,0,e,o.h);
o.f=new T.Mesh(new T.PlaneGeometry(2.05,1.9),new T.MeshStandardMaterial({map:faces.happy,transparent:true,depthWrite:false,roughness:.8}));o.f.position.set(0,1.0,1.062);o.f.renderOrder=1;o.h.add(o.f);
{const g=new T.PlaneGeometry(2.05,1.9);g.translate(0,.293,0);o.m=new T.Mesh(g,new T.MeshStandardMaterial({map:mouths.happy,transparent:true,depthWrite:false,roughness:.8}));o.m.position.set(0,.707,1.07);o.m.renderOrder=2;o.h.add(o.m)}
box(2.4,.62,2.2,ha,0,2.1,0,e,o.h);box(2.4,1.3,.5,ha,0,1.3,-.86,e,o.h);
if(p.style=='buns')for(const s of[1,-1]){box(.9,.9,.9,ha,s*1.25,2.5,-.1,e,o.h);box(.42,1.1,1.2,ha,s*1.06,1.4,-.35,e,o.h)}
else{for(let i=0;i<3;i++)box(.72,.5+.22*((i*2)%3),.72,ha,-.78+i*.78,2.55,.3-.3*(i%2),e,o.h)}
o.arm=[-1,1].map(s=>{const g=grp(o.b,s*1.06,1.12,0);box(.56,.8,.6,sr,0,-.25,0,e,g);const q=grp(g,0,-.62,0);box(.55,.78,.58,sk,0,-.35,0,e,q);g.e=q;return g});
o.leg=[-1,1].map(s=>{const g=grp(o.root,s*.39,1.4,0);box(.72,.85,.8,pa,0,-.4,0,e,g);const q=grp(g,0,-.75,0);box(.74,.6,.9,0xfafafa,0,-.34,.05,e,q);g.e=q;return g});
o.key=p.key||'G';return human(o)}
// egg
export const shape=(g)=>{const p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);const k=1-.2*y;p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k);p.setY(i,y*1.3)}g.computeVertexNormals();return g};
export function mkEgg(base,spot,crack,sd,glow){const c=document.createElement('canvas');c.width=c.height=512;const eg=c.getContext('2d'),tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;let last=-1;const gc=document.createElement('canvas');gc.width=gc.height=512;const gg=gc.getContext('2d'),gt=new T.CanvasTexture(gc);gt.colorSpace=T.SRGBColorSpace;
const spots=[...Array(26)].map((_,i)=>[hsh(i+sd,1)*512,60+hsh(i+sd,2)*400,14+hsh(i+sd,3)*26]);
const draw=k=>{if(k===last)return;last=k;eg.fillStyle=base;eg.fillRect(0,0,512,512);eg.fillStyle=spot;for(const[x,y,q]of spots)for(const dx of[-512,0,512]){eg.beginPath();eg.ellipse(x+dx,y,q*.6,q,0,0,7);eg.fill()}
gg.fillStyle='#000';gg.fillRect(0,0,512,512);for(const g of glow?[eg,gg]:[eg]){g.strokeStyle=crack;g.lineWidth=glow?10:7;g.lineJoin='miter';const N=34,n=Math.floor(k*N/2);if(n>0){g.beginPath();for(let i=-n;i<=n;i++){const x=128+i*(512/N),y=238+(i%2?26:-22)+hsh(i,5)*14;i==-n?g.moveTo(x,y):g.lineTo(x,y)}g.stroke();if(k>.3){g.beginPath();g.moveTo(128,216);g.lineTo(140,165);g.lineTo(122,130);g.stroke()}if(k>.55){g.beginPath();g.moveTo(98,250);g.lineTo(84,300);g.lineTo(106,345);g.stroke()}}}tx.needsUpdate=gt.needsUpdate=true};draw(0);
const em=new T.MeshStandardMaterial({map:tx,roughness:.45,side:T.DoubleSide,...(glow?{emissiveMap:gt,emissive:0xffffff,emissiveIntensity:1.5}:{})});
const jag=(top)=>{const g=new T.SphereGeometry(1,34,10,0,6.2832,top?0:Math.PI*.47,top?Math.PI*.47:Math.PI*.53);const p=g.attributes.position,row=top?10:0;for(let i=0;i<=34;i++){const id=row*35+i;p.setY(id,p.getY(id)+(i%2?.12:-.1))}return sh(new T.Mesh(shape(g),em))};
const o={egg:sh(new T.Mesh(shape(new T.SphereGeometry(1,40,30)),em)),sT:jag(1),sB:jag(0),draw};S.add(o.egg,o.sT,o.sB);return o}
const pc=document.createElement('canvas');pc.width=pc.height=64;{const g=pc.getContext('2d'),q=g.createRadialGradient(32,32,2,32,32,30);q.addColorStop(0,'rgba(255,255,255,.9)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64)}
const pt=new T.CanvasTexture(pc);export const dust=[...Array(44)].map(()=>{const s=new T.Sprite(new T.SpriteMaterial({map:pt,color:0xe8c79a,transparent:true,depthWrite:false}));S.add(s);return s});

/** Desert canyon with palms and rocks. returns {ground,props} */
export function canyon(){S.fog=new T.Fog(0xf3b98a,38,95);const st=S.children.length;
// ground
function colorize(g,f){const p=g.attributes.position,a=new Float32Array(p.count*3),c=new T.Color();for(let i=0;i<p.count;i++){f(p.getX(i),p.getY(i),p.getZ(i),c);a.set([c.r,c.g,c.b],i*3)}g.setAttribute('color',new T.BufferAttribute(a,3))}
{const g=new T.PlaneGeometry(140,140,220,220);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){p.setY(i,fbm(p.getX(i)*.5,p.getZ(i)*.5)*.22-.14)}g.computeVertexNormals();
const a=new T.Color(0xb98556),b=new T.Color(0xd9ab74),d=new T.Color(0x8a9a4a);colorize(g,(x,y,z,c)=>{c.copy(a).lerp(b,fbm(x*.6,z*.6)*1.3-.1);const k=cl((fbm(x*.13+9,z*.13)-.52)*7);c.lerp(d,k*.75)});
const m=new T.Mesh(g,mat(0xffffff,{vertexColors:true,roughness:1}));m.receiveShadow=true;S.add(m)}
// canyon walls
for(const [rad,hh,seedo] of [[34,11,0],[50,21,40]]){const g=new T.CylinderGeometry(rad,rad,1,150,16,true).toNonIndexed();const p=g.attributes.position;
for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i)+.5,z=p.getZ(i),an=Math.atan2(z,x),ax=Math.cos(an)*9+seedo,az=Math.sin(an)*9;const top=hh*(.55+fbm(ax*.8,az*.8)*.95),yy=y*top,st=Math.floor(yy/2.4)*1.0;const r=rad+st*.9-(fbm(ax*2.2+yy*.3,az*2.2+yy*.35)-.5)*6;p.setXYZ(i,Math.cos(an)*r,yy-.4,Math.sin(an)*r)}
g.computeVertexNormals();const a=new T.Color(0xa9583a),b=new T.Color(0xe09a62);colorize(g,(x,y,z,c)=>c.copy(a).lerp(b,cl(.5+Math.sin(y*1.7+noise(x*.2,z*.2)*3)*.45)));
S.add(new T.Mesh(g,mat(0xffffff,{vertexColors:true,side:T.DoubleSide,flatShading:true,roughness:1})))}
const gnd=S.children[st],pre=S.children.length;
// props
const rock=(x,z,s)=>{const g=new T.IcosahedronGeometry(s,1);const p=g.attributes.position;for(let i=0;i<p.count;i++){const k=.8+.4*hsh(Math.round(p.getX(i)*50)+x,Math.round(p.getY(i)*50+p.getZ(i)*31));p.setXYZ(i,p.getX(i)*k,p.getY(i)*k*.75,p.getZ(i)*k)}g.computeVertexNormals();const m=sh(new T.Mesh(g,mat(0xa8735a,{flatShading:true,roughness:1})));m.position.set(x,s*.3,z);S.add(m)};
const palm=(x,z,h)=>{const G=new T.Group();for(let i=0;i<6;i++){const m=sh(new T.Mesh(new RoundedBoxGeometry(.75-.05*i,h/6+.08,.75-.05*i,2,.08),mat(i%2?0x7a4d2e:0x8d5c38)));m.position.set(Math.sin(i*.28)*.6*i/3,h/6*(i+.5),0);m.rotation.y=i*.3;G.add(m)}
const tx=Math.sin(1.4)*1.0;for(let k=0;k<8;k++){const L=new T.Group();for(let j=0;j<4;j++){const m=sh(new T.Mesh(new RoundedBoxGeometry(1.05-.18*j,.14,1.05,2,.05),mat(j%2?0x4fae4a:0x3f9643)));m.position.set(0,.25-j*j*.16,.5+j*.85);m.rotation.x=.12+j*.2;L.add(m)}L.rotation.y=k*Math.PI/4+x;L.position.set(tx,h,0);G.add(L)}G.position.set(x,-.1,z);S.add(G)};
for(const [x,z,s] of [[-9,-9,1.8],[10,-13,2.4],[-12,3,1.3],[8,-5,.8],[-6,-17,1.2],[13,6,2],[6,-22,1.6],[-14,-20,3],[-5,-4,.45],[5.5,1,.4]])rock(x,z,s);
for(const [x,z,h] of [[-8,-13,7],[9,-18,8.5],[-13,-24,9],[14,-9,7],[-11,8,7],[6,-27,8]])palm(x,z,h);
for(let i=0;i<120;i++){const x=(rnd()-.5)*44,z=(rnd()-.5)*50;if(Math.abs(x)<3.6)continue;const m=new T.Mesh(new T.ConeGeometry(.12,.5+rnd()*.5,4),mat(rnd()<.5?0x7d9a3e:0x9aad4c));m.position.set(x,.2,z);m.rotation.set(rnd()*.5,rnd()*3,rnd()*.5);m.castShadow=true;S.add(m)}
return {ground:gnd,props:S.children.slice(pre)}}
export function campfire(){const fire=new T.Group();S.add(fire);fire.position.set(-2.9,0,-3.8);for(let i=0;i<9;i++){const a=i/9*6.28,m=sh(new T.Mesh(new T.IcosahedronGeometry(.3,0),mat(0x8b7a74,{flatShading:true})));m.position.set(Math.cos(a)*.95,.12,Math.sin(a)*.95);fire.add(m)}
for(let i=0;i<4;i++){const l=box(.26,.26,1.5,0x6b3f22,0,.25,0,.06,fire);l.rotation.y=i*.8;l.rotation.x=.25}
const fl=[];for(let i=0;i<7;i++){const m=new T.Mesh(new T.ConeGeometry(.4-.03*i,1.3-.08*i,5),new T.MeshBasicMaterial({color:[0xff5a1c,0xff9a26,0xffd84a][i%3],toneMapped:false}));fl.push(m);fire.add(m)}
const fp=new T.PointLight(0xff8a3a,30,12);fp.position.y=1.2;fire.add(fp);
return {fire,tick:t=>{fl.forEach((m,i)=>{const s=.75+.5*noise(t*7,i*9);m.scale.set(1,s,1);m.position.set(Math.cos(i*2.4)*.35*(i?1:0),.3+.6*s,Math.sin(i*2.4)*.35);m.rotation.z=(noise(t*5,i+30)-.5)*.5});fp.intensity=22+14*noise(t*10,2);}}}
// overlay
const out=document.createElement('canvas');out.width=W;out.height=H;const o2=out.getContext('2d');document.body.append(out);
export function cap(txt,k,t,y=1400,col='#ffdf3a',size=170){if(k<0)return;const s=back(k/.16)*(1+.02*Math.sin(t*20));o2.save();o2.translate(W/2,y);o2.rotate(-.035);o2.font=size+'px Cap';const w=o2.measureText(txt).width;const f=Math.min(1,940/w);o2.scale(s*f,s*f);o2.textAlign='center';o2.textBaseline='middle';o2.lineJoin='round';o2.lineWidth=44;o2.strokeStyle='#1a0f14';o2.fillStyle='#1a0f14';o2.strokeText(txt,0,12);o2.fillText(txt,0,12);o2.strokeText(txt,0,0);o2.fillStyle=col;o2.fillText(txt,0,0);o2.restore()}
export function runPose(o,p,amp=1){o.leg[0].rotation.x=Math.sin(p)*amp;o.leg[1].rotation.x=-Math.sin(p)*amp;if(o.leg[0].e){o.leg[0].e.rotation.x=cl(Math.cos(p),0,1)*1.2*amp;o.leg[1].e.rotation.x=cl(-Math.cos(p),0,1)*1.2*amp}}
export const st={};export const N=(t,s)=>noise(t*9,s)*2-1;
/** neutral pose for a character (run() calls it for everyone before each frame) */
export function rest(o){o.root.rotation.set(0,0,0);o.b.rotation.set(0,0,0);o.h.rotation.set(0,0,0);runPose(o,0,0);
if(o.kind=='human'){o.b.position.y=1.5;o.h.userData.y??=o.h.position.y;o.h.position.y=o.h.userData.y;arms(o)}
else{o.j.rotation.x=.05;o.arm.forEach(a=>a.rotation.set(0,0,0))}}
/** both arms: fwd=x rotation (negative = forward/up), out=sideways angle, bend=elbow */
export const arms=(o,fwd=0,out=.12,bend=-.25)=>o.arm.forEach((a,i)=>{a.rotation.set(fwd,0,(i?1:-1)*out);a.e&&a.e.rotation.set(bend,0,0)});
/** place o standing on top of human h */
export const onHead=(o,h,y=2)=>{const v=new T.Vector3(0,y,.05);h.root.updateMatrixWorld(true);h.h.localToWorld(v);o.root.position.copy(v);o.root.rotation.copy(h.root.rotation);o.root.rotation.z+=h.b.rotation.z+h.h.rotation.z};
export const ev=(c,t)=>{const e=(window.ENV||{})[c];return e?e[Math.min(e.length-1,Math.round(t*30))]:-1};
/** ep={label,reset(t),scenes:[{d,f(u,q,st,t),caps:[[from,text,colour,size]]}]}  u=seconds into scene, q=0..1 */
export function run(ep){const starts=[];let a=0;for(const s of ep.scenes){starts.push(a);a+=s.d}
window.DUR=a;window.STARTS=starts;
window.draw=t=>{let n=starts.length-1;while(n>0&&t<starts[n])n--;const sc=ep.scenes[n],u=t-starts[n],q=u/sc.d;
Object.assign(st,{cx:0,cy:3.6,cz:10,lx:0,ly:3.4,lz:0,fov:52,roll:0,shake:0,dark:0,flash:0,flashCol:'255,255,255',exp:1.12,hemi:1.5,sun:3.4,capY:1440,sunAt:[0,0,0]});
for(const o of chars){rest(o);o.root.visible=false;o.root.position.set(0,0,0);if(o.kind=='human')o.face='happy';else o.tail.forEach((g,i)=>g.rotation.set(-.08,Math.sin(t*7-i*.7)*.22,0))}
dust.forEach(s=>{s.visible=false;s.material.color.set(0xe8c79a)});ep.reset&&ep.reset(t);sc.f(u,q,st,t);
for(const o of chars){const e=ev(o.key,t);if(o.kind=='human'){const F=o.face;o.f.material.map=faces[F];o.m.material.map=e>=0&&['hm','shock','hungry'].includes(F)?mouths.talk:mouths[F];o.m.scale.set(e>=0?1.08-.2*e:1,e>=0?.22+.95*e:1,1);if(e>=0){o.h.rotation.x-=.07*e;o.h.position.y+=.05*e}}else if(e>=0){o.j.rotation.x=.03+.55*e;o.h.rotation.x-=.12*e}}
hemi.intensity=st.hemi;sun.intensity=st.sun;R.toneMappingExposure=st.exp;sun.target.position.set(...st.sunAt);sun.position.copy(sun.target.position).add(new T.Vector3(11,20,12));sun.target.updateMatrixWorld();
const k=st.shake;cam.fov=st.fov;cam.updateProjectionMatrix();cam.position.set(st.cx+N(t,1)*k*2,st.cy+N(t,2)*k*2,st.cz);cam.lookAt(st.lx+N(t,3)*k,st.ly+N(t,4)*k,st.lz);cam.rotateZ(st.roll+N(t,5)*k*.12);
R.render(S,cam);o2.drawImage(R.domElement,0,0);
const v=o2.createRadialGradient(W/2,H/2,700,W/2,H/2,1250);v.addColorStop(0,'rgba(20,8,24,0)');v.addColorStop(1,'rgba(20,8,24,.42)');o2.fillStyle=v;o2.fillRect(0,0,W,H);
if(st.dark){o2.fillStyle=`rgba(6,3,12,${st.dark})`;o2.fillRect(0,0,W,H)}if(st.flash){o2.fillStyle=`rgba(${st.flashCol},${st.flash})`;o2.fillRect(0,0,W,H)}
const l=sc.caps||[];for(let i=l.length-1;i>=0;i--)if(u>=l[i][0]){if(l[i][1])cap(l[i][1],u-l[i][0]+.02,t,st.capY,l[i][2],l[i][3]);break}
o2.save();o2.font='52px Cap';o2.textAlign='center';o2.textBaseline='middle';const lw=o2.measureText(ep.label).width+60;o2.fillStyle='rgba(26,15,20,.72)';o2.beginPath();o2.roundRect(W/2-lw/2,206,lw,84,42);o2.fill();o2.fillStyle='#fff';o2.fillText(ep.label,W/2,250);o2.restore()};
window.shot=(t,q=.92)=>{window.draw(t);return out.toDataURL('image/jpeg',q)}}
/** text on a flat panel: {mesh,set(text,colour,background)} */
export function sign(w,h,px=256){const c=document.createElement('canvas');c.width=px*w/h;c.height=px;const g=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;let last;const mesh=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,toneMapped:false}));const o={mesh,set(x,col='#ff3b3b',bg='#120608'){const k=x+col+bg;if(k===last)return;last=k;g.fillStyle=bg;g.fillRect(0,0,c.width,c.height);g.fillStyle=col;g.font=`${px*.74}px Cap`;g.textAlign='center';g.textBaseline='middle';g.fillText(x,c.width/2,px*.54,c.width*.92);t.needsUpdate=true;o.a=[x,col,bg]}};document.fonts.load('20px Cap').then(()=>{if(o.a){last=0;o.set(...o.a)}});return o}
export {T,RoundedBoxGeometry,W,H};
