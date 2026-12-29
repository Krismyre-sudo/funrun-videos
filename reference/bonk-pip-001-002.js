import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const W=1080,H=1920;
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
const S=new T.Scene();S.fog=new T.Fog(0xf3b98a,38,95);
const cam=new T.PerspectiveCamera(50,W/H,.1,200);
let seed=7;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const hsh=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)};
const noise=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g);return (hsh(i,j)*(1-u)+hsh(i+1,j)*u)*(1-v)+(hsh(i,j+1)*(1-u)+hsh(i+1,j+1)*u)*v};
const fbm=(x,y)=>noise(x,y)*.55+noise(x*2.1,y*2.1)*.28+noise(x*4.3,y*4.3)*.17;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},lerp=(a,b,k)=>a+(b-a)*k;
const back=x=>{x=cl(x);const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
// lights
S.add(new T.HemisphereLight(0xcfe4ff,0x9a6a4a,1.5));
const sun=new T.DirectionalLight(0xffe0b0,3.4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-13,right:13,top:15,bottom:-13,near:1,far:70});sun.shadow.bias=-.0006;sun.shadow.normalBias=.04;S.add(sun,sun.target);
// sky
{const c=document.createElement('canvas');c.width=4;c.height=512;const g=c.getContext('2d'),q=g.createLinearGradient(0,0,0,512);q.addColorStop(0,'#2b6fd6');q.addColorStop(.35,'#6db4ee');q.addColorStop(.52,'#ffd9a8');q.addColorStop(1,'#ffd9a8');g.fillStyle=q;g.fillRect(0,0,4,512);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;
S.add(new T.Mesh(new T.SphereGeometry(150,24,24),new T.MeshBasicMaterial({map:t,side:T.BackSide,fog:false,toneMapped:false})))}
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.75,...o});
function sh(m){m.castShadow=m.receiveShadow=true;return m}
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
const pre=S.children.length;const gnd=S.children[S.children.length-3];
// props
const rock=(x,z,s)=>{const g=new T.IcosahedronGeometry(s,1);const p=g.attributes.position;for(let i=0;i<p.count;i++){const k=.8+.4*hsh(Math.round(p.getX(i)*50)+x,Math.round(p.getY(i)*50+p.getZ(i)*31));p.setXYZ(i,p.getX(i)*k,p.getY(i)*k*.75,p.getZ(i)*k)}g.computeVertexNormals();const m=sh(new T.Mesh(g,mat(0xa8735a,{flatShading:true,roughness:1})));m.position.set(x,s*.3,z);S.add(m)};
const palm=(x,z,h)=>{const G=new T.Group();for(let i=0;i<6;i++){const m=sh(new T.Mesh(new RoundedBoxGeometry(.75-.05*i,h/6+.08,.75-.05*i,2,.08),mat(i%2?0x7a4d2e:0x8d5c38)));m.position.set(Math.sin(i*.28)*.6*i/3,h/6*(i+.5),0);m.rotation.y=i*.3;G.add(m)}
const tx=Math.sin(1.4)*1.0;for(let k=0;k<8;k++){const L=new T.Group();for(let j=0;j<4;j++){const m=sh(new T.Mesh(new RoundedBoxGeometry(1.05-.18*j,.14,1.05,2,.05),mat(j%2?0x4fae4a:0x3f9643)));m.position.set(0,.25-j*j*.16,.5+j*.85);m.rotation.x=.12+j*.2;L.add(m)}L.rotation.y=k*Math.PI/4+x;L.position.set(tx,h,0);G.add(L)}G.position.set(x,-.1,z);S.add(G)};
for(const [x,z,s] of [[-9,-9,1.8],[10,-13,2.4],[-12,3,1.3],[8,-5,.8],[-6,-17,1.2],[13,6,2],[6,-22,1.6],[-14,-20,3],[-5,-4,.45],[5.5,1,.4]])rock(x,z,s);
for(const [x,z,h] of [[-8,-13,7],[9,-18,8.5],[-13,-24,9],[14,-9,7],[-11,8,7],[6,-27,8]])palm(x,z,h);
for(let i=0;i<120;i++){const x=(rnd()-.5)*44,z=(rnd()-.5)*50;if(Math.abs(x)<3.6)continue;const m=new T.Mesh(new T.ConeGeometry(.12,.5+rnd()*.5,4),mat(rnd()<.5?0x7d9a3e:0x9aad4c));m.position.set(x,.2,z);m.rotation.set(rnd()*.5,rnd()*3,rnd()*.5);m.castShadow=true;S.add(m)}
const props=S.children.slice(pre);
// faces
const faces={},mouths={};let mg;function face(n,f){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.lineCap='round';g.lineJoin='round';const mc=document.createElement('canvas');mc.width=mc.height=512;mg=mc.getContext('2d');mg.lineCap='round';f(g);const mk=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};faces[n]=mk(c);mouths[n]=mk(mc)}
const eye=(g,x,y,rx,ry,px,py,pr)=>{g.fillStyle='#fff';g.strokeStyle='#2a1712';g.lineWidth=9;g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);g.fill();g.stroke();g.fillStyle='#2a1712';g.beginPath();g.arc(x+px,y+py,pr,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x+px+pr*.3,y+py-pr*.35,pr*.3,0,7);g.fill()};
const brow=(g,p)=>{g.strokeStyle='#8c3413';g.lineWidth=34;g.beginPath();g.moveTo(p[0],p[1]);g.quadraticCurveTo(p[2],p[3],p[4],p[5]);g.stroke()};
const mouth=(g,x,y,w,h,teeth)=>{g=mg;g.fillStyle='#5a1518';g.strokeStyle='#2a1712';g.lineWidth=9;g.beginPath();g.roundRect(x-w/2,y,w,h,Math.min(w,h)/2.3);g.fill();g.save();g.clip();if(teeth){g.fillStyle='#fff';g.fillRect(x-w*.3,y,w*.27,h*.38);g.fillRect(x+w*.05,y,w*.27,h*.3)}g.fillStyle='#e8656b';g.beginPath();g.ellipse(x,y+h*1.02,w*.34,h*.3,0,0,7);g.fill();g.restore();g.stroke()};
face('happy',g=>{eye(g,165,215,52,62,8,6,30);eye(g,347,215,52,62,-8,6,30);brow(g,[90,130,256,70,422,130]);mouth(g,256,335,210,110,1)});
face('hungry',g=>{eye(g,165,225,52,46,22,12,26);eye(g,347,225,52,46,22,12,26);brow(g,[95,165,256,140,417,140]);mouth(g,256,330,190,75,1);g.fillStyle='#8fd4ff';g.beginPath();g.ellipse(335,425,14,30,0,0,7);g.fill()});
face('hm',g=>{eye(g,165,220,50,54,0,24,24);eye(g,347,215,50,64,0,28,24);brow(g,[95,150,200,165,256,140]);brow(g,[256,140,340,60,417,100]);mg.strokeStyle='#2a1712';mg.lineWidth=16;mg.beginPath();mg.moveTo(200,372);mg.quadraticCurveTo(256,345,312,375);mg.stroke()});face('talk',g=>mouth(g,256,335,165,135,1));
face('shock',g=>{eye(g,155,215,72,86,0,0,17);eye(g,357,215,72,86,0,0,17);brow(g,[85,85,256,30,427,85]);mouth(g,256,335,130,150,1)});
face('soft',g=>{g.strokeStyle='#2a1712';g.lineWidth=18;for(const x of [165,347]){g.beginPath();g.arc(x,240,45,Math.PI*1.1,Math.PI*1.9);g.stroke()}brow(g,[95,150,256,85,417,150]);mouth(g,256,335,170,80,1);g.fillStyle='rgba(240,90,90,.45)';for(const x of [85,427]){g.beginPath();g.ellipse(x,320,45,28,0,0,7);g.fill()}});
face('panic',g=>{eye(g,155,220,70,82,-6,4,15);eye(g,357,220,70,82,6,4,15);brow(g,[80,150,256,10,432,150]);mouth(g,256,325,250,165,1);g.fillStyle='#8fd4ff';for(const[x,y]of[[45,120],[470,150]]){g.beginPath();g.ellipse(x,y,16,34,0,0,7);g.fill()}});
const box=(w,h,d,c,x=0,y=0,z=0,r=.12,p)=>{const m=sh(new T.Mesh(new RoundedBoxGeometry(w,h,d,3,r),mat(c)));m.position.set(x,y,z);p&&p.add(m);return m};
const grp=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g};
// caveman: squat torso, big head, one brow, beard, mammoth-purple fur
function caveman(){const o={root:new T.Group()};S.add(o.root);const sk=0xd98f63,fur=0x6b4fa8,fd=0x4c3580,hair=0xc4501e;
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
o.leg=[-1,1].map(s=>{const g=grp(o.root,s*.6,1.5,0);box(.88,.95,.95,sk,0,-.45,0,.18,g);const e=grp(g,0,-.8,0);box(.92,.75,1,sk,0,-.32,.03,.18,e);g.e=e;return g});return o}
function dino(big,c0,d0){const o={root:new T.Group()};S.add(o.root);const c=c0||(big?0x2f8f86:0x46c9b4),d=d0||(big?0x1f6a68:0x2fa493),bl=0xffe9bd,sp=0xff8a3c;
o.b=grp(o.root,0,1.0,0);box(1.5,1.6,1.7,c,0,.7,0,.3,o.b);box(1.05,1.25,.2,bl,0,.62,.8,.1,o.b);
let p=o.b,z=-.8;o.tail=[];for(let i=0;i<4;i++){const g=grp(p,0,i?0:.35,z);box(1.05-.22*i,.95-.2*i,.8,c,0,0,-.3,.16,g);if(i<3){const s=sh(new T.Mesh(new T.ConeGeometry(.17,.4,4),mat(sp)));s.position.set(0,.55-.1*i,-.3);g.add(s)}o.tail.push(g);p=g;z=-.6}
o.h=grp(o.b,0,1.45,.25);const lg=big?1.25:1;box(1.7,1.15,1.4,c,0,.65,0,.3,o.h);box(1.4,.62,1.1*lg,c,0,.5,.95,.2,o.h);
o.j=grp(o.h,0,.2,.3);box(1.3,.3,1.45*lg,d,0,-.1,.5,.1,o.j);box(1.05,.08,1.15*lg,0xe8656b,0,.07,.5,.03,o.j);
for(const s of[1,-1]){box(.12,.12,.08,0x123c3a,s*.3,.68,1.5*(big?1.06:1),.03,o.h);
const e=grp(o.h,s*.62,1.05,.45);o['e'+s]=e;const r=big?.58:.6;box(r,r,.42,0xffffff,0,.05,0,.16,e);const pu=box(r*.52,r*.62,.1,0x1c1230,-s*.03,.05,.2,.05,e);box(r*.16,r*.16,.05,0xffffff,.06,.16,.26,.02,e);if(big){const w=box(.62,.17,.56,d,-s*.02,.31,.05,.06,e);w.rotation.z=s*.36}}
for(let i=0;i<(big?5:2);i++)for(const s of[1,-1]){const m=sh(new T.Mesh(new T.ConeGeometry(.1,big?.34:.18,4),mat(0xffffff)));m.rotation.x=Math.PI;m.position.set(s*(big?.62:.4),.1,1.4-(big?.26:.2)*i);o.h.add(m)}
for(let i=0;i<3;i++){const s=sh(new T.Mesh(new T.ConeGeometry(.2,.5,4),mat(sp)));s.position.set(0,1.4-.0*i,.3-.42*i);s.rotation.x=-.25*i;o.h.add(s)}
o.arm=[-1,1].map(s=>{const g=grp(o.b,s*.78,.95,.55);box(.28,.62,.3,d,0,-.2,.1,.1,g);return g});
o.leg=[-1,1].map(s=>{const g=grp(o.root,s*.52,1.0,0);box(.62,.85,.75,d,0,-.4,0,.16,g);box(.68,.3,1.0,d,0,-.85,.2,.1,g);return g});return o}
const EP=+(new URLSearchParams(location.search).get('ep')||1);const C=caveman(),D=dino(0),M=dino(1),D2=dino(0,0xff9f45,0xe07a24),D3=dino(0,0xf27bb0,0xcf5590);
// egg
const shape=(g)=>{const p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);const k=1-.2*y;p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k);p.setY(i,y*1.3)}g.computeVertexNormals();return g};
function mkEgg(base,spot,crack,sd,glow){const c=document.createElement('canvas');c.width=c.height=512;const eg=c.getContext('2d'),tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;let last=-1;const gc=document.createElement('canvas');gc.width=gc.height=512;const gg=gc.getContext('2d'),gt=new T.CanvasTexture(gc);gt.colorSpace=T.SRGBColorSpace;
const spots=[...Array(26)].map((_,i)=>[hsh(i+sd,1)*512,60+hsh(i+sd,2)*400,14+hsh(i+sd,3)*26]);
const draw=k=>{if(k===last)return;last=k;eg.fillStyle=base;eg.fillRect(0,0,512,512);eg.fillStyle=spot;for(const[x,y,q]of spots)for(const dx of[-512,0,512]){eg.beginPath();eg.ellipse(x+dx,y,q*.6,q,0,0,7);eg.fill()}
gg.fillStyle='#000';gg.fillRect(0,0,512,512);for(const g of glow?[eg,gg]:[eg]){g.strokeStyle=crack;g.lineWidth=glow?10:7;g.lineJoin='miter';const N=34,n=Math.floor(k*N/2);if(n>0){g.beginPath();for(let i=-n;i<=n;i++){const x=128+i*(512/N),y=238+(i%2?26:-22)+hsh(i,5)*14;i==-n?g.moveTo(x,y):g.lineTo(x,y)}g.stroke();if(k>.3){g.beginPath();g.moveTo(128,216);g.lineTo(140,165);g.lineTo(122,130);g.stroke()}if(k>.55){g.beginPath();g.moveTo(98,250);g.lineTo(84,300);g.lineTo(106,345);g.stroke()}}}tx.needsUpdate=gt.needsUpdate=true};draw(0);
const em=new T.MeshStandardMaterial({map:tx,roughness:.45,side:T.DoubleSide,...(glow?{emissiveMap:gt,emissive:0xffffff,emissiveIntensity:1.5}:{})});
const jag=(top)=>{const g=new T.SphereGeometry(1,34,10,0,6.2832,top?0:Math.PI*.47,top?Math.PI*.47:Math.PI*.53);const p=g.attributes.position,row=top?10:0;for(let i=0;i<=34;i++){const id=row*35+i;p.setY(id,p.getY(id)+(i%2?.12:-.1))}return sh(new T.Mesh(shape(g),em))};
const o={egg:sh(new T.Mesh(shape(new T.SphereGeometry(1,40,30)),em)),sT:jag(1),sB:jag(0),draw};S.add(o.egg,o.sT,o.sB);return o}
const E1=mkEgg('#fff1d2','#46c9b4','#4a2c1c',0),E2=mkEgg('#ffe9c9','#ff9f45','#4a2c1c',50),E3=mkEgg('#ffeaf2','#f27bb0','#4a2c1c',90),EX=mkEgg('#241a33','#3b2a55','#ff2a3c',130,1);
const {egg,sT,sB}=E1,drawEgg=E1.draw;const eggs=[E1,E2,E3,EX],babies=[D,D2,D3];
// cliff
const cliff=new T.Group();S.add(cliff);{const g=new T.BoxGeometry(90,60,40,90,50,1).toNonIndexed();const p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);if(z>19){const k=y>29.9?.25:1;z+=(fbm(x*.35+5,y*.5)-.5)*3.2*k-(y<29.9?.5:0);p.setZ(i,z)}}g.computeVertexNormals();const a=new T.Color(0xa9583a),b=new T.Color(0xe09a62),t=new T.Color(0xcf9d68);const nn=g.attributes.normal;const col=new Float32Array(p.count*3),c=new T.Color();for(let i=0;i<p.count;i++){const y=p.getY(i);nn.getY(i)>.7?c.copy(t):c.copy(a).lerp(b,cl(.5+Math.sin(y*2.2+noise(p.getX(i)*.3,3)*2)*.5));col.set([c.r,c.g,c.b],i*3)}g.setAttribute('color',new T.BufferAttribute(col,3));const m=new T.Mesh(g,mat(0xffffff,{vertexColors:true,flatShading:true,roughness:1}));m.receiveShadow=true;m.position.set(0,-30,-18.6);cliff.add(m)}
const tongue=box(1,.3,1,0xf0707a,0,0,0,.12,S);
const xe=[-1,1].map(s=>{const m=new T.Mesh(new RoundedBoxGeometry(.42,.3,.12,2,.05),new T.MeshBasicMaterial({color:0xff2a3c,toneMapped:false}));m.rotation.z=s*.35;S.add(m);return m});const xl=new T.PointLight(0xff2a3c,0,14);S.add(xl);
const hemi=S.children.find(o=>o.isHemisphereLight);
// nest + fire
const nest=new T.Group();S.add(nest);for(let i=0;i<30;i++){const a=i/30*6.28;const m=sh(new T.Mesh(new T.CylinderGeometry(.06,.06,1.3,5),mat(i%2?0xb98a45:0x8f6530)));m.position.set(Math.cos(a)*1.0,.14+hsh(i,8)*.22,Math.sin(a)*1.0);m.rotation.set(Math.PI/2,0,-a+hsh(i,4)*.8-.4,'YXZ');m.rotation.y=-a+hsh(i,4)*.9;nest.add(m)}
const fire=new T.Group();S.add(fire);fire.position.set(-2.9,0,-3.8);for(let i=0;i<9;i++){const a=i/9*6.28,m=sh(new T.Mesh(new T.IcosahedronGeometry(.3,0),mat(0x8b7a74,{flatShading:true})));m.position.set(Math.cos(a)*.95,.12,Math.sin(a)*.95);fire.add(m)}
for(let i=0;i<4;i++){const l=box(.26,.26,1.5,0x6b3f22,0,.25,0,.06,fire);l.rotation.y=i*.8;l.rotation.x=.25}
const fl=[];for(let i=0;i<7;i++){const m=new T.Mesh(new T.ConeGeometry(.4-.03*i,1.3-.08*i,5),new T.MeshBasicMaterial({color:[0xff5a1c,0xff9a26,0xffd84a][i%3],toneMapped:false}));fl.push(m);fire.add(m)}
const fp=new T.PointLight(0xff8a3a,30,12);fp.position.y=1.2;fire.add(fp);
// particles
const pc=document.createElement('canvas');pc.width=pc.height=64;{const g=pc.getContext('2d'),q=g.createRadialGradient(32,32,2,32,32,30);q.addColorStop(0,'rgba(255,255,255,.9)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64)}
const pt=new T.CanvasTexture(pc);const dust=[...Array(44)].map(()=>{const s=new T.Sprite(new T.SpriteMaterial({map:pt,color:0xe8c79a,transparent:true,depthWrite:false}));S.add(s);return s});
const chips=[...Array(22)].map((_,i)=>{const m=sh(new T.Mesh(new T.TetrahedronGeometry(.1+hsh(i,3)*.16),mat(i%3?0xfff1d2:0x46c9b4)));S.add(m);return m});
const loadG=0;
// overlay
const out=document.createElement('canvas');out.width=W;out.height=H;const o2=out.getContext('2d');document.body.append(out);
function cap(txt,k,t,y=1400,col='#ffdf3a',size=170){if(k<0)return;const s=back(k/.16)*(1+.02*Math.sin(t*20));o2.save();o2.translate(W/2,y);o2.rotate(-.035);o2.font=size+'px Cap';const w=o2.measureText(txt).width;const f=Math.min(1,940/w);o2.scale(s*f,s*f);o2.textAlign='center';o2.textBaseline='middle';o2.lineJoin='round';o2.lineWidth=44;o2.strokeStyle='#1a0f14';o2.fillStyle='#1a0f14';o2.strokeText(txt,0,12);o2.fillText(txt,0,12);o2.strokeText(txt,0,0);o2.fillStyle=col;o2.fillText(txt,0,0);o2.restore()}
function runPose(o,p,amp=1){o.leg[0].rotation.x=Math.sin(p)*amp;o.leg[1].rotation.x=-Math.sin(p)*amp;if(o.leg[0].e){o.leg[0].e.rotation.x=cl(Math.cos(p),0,1)*1.2*amp;o.leg[1].e.rotation.x=cl(-Math.cos(p),0,1)*1.2*amp}}
const CFG={1:{cuts:[0,2.2,4.7,7,9.1,11.2,13.7,15.6,19.2],id:[0,1,2,3,4,5,6,7]},2:{cuts:[0,1.9,4.3,7,9.2,12.6,15,18.9],id:[10,11,12,13,14,15,16]}}[EP],cuts=CFG.cuts;
const N=(t,s)=>noise(t*9,s)*2-1;
function runDust(t,x,z0,v,col){dust.forEach((s,i)=>{const life=.75,ph=(t/life+i/44)%1,born=t-ph*life;s.visible=true;const zz=z0+v*born;s.position.set(x+(hsh(i,Math.floor(t/life+i/44))-.5)*2.4,.2+ph*1.3,zz-.5);const k=.6+ph*2;s.scale.set(k,k,1);s.material.opacity=.5*(1-ph)})}
window.draw=(t)=>{let n=0;while(n<cuts.length-2&&t>=cuts[n+1])n++;const t0=cuts[n],u=t-t0,q=u/(cuts[n+1]-t0);n=CFG.id[n];const isC=n==7||n==10;cliff.visible=isC;gnd.visible=!isC;fire.visible=!isC;props.forEach(p=>p.visible=!isC||p.position.z<-4);tongue.visible=false;xe.forEach(m=>m.visible=false);xl.intensity=0;hemi.intensity=1.5;sun.intensity=3.4;R.toneMappingExposure=1.12;let dark=0;eggs.forEach(e=>{for(const m of[e.egg,e.sT,e.sB]){m.visible=false;m.rotation.set(0,0,0);m.scale.setScalar(1)}});
for(const o of[D,D2,D3,M]){o.root.visible=false;o.root.scale.setScalar(o===M?3.1:.62);o.root.rotation.set(0,0,0);o.h.rotation.set(0,0,0);o.j.rotation.x=.05;o.b.rotation.set(0,0,0);runPose(o,0,0);o.arm.forEach(a=>a.rotation.set(0,0,0));o.tail.forEach((g,i)=>{g.rotation.set(-.08,Math.sin(t*7-i*.7)*.22,0)})}
egg.visible=sT.visible=sB.visible=nest.visible=false;egg.rotation.set(0,0,0);egg.scale.setScalar(1);sT.scale.setScalar(1);sT.rotation.set(0,0,0);chips.forEach(c=>c.visible=false);dust.forEach(s=>{s.visible=false;s.material.color.set(0xe8c79a)});
C.root.position.set(0,0,0);C.root.rotation.set(0,0,0);C.b.rotation.set(0,0,0);C.b.position.y=1.5;C.h.rotation.set(0,0,0);runPose(C,0,0);C.arm.forEach((a,i)=>{a.rotation.set(0,0,i?.12:-.12);a.e.rotation.set(-.25,0,0)});
fl.forEach((m,i)=>{const s=.75+.5*noise(t*7,i*9);m.scale.set(1,s,1);m.position.set(Math.cos(i*2.4)*.35*(i?1:0),.3+.6*s,Math.sin(i*2.4)*.35);m.rotation.z=(noise(t*5,i+30)-.5)*.5});fp.intensity=22+14*noise(t*10,2);
let shx=0,F='happy',cx=0,cy=3,cz=10,lx=0,ly=3,lz=0,fov=50,foc=[0,0];
const run=(z0,v,am)=>{const p=u*15;C.root.position.set(Math.sin(u*2)*.2,Math.abs(Math.cos(p))*.38,z0+v*u);runPose(C,p,am);C.b.rotation.set(.16,Math.sin(p)*.1,Math.sin(p)*.06);C.h.rotation.set(-.12,0,-Math.sin(p)*.08);runDust(u,0,z0,v);return p};
const armsUp=(w=0)=>C.arm.forEach((a,i)=>{const s=i?1:-1;a.rotation.set(-2.95,0,s*(.02)+w);a.e.rotation.set(-.12,0,0)});
if(n==0){const p=run(-19,8.5,1);armsUp();egg.visible=true;const r=C.root.position;egg.position.set(r.x-Math.sin(p)*.12,r.y+6.45+Math.abs(Math.sin(p))*.15,r.z+.3);egg.rotation.set(0,Math.sin(p)*.2,Math.sin(p)*.12);
 // tall figure: spread arms round the head
 C.arm.forEach((a,i)=>a.rotation.z=(i?-1:1)*-.18);cz=r.z+lerp(10.5,8.6,q);cy=1.9;lx=r.x*.6;ly=4.05;lz=r.z;fov=56;shx=.07}
if(n==1){F='hungry';nest.visible=egg.visible=true;nest.position.set(1.25,0,.4);const d=back((u)/.3);egg.position.set(1.25,1.35+(1-d)*1.2,.4);egg.rotation.z=Math.sin(u*2)*.03;C.root.position.set(-1.05,0,-.5);C.root.rotation.y=.5;const rb=Math.sin(u*17)*.17;
 C.arm.forEach((a,i)=>{const s=i?1:-1;a.rotation.set(-.75+s*rb*.7,0,-s*.42);a.e.rotation.set(-.9,0,-s*.55)});C.b.rotation.set(.1+Math.sin(u*8.5)*.04,0,Math.sin(u*4)*.05);C.b.position.y=1.5+Math.abs(Math.sin(u*8.5))*.07;C.h.rotation.set(.12,.25,Math.sin(u*4)*.1);cx=lerp(1.2,.5,sm(q));cz=lerp(11.2,9.4,sm(q));cy=3.2;lx=.1;ly=2.75;lz=0}
if(n==2){F=u>1.1?'hm':'happy';nest.visible=egg.visible=true;nest.position.set(0,0,0);const sk=u<.35?0:(Math.sin(u*7)>-.1?1:.15)*cl(u/1.4,.3,1);egg.position.set(Math.sin(u*46)*.05*sk,1.32+Math.abs(Math.sin(u*23))*.1*sk,0);egg.rotation.z=Math.sin(u*46)*.09*sk;drawEgg(u<.6?0:Math.round(cl((u-.6)/1.5)*17)/17);C.root.position.set(0,-1.5,-2.7);C.h.rotation.set(.12,0,u>1.1?sm((u-1.1)/.25)*.28:0);C.b.rotation.x=.1;C.arm.forEach((a,i)=>{a.rotation.set(-.5,0,(i?1:-1)*.5);a.e.rotation.x=-.8});cz=lerp(8.6,6.6,q);cy=2.6;ly=2.35;shx=.02*sk}
else if(n<2)drawEgg(0);else if(n<10)drawEgg(1);
if(n==3){F='shock';nest.visible=sT.visible=sB.visible=D.root.visible=true;nest.position.set(0,0,0);sB.position.set(0,1.32,0);const j=back(u/.35);D.root.scale.setScalar(.72*lerp(.5,1,j));D.root.position.set(0,lerp(.2,1.0,j)+Math.max(0,Math.sin(cl(u/.55)*3.14))*.9+(u>.9?Math.abs(Math.sin(u*9))*.12:0),0);D.h.rotation.y=u>.75?Math.sin((u-.75)*5)*.45:0;D.h.rotation.z=u>1.3?.2:0;D.arm.forEach((a,i)=>a.rotation.x=-.9+Math.sin(u*22+i*3)*.4);D.j.rotation.x=.16+.16*Math.abs(Math.sin(u*9));
 // hatched shell flies up, off to the side
 sT.position.set(u*3.2,1.3+u*8-u*u*7.5,.6*u);sT.rotation.set(u*4,u*3,-u*7);if(sT.position.y<.5)sT.visible=false;
 chips.forEach((c,i)=>{const a=hsh(i,1)*6.28,v=2+hsh(i,2)*4;const y=2+(4+hsh(i,7)*5)*u-9*u*u;c.visible=y>.05;c.position.set(Math.cos(a)*v*u,y,Math.sin(a)*v*u*.8+.5);c.rotation.set(u*9+i,u*7,i)});
 C.root.position.set(0,-1.5+Math.max(0,Math.sin(cl(u/.4)*3.14))*.6,-2.7);C.b.rotation.x=-.12;C.arm.forEach((a,i)=>{a.rotation.set(-.3,0,(i?1:-1)*(2.1+Math.sin(u*30)*.05));a.e.rotation.x=0});cz=lerp(7.2,7.8,back(u/.3));cy=2.8;ly=2.85;shx=.16*Math.exp(-u*5)}
const onHead=(squash)=>{D.root.visible=true;D.root.scale.setScalar(.6);const v=new T.Vector3(0,2.0,.05);C.root.updateMatrixWorld(true);C.h.localToWorld(v);D.root.position.copy(v);D.root.rotation.copy(C.root.rotation);D.root.rotation.z=C.b.rotation.z+C.h.rotation.z};
if(n==4){const L=.62;F=u<L+.75?'shock':'soft';C.root.position.set(0,0,-1);const w=u>L?Math.sin((u-L)*24)*Math.exp(-(u-L)*6):0;C.b.position.y=1.5-(u>L?.35*Math.exp(-(u-L)*7):0);C.h.rotation.set(-.05,0,w*.18);C.arm.forEach((a,i)=>{a.rotation.set(-.2,0,(i?1:-1)*lerp(1.4,.3,sm((u-L-.6)/.3)));a.e.rotation.x=-.4});onHead();if(u<L){const k=u/L,e=D.root.position.clone();D.root.position.set(lerp(2.4,e.x,k),lerp(0,e.y,k)+Math.sin(k*3.14)*2.2,lerp(3.2,e.z,k));D.root.rotation.set(-k*6.28,0,0)}else{D.j.rotation.x=.1+.25*Math.abs(Math.sin(u*11));D.arm.forEach((a,i)=>a.rotation.set(-.6,0,(i?1:-1)*(.8+Math.sin(u*20)*.5)))}
 cz=lerp(9.2,7.7,sm(q));cy=4.4;ly=4.65;lz=-1;shx=u>L?.1*Math.exp(-(u-L)*7):0}
if(n==5){const st=[.35,.85,1.35];F=u<1.1?'soft':u<1.55?'hm':'panic';C.root.position.set(0,0,1);let k=0;for(const s of st)if(u>s)k+=Math.exp(-(u-s)*9);const j=k*.18;C.root.position.y=j;onHead();D.h.rotation.x=u>1.2?-.5*sm((u-1.2)/.3):0;C.h.rotation.x=0;M.root.visible=true;const mz=u<.35?-20:u<.85?lerp(-20,-15.5,sm((u-.35)/.4)):u<1.35?lerp(-15.5,-11,sm((u-.85)/.4)):lerp(-11,-7.5,sm((u-1.35)/.4));M.root.position.set(2.0,k*.1,mz);M.root.rotation.y=-.18;runPose(M,u*6.28,u<1.75?.4:0);const lo=sm((u-1.5)/.6);M.b.rotation.x=.18*lo;M.h.rotation.x=.28*lo;M.j.rotation.x=.1+(u>1.75?.45*sm((u-1.75)/.15):0);
 cz=lerp(12.2,11.6,q);cy=2.6;ly=5.1;lz=0;fov=58;shx=.12*k+(u>1.75?.09:0);C.arm.forEach((a,i)=>{const p=sm((u-1.55)/.2);a.rotation.set(0,0,(i?1:-1)*lerp(.15,1.9,p));a.e.rotation.x=-.3})}
if(n==6){F='panic';const p=run(-17,9,1.15);C.arm.forEach((a,i)=>{a.rotation.set(-2.7+Math.sin(p+i*3)*.35,0,(i?1:-1)*.75);a.e.rotation.x=-.3});C.root.position.z=-17+9*u;onHead();D.root.position.y+=Math.abs(Math.sin(p))*.25;D.j.rotation.x=.35;D.arm.forEach((a,i)=>a.rotation.set(-2.4+Math.sin(u*25)*.4,0,0));M.root.visible=true;M.root.position.set(1.9+Math.sin(u*3)*.4,Math.abs(Math.sin(u*7.5))*.5,C.root.position.z-9.2+Math.sin(u*2.2)*1.2);runPose(M,u*7.5,.8);M.b.rotation.x=.3;M.h.rotation.x=.1;M.b.rotation.z=Math.sin(u*7.5)*.05;M.j.rotation.x=.15+.45*Math.abs(Math.sin(u*5));const r=C.root.position;cz=r.z+lerp(11.2,9.6,q);cy=2.1;lx=r.x*.5;ly=5.0;lz=r.z;fov=60;shx=.13}

const windmill=(k)=>{C.arm.forEach((a,i)=>{a.rotation.set(k*(i?1:-1),0,(i?1:-1)*1.5);a.e.rotation.x=0})};
const momBehind=(z,x=2.1)=>{M.root.visible=true;M.root.position.set(x,0,z);M.root.rotation.y=-.18};
if(n==7){F='panic';const a=cl(u/.45);C.root.position.set(0,0,lerp(-6,0,1-(1-a)*(1-a)));if(u<.45)runPose(C,u*20,1);const te=u<1.5?Math.sin(u*9)*.16+.2:.02;C.b.rotation.x=u<.45?-.3:te;C.b.rotation.z=u>.45&&u<1.5?Math.sin(u*7)*.12:0;if(u>.45&&u<1.5)windmill(u*16);else C.arm.forEach((x,i)=>{x.rotation.set(-.3,0,(i?1:-1)*(1.7+Math.sin(u*28)*.06));x.e.rotation.x=-.3});onHead();D.j.rotation.x=.3;
 chips.forEach((c,i)=>{const v=u-.4-hsh(i,1)*.7;c.visible=v>0;c.position.set((hsh(i,2)-.5)*3,.1-9*v*v,1.5+v*1.2);c.rotation.set(v*8,i,v*5)});
 const m=sm((u-1.35)/.45);momBehind(lerp(-26,-6.6,m));runPose(M,u*11,m<1?.7:0);const ro=sm((u-2)/.2);M.b.rotation.x=.12+.1*ro;M.h.rotation.x=.16;M.j.rotation.x=.1+.5*ro;
 cz=lerp(12.5,10.6,sm(q));cy=u<1.4?lerp(6.6,4.2,sm(u/1.4)):4.2;ly=u<1.4?2.9:lerp(2.9,4.9,sm((u-1.35)/.5));fov=60;lz=0;shx=.03+(u>2?.12:0);dark=sm((u-3.05)/.4)*.55}
if(n==10){F='panic';C.b.rotation.x=.03;C.arm.forEach((x,i)=>{x.rotation.set(-2.2,0,(i?-1:1)*.35+Math.sin(u*30)*.03);x.e.rotation.x=-.9});onHead();D.h.rotation.x=-.3;momBehind(-6.4);const lo=sm(u/1.7);M.b.rotation.x=lerp(.2,.5,lo);M.h.rotation.x=.1;M.j.rotation.x=.6;cz=lerp(10.6,9.3,q);cy=4.2;ly=4.8;fov=60;shx=.09}
const CR=(x)=>{const p=C.root.position;p.x=x};
if(n==11){const lk=u>.45&&u<1.35;F=u<.45?'panic':lk?'shock':'hm';CR(-1.7);C.root.rotation.y=lk?.25:.1;const w=lk?sm((u-.45)/.15):0;C.h.rotation.z=lk?.22*w:0;C.h.rotation.y=u<.45?-.2:.15;C.b.rotation.z=.1*w;C.arm.forEach((x,i)=>x.rotation.z=(i?1:-1)*(.2+.5*w));M.root.visible=true;M.root.position.set(9.0,-2.5,-1.6);M.root.rotation.y=-1.25;M.b.rotation.x=.75;M.h.rotation.x=-.62;M.j.rotation.x=lk||u<.45?.38:.06;
 if(lk){M.root.updateMatrixWorld(true);const m0=M.j.localToWorld(new T.Vector3(0,.12,.9));const yy=lerp(3.2,5.1,cl((u-.5)/.75));const m1=new T.Vector3(-.75,yy,.75);const e=m0.clone().lerp(m1,cl((u-.45)/.1)*cl((1.35-u)/.1));tongue.visible=true;tongue.position.copy(m0).lerp(e,.5);tongue.scale.set(1.1,1,Math.max(.1,m0.distanceTo(e)));tongue.lookAt(e)}
 onHead();cx=0;cz=11.2;cy=4.3;lx=.05;ly=4.4;lz=0;fov=52;shx=lk?.05:.01}
if(n==12){F=u<1.9?'hm':'shock';CR(-2.0);C.root.position.z=-2.2;C.root.rotation.y=.25;C.h.rotation.x=.12;C.arm.forEach((x,i)=>x.rotation.z=(i?1:-1)*(u<1.9?.15:1.6));onHead();M.root.visible=true;M.root.position.set(4.0,0,-9);M.root.rotation.y=-.35;M.b.rotation.x=.3;M.h.rotation.x=.2;
 const L=[[E2,-2.1,.35],[E3,.15,.85],[EX,2.4,1.45]];let k=0;L.forEach(([e,x,tt])=>{const f=u-tt;e.draw(0);if(f>-.3){e.egg.visible=true;const h=f<0?-f/.3*9:Math.abs(Math.sin(f*9))*.5*Math.exp(-f*6);const sq=f>0?.18*Math.exp(-f*9):0;e.egg.scale.set(1+sq,1-sq,1+sq);e.egg.position.set(x,1.25+h,1.3)}if(f>0)k+=Math.exp(-f*9)});shx=.13*k;cz=lerp(13.2,12.2,q);cy=3.6;ly=3.5;fov=56;lx=.1}
if(n==13){F=u<.9?'hm':'panic';CR(-1.5);const wv=u>.9;C.arm.forEach((x,i)=>{x.rotation.set(wv?-.3:0,0,(i?1:-1)*(wv?1.9+Math.sin(u*22)*.4:.2));x.e.rotation.x=0});C.h.rotation.y=u<.9?.5:0;onHead();M.root.visible=true;M.root.position.set(3.2,Math.abs(Math.sin(u*7))*.25,-7-u*7);M.root.rotation.y=Math.PI-.15;runPose(M,u*7,.7);M.b.rotation.z=Math.sin(u*7)*.07;M.tail.forEach((g,i)=>g.rotation.y=Math.sin(u*8-i*.6)*.3);cz=lerp(10.2,9.6,q);cy=3.6;ly=4.1;fov=58;lx=.5;shx=.02}
const hatch=(e,b,x,z,tt,sc=.62)=>{const f=u-tt;const k=Math.round(cl((f+.75)/.7)*17)/17;if(f<0){e.draw(k);e.egg.visible=true;const s=f>-.8?1:0;e.egg.position.set(x+Math.sin(u*50)*.05*s,1.25,z);e.egg.rotation.z=Math.sin(u*50)*.09*s}else{e.draw(1);e.sB.visible=true;e.sB.position.set(x,1.25,z);e.sT.visible=f<.8;const d=x<0?-1:1;e.sT.position.set(x+d*f*2.5,1.25+f*8-f*f*8,z-f*2);e.sT.rotation.set(f*4,f*3,-d*f*7);const j=back(f/.35);b.root.visible=true;b.root.scale.setScalar(sc*lerp(.5,1,j));b.root.position.set(x,lerp(.1,.95,j)+Math.max(0,Math.sin(cl(f/.5)*3.14))*.8+(f>.6?Math.abs(Math.sin(u*9+x))*.12:0),z);b.h.rotation.y=Math.sin(u*4+x)*.35;b.j.rotation.x=.16+.16*Math.abs(Math.sin(u*9+x));b.arm.forEach((a,i)=>a.rotation.x=-.9+Math.sin(u*22+i*3)*.4);
 if(f<1)chips.forEach((c,i)=>{const a=hsh(i,1)*6.28,v=2+hsh(i,2)*3,y=2+(3+hsh(i,7)*5)*f-9*f*f;c.visible=y>.05;c.position.set(x+Math.cos(a)*v*f,y,z+Math.sin(a)*v*f*.8+.4);c.rotation.set(f*9+i,f*7,i)})}};
if(n==14){F=u<.9?'shock':u<2.7?'soft':'hm';C.root.position.set(0,0,-2.4);C.arm.forEach((x,i)=>{x.rotation.z=(i?1:-1)*(u<2.7?1.3:.3)});C.h.rotation.set(.1,u>2.7?.3:0,0);onHead();hatch(E2,D2,-2.1,1.3,.9);hatch(E3,D3,.15,1.3,1.8);EX.draw(0);EX.egg.visible=true;EX.egg.position.set(2.4,1.25,1.3);cz=lerp(11.6,10.4,q);cy=3.9;ly=3.2;fov=56;shx=.12*(Math.exp(-Math.abs(u-.9)*8)+Math.exp(-Math.abs(u-1.8)*8))}
if(n==15||n==16){const o=n==16,k=o?1:sm(u/1);hemi.intensity=lerp(1.5,.5,k);sun.intensity=lerp(3.4,.7,k);R.toneMappingExposure=lerp(1.12,.8,k);dark=.28*k;F='panic';C.root.position.set(-1.7,0,-3.6);C.root.rotation.y=.3;C.b.rotation.z=.1;C.arm.forEach((x,i)=>{x.rotation.set(-1.3,0,(i?-1:1)*.45);x.e.rotation.x=-1+Math.sin(u*40)*.05});onHead();D.root.position.x+=Math.sin(u*45)*.03;[[D2,-3.0],[D3,-.6]].forEach(([b,x],i)=>{b.root.visible=true;b.root.scale.setScalar(.6);b.root.position.set(x+Math.sin(u*45+i)*.03,.05,-1.9);b.root.rotation.y=.35});
 const f=o?u-.55:-1;xl.position.set(.9,1.8,2.2);xl.intensity=(o?60:18)*(.6+.4*Math.sin(u*(o?14:7)));EX.draw(o?1:Math.round(cl((u-.4)/1.6)*17)/17);
 if(f<0){EX.egg.visible=true;const s=o?1:cl(u/2,.2,.8);EX.egg.scale.setScalar(1.15);EX.egg.position.set(.9+Math.sin(u*55)*.06*s,1.45,1);EX.egg.rotation.z=Math.sin(u*55)*.08*s}else{EX.sB.visible=true;EX.sB.scale.setScalar(1.15);EX.sB.position.set(.9,1.45,1);EX.sT.visible=true;EX.sT.scale.setScalar(1.15);const op=back(f/.5);EX.sT.position.set(.9,1.45+.75*op,.85);EX.sT.rotation.x=-.3*op;const bl=(f>1.0&&f<1.1)?.1:1;xe.forEach((m,i)=>{m.visible=f>.35;m.position.set(.9+(i?.34:-.34),1.98,1.75);m.scale.set(1,bl*back((f-.35)/.2),1)});
 dust.forEach((s,i)=>{const L=1.3,p=(f/L+i/44)%1;if(f<p*L)return;s.visible=true;s.position.set(.9+(hsh(i,1)-.5)*3*(p+.3),1.6+p*2.2,.6-hsh(i,3));const z=.8+p*2;s.scale.set(z,z,1);s.material.color.set(0x7a2540);s.material.opacity=.35*(1-p)})}
 cx=lerp(.2,.7,o?1:q);cz=o?lerp(8.2,6.6,sm(q)):lerp(10,8.2,sm(q));cy=2.9;lx=o?.6:lerp(.1,.6,q);ly=o?2.6:2.9;lz=0;fov=54;shx=o?(f<0?.06:.14*Math.exp(-f*4)+.015):.02}
C.f.material.map=faces[F];const ev=c=>{const e=(window.ENV||{})[c];return e?e[Math.min(e.length-1,Math.round(t*30))]:-1};
{const e=ev('B');C.m.material.map=e>=0&&(F=='hm'||F=='shock'||F=='hungry')?mouths.talk:mouths[F];C.m.scale.set(e>=0?1.08-.2*e:1,e>=0?.22+.95*e:1,1);if(e>=0){C.h.rotation.x-=.07*e;C.h.position.y=2+.05*e}else C.h.position.y=2}
for(const[c,o,a]of[['P',D,.62],['O',D2,.62],['K',D3,.62],['M',M,.42]]){const e=ev(c);if(e>=0){o.j.rotation.x=.03+a*e;o.h.rotation.x-=.12*e}}
{const e=ev('X');if(e>=0){EX.sT.rotation.x=-.3-.3*e;EX.sT.position.y+=.35*e;xe.forEach(m=>m.scale.multiplyScalar(1+.35*e));xl.intensity*=1+1.5*e}}
sun.target.position.set(lx,0,C.root.position.z-(n>4&&n<11?3:0));sun.position.copy(sun.target.position).add(new T.Vector3(11,20,12));sun.target.updateMatrixWorld();
cam.fov=fov;cam.updateProjectionMatrix();cam.position.set(cx+N(t,1)*shx*2,cy+N(t,2)*shx*2,cz);cam.lookAt(lx+N(t,3)*shx,ly+N(t,4)*shx,lz);cam.rotateZ(N(t,5)*shx*.12);
R.render(S,cam);o2.drawImage(R.domElement,0,0);
const v=o2.createRadialGradient(W/2,H/2,700,W/2,H/2,1250);v.addColorStop(0,'rgba(30,10,30,0)');v.addColorStop(1,'rgba(30,10,30,.38)');o2.fillStyle=v;o2.fillRect(0,0,W,H);
if(dark){o2.fillStyle=`rgba(12,4,20,${dark})`;o2.fillRect(0,0,W,H)}
const Y=1440,wh='#fff',cy2='#7ff0dc',rd='#ff5a4a';const seq=(l)=>{for(let i=l.length-1;i>=0;i--)if(u>=l[i][0]){if(l[i][1])cap(l[i][1],u-l[i][0]+.02,t,Y,l[i][2],l[i][3]);return}};
({0:()=>seq([[0,'BREAKFAST!'],[1.02,'GIANT BREAKFAST!']]),1:()=>seq([[.2,'YUM, YUM!'],[1.25,'BIGGEST EGG EVER!']]),2:()=>seq([[.6,'CRACK!',wh],[1.35,'HUH?!']]),3:()=>seq([[0,'POP!','#ff9a3c',230],[.95,'PIP?',cy2]]),4:()=>seq([[.62,'MAMA!',cy2,200],[1.4,'AWWW...']]),5:()=>seq([[.35,'BOOM!',wh,150],[.9,'UH OH.'],[1.35,'BOOM!!!',wh,215],[1.75,'REAL MAMA!',rd]]),6:()=>seq([[.05,'RUN! RUN! RUN!']]),
7:()=>seq([[.38,'WHOA WHOA WHOA!',wh],[1.3,''],[1.95,"WE'RE TRAPPED!",rd],[2.82,'WHAT NOW?',cy2,200]]),
10:()=>seq([[.05,"DON'T EAT ME!"]]),11:()=>seq([[.45,'SLUUURP!','#ff9ab0',200],[1.5,'YOU LICKED ME?']]),12:()=>seq([[.08,'ONE.',cy2],[.75,'TWO.',cy2,190],[1.38,'THREE.','#c58bff',210],[2.0,'OH NO...']]),13:()=>seq([[.05,'BABYSIT. BYE!',cy2],[1.1,'WAIT! COME BACK!']]),14:()=>seq([[.9,'PIP!','#ff9f45',200],[1.8,'PIP PIP!','#ff8fc0',200],[2.52,'AND THIS ONE?']]),15:()=>seq([[.35,"THAT'S NOT..."],[1.35,'...A DINO.',rd]]),16:()=>seq([[.55,''],[1.05,'WHAT IS THAT?!'],[2.25,'MAMA.',rd,230]])}[n]||(()=>{}))();
o2.save();o2.font='52px Cap';o2.textAlign='center';o2.textBaseline='middle';const lb='BONK & PIP  •  EP. '+EP,lw=o2.measureText(lb).width+60;o2.fillStyle='rgba(26,15,20,.72)';o2.beginPath();o2.roundRect(W/2-lw/2,206,lw,84,42);o2.fill();o2.fillStyle='#fff';o2.fillText(lb,W/2,250);o2.restore();
const hit=n==3?u:n==16&&u>=.55?u-.55:9;if(hit<.1){o2.fillStyle=`rgba(255,255,255,${.8*(1-hit/.1)})`;o2.fillRect(0,0,W,H)}
return true};
window.shot=(t,q=.92)=>{window.draw(t);return out.toDataURL('image/jpeg',q)};
