import * as L from '../lib.js';
const {T,S,box,grp,mat}=L;
/** canyon + big flat rock wall to throw shadows on (front face z=-6) */
export function valley(){const w={};const c=L.canyon();w.props=c.props;w.fire=L.campfire();w.fire.fire.position.set(-4.6,0,-2.5);
w.wall=grp(S);const col=[0xd08a58,0xc67c4c,0xdb9a66,0xbf7347];for(let i=0;i<11;i++)box(17+(i%3)*.5,1.5,3,col[i%4],((i*37)%5-2)*.12,.6+i*1.42,-7.5,.05,w.wall);
w.bonk=L.caveman();w.pip=L.dino(false);w.pip.root.scale.setScalar(.6);
return w}
/** make a character a flat silhouette. Returns wrapper: pose `o` as usual, move/scale the wrapper. */
export function silhouette(o,color=0x2a1426){const g=grp(S,0,0,-5.9);S.remove(o.root);g.add(o.root);const m=new T.MeshBasicMaterial({color,fog:false,toneMapped:false});o.root.traverse(x=>{if(x.isMesh){x.material=m;x.castShadow=x.receiveShadow=false}});if(o.f){for(const p of[o.f,o.m]){p.visible=false;p.material=new T.MeshBasicMaterial()}}g.scale.set(1,1,.02);o.wrap=g;return g}
