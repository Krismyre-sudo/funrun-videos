import numpy as np, cv2, math, random, subprocess, sys, os, wave
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,60;CX,CY=540,1010;AA=cv2.LINE_AA;R=44100
FP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'NunitoFR.ttf');_c={}
def hsv(h,s=.75,v=1.):
    q=cv2.cvtColor(np.uint8([[[int(h%1*179),int(s*255),int(v*255)]]]),cv2.COLOR_HSV2BGR)[0,0];return tuple(int(x) for x in q)
def text(f,s,x,y,sz,col=(255,255,255),a=1.):
    k=(s,sz,col)
    if k not in _c:
        ft=ImageFont.truetype(FP,sz);b=ft.getbbox(s,stroke_width=6);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));d=ImageDraw.Draw(im);d.text((4-b[0],4-b[1]),s,font=ft,fill=255,stroke_width=6,stroke_fill=0)
        m=np.array(im);im2=Image.new('L',im.size);ImageDraw.Draw(im2).text((4-b[0],4-b[1]),s,font=ft,fill=255,stroke_width=6,stroke_fill=255);_c[k]=(m,np.array(im2))
    m,o=_c[k];h,w=m.shape;x0,y0=int(x-w/2),int(y-h/2);X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0:return
    r=f[Y0:Y1,X0:X1].astype(np.float32);mm=m[Y0-y0:Y1-y0,X0-x0:X1-x0,None]/255.*a;oo=o[Y0-y0:Y1-y0,X0-x0:X1-x0,None]/255.*a
    f[Y0:Y1,X0:X1]=(r*(1-oo)+np.array(col,np.float32)*mm).clip(0,255)
def circ(f,x,y,r,c,t=-1):cv2.circle(f,(int(x*16),int(y*16)),max(1,int(r*16)),c,t,AA,4)
def bg(c):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);d=np.hypot(xx-CX,yy-CY)/1150;return (np.array(c,np.float32)*np.clip(1.25-d,.25,1.2)[...,None]).clip(0,255).astype(np.uint8)
PEN=[0,2,4,7,9]
def note(n):return 261.63*2**((PEN[n%5]+12*(n//5))/12)
def pluck(fr,d=.5,soft=1):
    t=np.arange(int(d*R))/R;return (np.sin(2*np.pi*fr*t)+.4*np.sin(4*np.pi*fr*t)*np.exp(-6*t)+.15*np.sin(6*np.pi*fr*t)*np.exp(-12*t))*np.exp(-t*7/soft)*np.minimum(1,t/.003)
def boom(d=.9):
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*(50*t+60*(1-np.exp(-t*9))/9))*np.exp(-t*4)+.35*np.random.default_rng(0).standard_normal(len(t))*np.exp(-t*16)
def audio(name,ev,T):
    y=np.zeros(int((T+2)*R));ca={}
    for t,k,n,g in ev:
        if (k,n) not in ca:ca[(k,n)]=pluck(note(n)) if k=='n' else (boom() if k=='b' else pluck(note(n),1.6,4))
        x=ca[(k,n)];i=int(t*R)
        if i<len(y)-len(x):y[i:i+len(x)]+=g*x
    y=y[:int(T*R)];y[-int(.4*R):]*=np.linspace(1,0,int(.4*R));y=np.tanh(y*.8);y*=.85/np.abs(y).max()
    w=wave.open(name+'.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((y*32767).astype('<i2').tobytes());w.close()
# ---- 1: one ball becomes 1024
class Split:
    T=25;SUB=4
    def __init__(s):
        r=np.random.default_rng(5);s.r=r;s.p=np.array([[90.,-200.]]);s.v=np.array([[430.,0.]]);s.g=np.zeros(1,int);s.cd=np.array([.7]);s.h=np.array([.52]);s.ev=[];s.RR=470;s.brk=None;s.bg=bg((46,22,18));s.tr=np.zeros((H,W,3),np.uint8);s.last=-1;s.pul=0;s.t=0;s.bm=False
    def rad(s):return np.maximum(9,34*.87**s.g)
    def step(s):
        dt=1/FPS/s.SUB
        for _ in range(s.SUB):
            s.t+=dt;s.v[:,1]+=1500*dt;s.p+=s.v*dt;s.cd-=dt;rd=s.rad();d=np.hypot(*s.p.T)
            if s.brk is None:
                hit=np.where((d+rd>s.RR)&((s.p*s.v).sum(1)>0))[0]
                if len(hit):
                    n=s.p[hit]/d[hit,None];vn=(s.v[hit]*n).sum(1);s.v[hit]-=2*vn[:,None]*n;s.p[hit]=n*(s.RR-rd[hit])[:,None]
                    sp=np.hypot(*s.v[hit].T);want=np.clip(sp,900,1500);s.v[hit]*=(want/sp)[:,None]
                    for q in hit[:3]:
                        if s.t-s.last>.028:s.ev.append((s.t,'n',min(19,3+s.g[q]+int(s.r.integers(0,4))),.5/(1+len(s.p)/60)**.35));s.last=s.t
                    sq=hit[s.cd[hit]<=0];room=1024-len(s.p);sq=sq[:max(0,room)]
                    if len(sq):
                        s.g[sq]+=1;s.cd[sq]=s.r.uniform(1.15,1.75,len(sq));a=s.r.uniform(.25,.8,len(sq))*s.r.choice([-1,1],len(sq));c,si=np.cos(a),np.sin(a);v=s.v[sq];nv=np.stack([v[:,0]*c-v[:,1]*si,v[:,0]*si+v[:,1]*c],1)
                        bad=(nv*s.p[sq]).sum(1)>0;nv[bad]=v[bad]*.93
                        s.h[sq]+=.045;s.p=np.vstack([s.p,s.p[sq]]);s.v=np.vstack([s.v,nv]);s.g=np.r_[s.g,s.g[sq]];s.cd=np.r_[s.cd,s.r.uniform(1.15,1.75,len(sq))];s.h=np.r_[s.h,s.h[sq]+s.r.uniform(-.05,.09,len(sq))];s.pul=1
                    if len(s.p)>=1024 and s.brk is None:s.brk=s.t+1.3
            elif s.t<s.brk and not s.bm:
                hit=np.where((d+rd>s.RR)&((s.p*s.v).sum(1)>0))[0];n=s.p[hit]/d[hit,None];vn=(s.v[hit]*n).sum(1);s.v[hit]-=2*vn[:,None]*n;s.p[hit]=n*(s.RR-rd[hit])[:,None]
                if len(hit) and s.t-s.last>.03:s.ev.append((s.t,'n',int(s.r.integers(8,19)),.13));s.last=s.t
            elif not s.bm:
                s.bm=True
                s.ev.append((s.t,'b',0,1.4));[s.ev.append((s.t+.07*q,'l',5+2*q,.35)) for q in range(5)]
                n=s.p/np.maximum(d,1)[:,None];s.v=n*s.r.uniform(500,1500,(len(s.p),1))+[0,-500];s.bt=s.t
            else:pass
    def draw(s):
        f=s.bg.copy();s.tr=cv2.subtract(cv2.convertScaleAbs(s.tr,alpha=.84),(3,3,3,0));rd=s.rad();o=s.p+[CX,CY]
        for (x,y),r,h in zip(o,rd,s.h):
            if -40<x<W+40 and -40<y<H+40:circ(s.tr,x,y,r,hsv(h,.72,1))
        f=cv2.add(f,s.tr);boomed=s.bm
        if not boomed:
            s.pul*=.88;circ(f,CX,CY,s.RR+7,tuple(int(c) for c in np.array((235,215,200))*(.75+.25*s.pul)),9)
        else:
            q=s.t-s.bt
            for k in range(60):
                a=k*math.tau/60;d=s.RR+900*q;x,y=CX+d*math.cos(a),CY+d*math.sin(a)+500*q*q;cv2.line(f,(int(x),int(y)),(int(x+34*math.cos(a+1.57+q*6)),int(y+34*math.sin(a+1.57+q*6))),(235,215,200),8,AA)
        if len(o)<200:
            for (x,y),r in zip(o,rd):circ(f,x-r*.3,y-r*.35,r*.22,(255,255,255))
        text(f,'EVERY BOUNCE',CX,215,92);text(f,'MAKES ONE MORE',CX,315,92)
        text(f,f'{len(s.p):,}',CX,1650,int(150),(90,225,255));return f
# ---- 2: four colours, five lives
COL=[((90,80,255),'RED'),((255,170,60),'BLUE'),((90,215,90),'GREEN'),((50,205,255),'YELLOW')]
class Last:
    T=27;SUB=6
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.RR=470;s.b=[]
        for i in range(4):
            a=i*math.tau/4+.6;v=r.uniform(0,math.tau);s.b.append(dict(p=[240*math.cos(a),240*math.sin(a)],v=[760*math.cos(v),760*math.sin(v)],l=5,im=0,fl=0,i=i,al=True))
        s.a=r.uniform(0,6);s.ev=[];s.pt=[];s.win=None;s.sh=0;s.sim=sim
        if not sim:s.bg=bg((52,28,30));s.tr=np.zeros((H,W,3),np.uint8)
    SP=math.radians(74);rad=54
    def step(s):
        dt=1/FPS/s.SUB
        for _ in range(s.SUB):
            s.t+=dt
            if s.t<1.0:continue
            s.a+=dt*(1.5+.05*s.t);L=[b for b in s.b if b['al']];spd=780+13*s.t
            for b in L:
                b['im']-=dt;b['fl']-=dt;p,v=b['p'],b['v'];p[0]+=v[0]*dt;p[1]+=v[1]*dt;d=math.hypot(*p)
                if d+s.rad>s.RR and p[0]*v[0]+p[1]*v[1]>0:
                    n=(p[0]/d,p[1]/d);vn=v[0]*n[0]+v[1]*n[1];v[0]-=2*vn*n[0];v[1]-=2*vn*n[1];b['p']=[n[0]*(s.RR-s.rad),n[1]*(s.RR-s.rad)]
                    j=s.rn.uniform(-.22,.22);c,q=math.cos(j),math.sin(j);b['v']=[v[0]*c-v[1]*q,v[0]*q+v[1]*c];da=(math.atan2(p[1],p[0])-s.a)%math.tau
                    if da<s.SP and b['im']<=0 and s.win is None:
                        b['l']-=1;b['im']=.5;b['fl']=.35;s.sh=1;s.ev.append((s.t,'b',0,.55));s.ev.append((s.t,'n',2+b['l'],.5));s.burst(b,14 if b['l'] else 70)
                        if b['l']<=0:
                            b['al']=False;s.ev.append((s.t,'b',0,1.1));A=[q for q in s.b if q['al']]
                            if len(A)==1:s.win=A[0]['i'];s.wt=s.t;[s.ev.append((s.t+.25+.11*q,'l',5+2*q,.5)) for q in range(6)]
                    else:s.ev.append((s.t,'n',6+b['i']*2,.28))
            for x in range(len(L)):
                for y in range(x):
                    A,B=L[x],L[y]
                    if not(A['al'] and B['al']):continue
                    dx,dy=B['p'][0]-A['p'][0],B['p'][1]-A['p'][1];d=math.hypot(dx,dy)
                    if 0<d<2*s.rad:
                        n=(dx/d,dy/d);k=(A['v'][0]-B['v'][0])*n[0]+(A['v'][1]-B['v'][1])*n[1];o=(2*s.rad-d)/2
                        A['p'][0]-=n[0]*o;A['p'][1]-=n[1]*o;B['p'][0]+=n[0]*o;B['p'][1]+=n[1]*o
                        if k>0:
                            A['v'][0]-=k*n[0];A['v'][1]-=k*n[1];B['v'][0]+=k*n[0];B['v'][1]+=k*n[1];s.ev.append((s.t,'n',12+s.rn.randrange(4),.22))
            for b in L:
                q=math.hypot(*b['v']) or 1;b['v']=[b['v'][0]*spd/q,b['v'][1]*spd/q]
    def burst(s,b,n):
        if s.sim:return
        for _ in range(n):
            a=s.fx.uniform(0,math.tau);k=s.fx.uniform(150,900);s.pt.append([b['p'][0]+CX,b['p'][1]+CY,k*math.cos(a),k*math.sin(a),s.fx.uniform(.4,1),COL[b['i']][0],s.fx.uniform(5,14)])
    def draw(s):
        f=s.bg.copy();s.tr=cv2.subtract(cv2.convertScaleAbs(s.tr,alpha=.86),(3,3,3,0));s.sh*=.85;ox=int(10*s.sh*math.sin(s.t*90))
        for b in s.b:
            if b['al']:circ(s.tr,b['p'][0]+CX,b['p'][1]+CY,s.rad*.8,tuple(int(c*.5) for c in COL[b['i']][0]))
        f=cv2.add(f,s.tr);circ(f,CX,CY,s.RR+9,(215,200,195),12)
        a=math.degrees(s.a);cv2.ellipse(f,(CX,CY),(s.RR+9,)*2,0,a,a+math.degrees(s.SP),(70,60,255),26,AA)
        for k in range(9):
            q=s.a+s.SP*(k+.5)/9;w=.05;P=[(CX+(s.RR-2)*math.cos(q-w),CY+(s.RR-2)*math.sin(q-w)),(CX+(s.RR-34)*math.cos(q),CY+(s.RR-34)*math.sin(q)),(CX+(s.RR-2)*math.cos(q+w),CY+(s.RR-2)*math.sin(q+w))];cv2.fillPoly(f,[np.int32(P)],(70,60,255),AA)
        for b in s.b:
            if b['al']:
                x,y=b['p'][0]+CX,b['p'][1]+CY;c=(255,255,255) if b['fl']>0 and int(b['fl']*20)%2 else COL[b['i']][0];rr=s.rad*(1+(.25*math.sin(min(1,(s.t-s.wt)*2)*math.pi/2) if s.win is not None else 0));circ(f,x,y,rr,c);circ(f,x,y,rr,(255,255,255),4);text(f,str(b['l']),x,y,64)
        np_=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=900/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*2),q[5]);np_.append(q)
        s.pt=np_
        if ox:f=np.roll(f,ox,1)
        text(f,'LAST COLOR ALIVE',CX,215,100);text(f,'Who wins?' if s.win is None else COL[s.win][1]+' WINS!',CX,325,78 if s.win is None else 110,(255,255,255) if s.win is None else COL[s.win][0])
        for b in s.b:
            x=150+b['i']*260;c=COL[b['i']][0] if b['al'] else (90,80,85);circ(f,x,1640,34,c)
            for k in range(5):circ(f,x-52+k*26,1700,9,c if k<b['l'] else (85,72,75))
            if not b['al']:cv2.line(f,(x-24,1616),(x+24,1664),(235,235,235),9,AA);cv2.line(f,(x+24,1616),(x-24,1664),(235,235,235),9,AA)
        return f
# ---- 3: escape the rings
class Escape:
    T=27;SUB=8;NR=12
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.p=[r.uniform(-30,30),-20.];s.v=[r.choice((-1,1))*r.uniform(200,380),0.];s.rings=[dict(R=150+30*i,a=r.uniform(0,math.tau),w=(.75+.04*i)*(1 if i%2 else -1),i=i) for i in range(s.NR)];s.ev=[];s.pt=[];s.out=None;s.k=0;s.sim=sim;s.fl=0
        if not sim:s.bg=bg((44,18,34));s.tr=np.zeros((H,W,3),np.uint8)
    G=math.radians(58);rad=25
    def step(s):
        dt=1/FPS/s.SUB
        for _ in range(s.SUB):
            s.t+=dt
            for q in s.rings:q['a']+=q['w']*dt
            if s.t<.6:continue
            s.v[1]+=1150*dt;s.p[0]+=s.v[0]*dt;s.p[1]+=s.v[1]*dt
            if not s.rings:continue
            q=s.rings[0];d=math.hypot(*s.p);out=s.p[0]*s.v[0]+s.p[1]*s.v[1]>0
            if d+s.rad>q['R'] and out:
                da=(math.atan2(s.p[1],s.p[0])-q['a'])%math.tau;m=s.rad*.55/q['R']
                if m<da<s.G-m:
                    if d>q['R']-4:
                        s.rings.pop(0);s.ev.append((s.t,'b',0,.5));s.ev.append((s.t,'l',4+q['i'],.45));s.fl=1
                        if not s.sim:
                            for k in range(90):
                                a=k*math.tau/90;kk=s.fx.uniform(60,420);s.pt.append([CX+q['R']*math.cos(a),CY+q['R']*math.sin(a),kk*math.cos(a),kk*math.sin(a),s.fx.uniform(.4,.9),hsv(.5+q['i']*.045),s.fx.uniform(4,9)])
                        if not s.rings:s.out=s.t;[s.ev.append((s.t+.1*z,'l',7+2*z,.45)) for z in range(6)]
                else:
                    n=(s.p[0]/d,s.p[1]/d);vn=s.v[0]*n[0]+s.v[1]*n[1];s.v[0]-=2*vn*n[0];s.v[1]-=2*vn*n[1];s.p=[n[0]*(q['R']-s.rad),n[1]*(q['R']-s.rad)]
                    j=s.rn.uniform(-.12,.12);c,z=math.cos(j),math.sin(j);s.v=[s.v[0]*c-s.v[1]*z,s.v[0]*z+s.v[1]*c];sp=math.hypot(*s.v);w=min(1050,max(650,sp));s.v=[s.v[0]*w/sp,s.v[1]*w/sp]
                    s.k+=1;s.ev.append((s.t,'n',3+s.k%12,.42))
    def draw(s):
        f=s.bg.copy();s.tr=cv2.subtract(cv2.convertScaleAbs(s.tr,alpha=.92),(3,3,3,0));x,y=s.p[0]+CX,s.p[1]+CY;circ(s.tr,x,y,s.rad*.85,hsv(s.t*.12,.8,.85));f=cv2.add(f,s.tr);s.fl*=.9
        for q in s.rings:
            a=math.degrees(q['a']+s.G);cv2.ellipse(f,(CX,CY),(int(q['R']),)*2,0,a,a+360-math.degrees(s.G),hsv(.5+q['i']*.045,.7,1),9 if q is s.rings[0] else 7,AA)
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=700/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*2),q[5]);n.append(q)
        s.pt=n;circ(f,x,y,s.rad,(255,255,255));circ(f,x,y,s.rad-6,hsv(s.t*.12,.55,1))
        text(f,'CAN IT ESCAPE?' if s.out is None else 'IT ESCAPED!',CX,235,112,(255,255,255) if s.out is None else (90,225,255))
        text(f,f'{len(s.rings)} ring'+('s' if len(s.rings)>1 else '')+' left' if s.rings else f'{s.k} bounces',CX,1660,86,(90,225,255));return f
def seeds():
    best=[]
    for z in range(400):
        o=Last(z,True)
        while o.t<26 and o.win is None:o.step()
        if o.win is not None and 21<o.t<24.3:
            w=o.b[o.win]['l'];ko=sorted(e[0] for e in o.ev if e[1]=='b' and e[3]>1);best.append((w,-(ko[1] if len(ko)>1 else 0),z,round(o.t,1),[round(k,1) for k in ko]))
    best.sort();print('last',best[:4]);b2=[]
    for z in range(600):
        o=Escape(z,True)
        while o.t<26 and o.out is None:o.step()
        if o.out and 21<o.out<24.6:
            tt=[e[0] for e in o.ev if e[1]=='b'];b2.append((round(max(np.diff([0]+tt)),1),z,round(o.out,1)))
    b2.sort();print('escape',b2[:4]);return best[0][2],b2[0][1]
if __name__=='__main__':
    n=sys.argv[2] if len(sys.argv)>2 else ''
    if sys.argv[1]=='seeds':print(*seeds());sys.exit()
    z=int(sys.argv[3]);o={'split':Split,'last':lambda:Last(z),'escape':lambda:Escape(z)}[n]()
    N=int(o.T*FPS)
    if sys.argv[1]=='still':
        ims=[];w=[float(q) for q in sys.argv[4:]]
        for i in range(N):
            o.step();f=o.draw() if any(0<=q-i/FPS<.35 for q in w) else None
            if any(abs(q-i/FPS)<.5/FPS for q in w):ims.append(cv2.resize(f,(405,720),interpolation=cv2.INTER_AREA))
        cv2.imwrite(n+'.jpg',np.hstack(ims));print(n,len(getattr(o,'p',[])),getattr(o,'bt',None))
    else:
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p {n}.v.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(N):o.step();p.stdin.write(cv2.cvtColor(o.draw(),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();assert p.wait()==0;audio(n,o.ev,N/FPS)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{n}.v.mp4','-i',f'{n}.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[4]],check=True)
