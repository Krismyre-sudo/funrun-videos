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
# ---- 4: eight balls race down a course
RC=[((90,80,255),'RED'),((60,150,255),'ORANGE'),((60,220,255),'YELLOW'),((90,215,90),'GREEN'),((225,215,70),'CYAN'),((255,140,60),'BLUE'),((240,100,180),'PURPLE'),((200,150,255),'PINK')]
class Race:
    T=34;SUB=8;rad=38;FIN=7300
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.pt=[];s.ev=[];s.win=None;s.end=None;s.sim=sim;s.cam=-640.;s.lead=-1;s.ch=[];s.last=-1;s.sm=1.
        o=list(range(8));r.shuffle(o);s.b=[dict(p=[155+110*k+r.uniform(-7,7),r.uniform(-8,8)],v=[r.uniform(-60,60),0.],i=i) for k,i in enumerate(o)]
        s.pg=[];s.sg=[];s.sp=[]   # pegs x,y,r,bouncy | segments x0,y0,x1,y1 | spinners x,y,len,speed,arms
        def pegs(y0,n):
            for q in range(n):
                for k in range(7 if q%2 else 6):s.pg.append([(30 if q%2 else 115)+170*k,y0+170*q,17,0,0.])
        pegs(350,7)
        for q in range(3):
            y=1620+390*q;s.sg.append((40,y,770,y+260) if q%2==0 else (1040,y,310,y+260))
        s.sp+=[(290,3090,185,2.1,2),(790,3090,185,-2.1,2),(540,3500,250,1.7,2)]
        for q in range(4):
            for k in range(3 if q%2 else 4):s.pg.append([(207 if q%2 else 40)+333*k,3950+230*q,60,1,0.])
        s.sg+=[(40,4880,390,5110),(1040,4880,690,5110)];s.sp.append((540,5400,240,-2.4,2));pegs(5780,4)
        s.sg+=[(540,6480,230,6640),(540,6480,850,6640)];s.sp+=[(300,6930,190,-2.3,2),(780,6930,190,2.3,2)]
        if not sim:s.gr=np.mgrid[0:H,0:W][0].astype(np.float32)
    def hit(s,b,qx,qy,rr,e,sv=(0,0)):
        p,v=b['p'],b['v'];dx,dy=p[0]-qx,p[1]-qy;d=math.hypot(dx,dy)
        if d>=rr or d==0:return False
        nx,ny=dx/d,dy/d;p[0]=qx+nx*rr;p[1]=qy+ny*rr;k=(v[0]-sv[0])*nx+(v[1]-sv[1])*ny
        if k<0:v[0]-=(1+e)*k*nx;v[1]-=(1+e)*k*ny;return -k
        return False
    def snd(s,n,g):
        if s.t-s.last>.045:s.ev.append((s.t,'n',n,g));s.last=s.t
    def step(s):
        near=lambda y,m:abs(y)<m
        for _ in range(s.SUB):
            ly=max(b['p'][1] for b in s.b);s.sm+=((.3 if s.FIN-420<ly and s.win is None else 1)-s.sm)*.02
            dt=1/FPS/s.SUB*s.sm;s.t+=1/FPS/s.SUB
            if s.t<1.1:continue
            s.a=getattr(s,'a',0)+dt
            for b in s.b:
                p,v=b['p'],b['v'];v[1]+=1150*(1+min(.9,(ly-p[1])/900))*dt;q=math.exp(-.3*dt);v[0]*=q;v[1]*=q;sp=math.hypot(*v)
                if sp>1050:v[0]*=1050/sp;v[1]*=1050/sp
                p[0]+=v[0]*dt;p[1]+=v[1]*dt
                if p[0]<40+s.rad:p[0]=40+s.rad;v[0]=abs(v[0])*.6
                if p[0]>1040-s.rad:p[0]=1040-s.rad;v[0]=-abs(v[0])*.6
                vis=near(p[1]-ly,900)
                for g in s.pg:
                    if near(p[1]-g[1],110) and near(p[0]-g[0],110):
                        k=s.hit(b,g[0],g[1],g[2]+s.rad,.5)
                        if k:
                            j=s.rn.uniform(-40,40);v[0]+=j
                            if g[3]:
                                n=(p[0]-g[0],p[1]-g[1]);d=math.hypot(*n);v[0]+=n[0]/d*330;v[1]+=n[1]/d*330;g[4]=1
                                if vis:s.snd(9+b['i']%6,.4)
                            elif k>60 and vis:s.snd(2+b['i'],.26)
                for x0,y0,x1,y1 in s.sg:
                    if y0-90<p[1]<y1+90:
                        u=min(1,max(0,((p[0]-x0)*(x1-x0)+(p[1]-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2)));k=s.hit(b,x0+u*(x1-x0),y0+u*(y1-y0),s.rad+11,.25)
                        if k and k>90 and vis:s.snd(1+b['i'],.24)
                for x,y,L,w,n in s.sp:
                    if near(p[1]-y,L+60):
                        for z in range(n):
                            an=w*s.a+z*math.pi/n;c,q=math.cos(an),math.sin(an);u=min(L,max(-L,(p[0]-x)*c+(p[1]-y)*q));k=s.hit(b,x+u*c,y+u*q,s.rad+13,.35,(-w*u*q,w*u*c))
                            if k and k>80 and vis:s.snd(5+b['i'],.28)
            for x in range(8):
                for y in range(x):
                    A,B=s.b[x],s.b[y];dx,dy=B['p'][0]-A['p'][0],B['p'][1]-A['p'][1]
                    if abs(dx)<2*s.rad and abs(dy)<2*s.rad:
                        d=math.hypot(dx,dy)
                        if 0<d<2*s.rad:
                            nx,ny=dx/d,dy/d;o=(2*s.rad-d)/2;A['p'][0]-=nx*o;A['p'][1]-=ny*o;B['p'][0]+=nx*o;B['p'][1]+=ny*o;k=(A['v'][0]-B['v'][0])*nx+(A['v'][1]-B['v'][1])*ny
                            if k>0:k*=.8;A['v'][0]-=k*nx;A['v'][1]-=k*ny;B['v'][0]+=k*nx;B['v'][1]+=k*ny
            L=max(s.b,key=lambda b:b['p'][1])
            if L['i']!=s.lead and s.win is None:s.lead=L['i'];s.ch.append(s.t)
            if s.win is None and L['p'][1]>s.FIN:
                s.win=L['i'];s.wt=s.t;s.end=s.t+2.1;s.gap=L['p'][1]-sorted(b['p'][1] for b in s.b)[-2];s.ev.append((s.t,'b',0,1.));[s.ev.append((s.t+.1+.1*q,'l',5+2*q,.45)) for q in range(6)]
                if not s.sim:
                    for _ in range(150):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(200,1100);s.pt.append([L['p'][0],s.FIN,k*math.cos(a),k*math.sin(a)-400,s.fx.uniform(.8,1.8),RC[s.win][0] if s.fx.random()<.6 else (255,255,255),s.fx.uniform(6,15)])
        ly=min(s.FIN,max(b['p'][1] for b in s.b));s.cam+=(max(s.cam,ly-1200)-s.cam)*.1
    def draw(s):
        c0=s.cam;hue=.62+.05*c0/900;c=np.array(hsv(hue,.6,.23),np.float32);sh=1.15-.45*np.abs(s.gr-1000)/1000;sh=sh*np.where(((s.gr+c0*.5)//240)%2>0,1.,.86);f=(c*sh[...,None]).clip(0,255).astype(np.uint8)
        Y=lambda y:y-c0
        fy=int(Y(s.FIN))
        if fy<H+80:
            for k in range(25):
                for j in range(2):cv2.rectangle(f,(40+40*k,fy+40*j),(79+40*k,fy+39+40*j),(245,245,245) if (k+j)%2 else (30,30,30),-1)
            text(f,'FINISH',CX,fy+150,110)
        for x in (28,1052):cv2.line(f,(x,0),(x,H),(215,200,195),18)
        for x0,y0,x1,y1 in s.sg:
            if -300<Y(y0)<H+50:cv2.line(f,(x0,int(Y(y0))),(x1,int(Y(y1))),(235,220,210),22,AA)
        for g in s.pg:
            y=Y(g[1])
            if -80<y<H+80:
                g[4]*=.88
                if g[3]:circ(f,g[0],y,g[2]+9*g[4],(150+int(100*g[4]),110+int(100*g[4]),255));circ(f,g[0],y,g[2]-14,(110,60,215))
                else:circ(f,g[0],y,g[2],(235,220,210))
        a=getattr(s,'a',0)
        for x,y,L,w,n in s.sp:
            y=Y(y)
            if -300<y<H+300:
                for z in range(n):
                    q=w*a+z*math.pi/n;dx,dy=L*math.cos(q),L*math.sin(q);cv2.line(f,(int(x-dx),int(y-dy)),(int(x+dx),int(y+dy)),(80,205,255),26,AA)
                circ(f,x,y,24,(40,120,200))
        O=sorted(s.b,key=lambda b:-b['p'][1])
        if s.t<1.1:cv2.line(f,(40,int(Y(56))),(1040,int(Y(56))),(80,205,255),16)
        for b in O[::-1]:
            x,y=b['p'][0],Y(b['p'][1])
            if s.win is not None and b['i']==s.win:continue
            if -60<y<H+60:circ(f,x,y,s.rad,RC[b['i']][0]);circ(f,x,y,s.rad,(255,255,255),4);text(f,str(b['i']+1),x,y,52)
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=1000/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],Y(q[1]),q[6]*min(1,q[4]*2),q[5]);n.append(q)
        s.pt=n
        f[:440]=(f[:440]*.22).astype(np.uint8);cv2.line(f,(0,440),(W,440),(215,200,195),6)
        if s.win is None:text(f,'PICK A NUMBER',CX,180,112);
        else:text(f,f'{RC[s.win][1]} WINS!',CX,180,128,RC[s.win][0])
        for k,b in enumerate(O):
            tx=125+118.5*k;b['sx']=b.get('sx',tx)+(tx-b.get('sx',tx))*.2
        for b in O[::-1]:
            z=48 if b is O[0] else 38;circ(f,b['sx'],345,z,RC[b['i']][0]);circ(f,b['sx'],345,z,(255,255,255),6 if b is O[0] else 3);text(f,str(b['i']+1),b['sx'],345,56 if b is O[0] else 44)
        if s.win is not None:
            q=min(1,(s.t-s.wt)*2.2);q=1-(1-q)**3;b=O[0] if O[0]['i']==s.win else [b for b in s.b if b['i']==s.win][0];x=b['p'][0]+(CX-b['p'][0])*q;y=min(Y(b['p'][1]),1400)*(1-q)+930*q;r=s.rad+150*q
            circ(f,x,y,r,RC[s.win][0]);circ(f,x,y,r,(255,255,255),10);text(f,str(s.win+1),x,y,52 if q<.15 else 210)
        return f
# ---- 5: four colours paint the floor
class Paint:
    T=26;SUB=6;S=960;OX,OY=60,480;rad=46;GO=.9;HIDE=16.5;STOP=21.
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.t=0;s.ev=[];s.sim=sim;s.win=None;s.end=s.STOP+3.;s.ix=np.zeros((240,240),np.uint8);s.pc=[0]*4;s.lead=[];s.stars=0;s.star=None;s.nx=2.4;s.sh=0;s.sps=[]
        s.b=[]
        for i,(x,y) in enumerate(((150,150),(810,150),(150,810),(810,810))):
            a=r.uniform(0,math.tau);s.b.append(dict(p=[x,y],v=[math.cos(a),math.sin(a)],i=i,pl=0))
        if not sim:s.bg=bg((50,34,26));s.fl=np.full((960,960,3),(74,62,58),np.uint8);[cv2.line(s.fl,(k*96,0),(k*96,960),(84,72,68),2) for k in range(1,10)];[cv2.line(s.fl,(0,k*96),(960,k*96),(84,72,68),2) for k in range(1,10)]
    def dab(s,x,y,r,i):
        cv2.circle(s.ix,(int(x*4),int(y*4)),int(r*4),i+1,-1,cv2.LINE_8,4)
        if not s.sim:cv2.circle(s.fl,(int(x*16),int(y*16)),int(r*16),tuple(int(c*.82) for c in COL[i][0]),-1,AA,4)
    def step(s):
        dt=1/FPS/s.SUB
        for _ in range(s.SUB):
            s.t+=dt
            if s.t<s.GO or s.t>=s.STOP:continue
            spd=800+16*s.t
            for b in s.b:
                p,v=b['p'],b['v'];p[0]+=v[0]*spd*dt;p[1]+=v[1]*spd*dt
                for k in (0,1):
                    if (p[k]<s.rad and v[k]<0) or (p[k]>s.S-s.rad and v[k]>0):
                        v[k]=-v[k];p[k]=min(s.S-s.rad,max(s.rad,p[k]));j=s.rn.uniform(-.3,.3);c,q=math.cos(j),math.sin(j);w=[v[0]*c-v[1]*q,v[0]*q+v[1]*c]
                        if w[k]*v[k]>0.05:b['v']=v=w
                        s.ev.append((s.t,'n',4+b['i']*2,.24))
                if s.star and math.hypot(p[0]-s.star[0],p[1]-s.star[1])<s.rad+44:
                    s.stars+=1;s.sps.append([s.star[0],s.star[1],b['i'],s.t]);s.star=None;s.nx=s.t+1.5;s.sh=1;s.ev.append((s.t,'b',0,.8));s.ev.append((s.t,'l',8+b['i'],.4))
            for q in s.sps:
                z=(s.t-q[3])/.28
                if z<1.1:s.dab(q[0],q[1],185*min(1,z)**.5,q[2])
            for x in range(4):
                for y in range(x):
                    A,B=s.b[x],s.b[y];dx,dy=B['p'][0]-A['p'][0],B['p'][1]-A['p'][1];d=math.hypot(dx,dy)
                    if 0<d<2*s.rad:
                        n=(dx/d,dy/d);o=(2*s.rad-d)/2;k=(A['v'][0]-B['v'][0])*n[0]+(A['v'][1]-B['v'][1])*n[1]
                        for C,g in ((A,-1),(B,1)):
                            for z in (0,1):C['p'][z]=min(s.S-s.rad,max(s.rad,C['p'][z]+g*n[z]*o));C['v'][z]+=g*max(0,k)*n[z]
                            h=math.hypot(*C['v']) or 1;C['v']=[C['v'][0]/h,C['v'][1]/h]
                        if k>0:s.ev.append((s.t,'n',12+s.rn.randrange(4),.26))
            for b in s.b:s.dab(*b['p'],s.rad+6,b['i'])
        if s.star is None and s.nx<s.t<s.STOP-1:s.star=[s.rn.uniform(130,830),s.rn.uniform(130,830)];s.ev.append((s.t,'n',16,.2))
        s.pc=[100*c/57600 for c in np.bincount(s.ix.ravel(),minlength=5)[1:5]]
        l=int(np.argmax(s.pc))
        if s.GO+.5<s.t<=s.STOP and (not s.lead or s.lead[-1][1]!=l):s.lead.append((s.t,l))
        if s.t>=s.STOP and not hasattr(s,'stp'):s.stp=1;s.ev.append((s.t,'b',0,.6));[s.ev.append((s.t+.1*q,'n',2+q,.3)) for q in range(11)]
        if s.t>=s.STOP+1.25 and s.win is None:s.win=l;s.wt=s.t;s.ev.append((s.t,'b',0,1.1));[s.ev.append((s.t+.05+.1*q,'l',5+2*q,.45)) for q in range(6)]
        if s.STOP-3.01<s.t<s.STOP and int(s.t*FPS)%60==0:s.ev.append((s.t,'l',10,.35))
    def draw(s):
        f=s.bg.copy();s.sh*=.86;oy=s.OY+int(9*s.sh*math.sin(s.t*80));f[oy:oy+960,s.OX:s.OX+960]=s.fl
        if s.win is not None:
            q=min(1,(s.t-s.wt)*3);R=f[oy:oy+960,s.OX:s.OX+960];m=cv2.resize(s.ix,(960,960),interpolation=cv2.INTER_NEAREST)!=s.win+1;R[m]=(R[m]*(1-.72*q)).astype(np.uint8)
        cv2.rectangle(f,(s.OX-8,oy-8),(s.OX+967,oy+967),(225,212,205),14,AA)
        if s.star:
            x,y=s.star[0]+s.OX,s.star[1]+oy;z=44+5*math.sin(s.t*9);P=[(x+(z if k%2==0 else z*.48)*math.sin(k*math.pi/5+s.t*2),y-(z if k%2==0 else z*.48)*math.cos(k*math.pi/5+s.t*2)) for k in range(10)];P=np.int32(P);cv2.fillPoly(f,[P],(255,255,255),AA);cv2.polylines(f,[P],True,(40,30,30),5,AA)
        for b in s.b:
            x,y=b['p'][0]+s.OX,b['p'][1]+oy;circ(f,x,y,s.rad,COL[b['i']][0]);circ(f,x,y,s.rad,(255,255,255),7);circ(f,x-15,y-16,9,(255,255,255))
        left=s.STOP-s.t
        if s.win is not None:text(f,COL[s.win][1]+' WINS!',CX,250,140,COL[s.win][0])
        else:
            text(f,'MOST PAINT WINS',CX,190,102)
            text(f,'Pick a color!' if s.t<2.6 else ('Star = paint bomb' if s.t<5.5 else (f'{max(1,math.ceil(left))} seconds left' if left>0 else 'Counting...')),CX,330,84,(90,225,255))
        top=max(s.pc)
        for i in range(4):
            y=1520+0*i;x=60+245*i;hid=s.HIDE<s.t<s.STOP;p=s.pc[i]
            if s.t>=s.STOP and s.win is None:p=min(p,(s.t-s.STOP)/1.2*max(s.pc))
            cv2.rectangle(f,(x,y),(x+225,y+120),COL[i][0] if s.win in (None,i) else tuple(int(c*.4) for c in COL[i][0]),-1)
            if (s.win==i) or (s.win is None and not hid and s.t>s.GO+.5 and s.pc[i]==top and s.t<s.STOP):cv2.rectangle(f,(x,y),(x+225,y+120),(255,255,255),10)
            text(f,'?' if hid else f'{p:.1f}%',x+112,y+60,66)
        return f
# ---- 6: red against blue, the faster ball takes the slower one
class Takeover:
    T=30;SUB=4;AW,AH=960,1080;OX,OY=60,500;rad=40;N=26;GO=1.2;SL=215
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.ev=[];s.pt=[];s.win=None;s.end=None;s.sim=sim;s.star=None;s.nx=3.2;s.last=-1;s.wv=[];s.hist=[];s.a=0;s.b=[];s.sh=0
        for k in range(s.N):
            c=k%2;j=k//2;x=95+130*(j%3)+(0 if c==0 else 510);y=130+205*(j//3)
            if j==12:x=225 if c==0 else 735;y=950
            a=r.uniform(0,math.tau);v=r.uniform(420,800);s.b.append(dict(p=[x+r.uniform(-8,8),y+r.uniform(-8,8)],v=[v*math.cos(a),v*math.sin(a)],c=c,im=0,fl=0))
        if not sim:s.bg=bg((48,26,34));s.tr=np.zeros((H,W,3),np.uint8);s.sx=.5
    def snd(s,k,n,g,m=.04):
        if s.t-s.last>m:s.ev.append((s.t,k,n,g));s.last=s.t
    def flip(s,b,c):
        b['c']=c;b['fl']=.3;b['im']=.22
        if not s.sim:
            for _ in range(9):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(100,520);s.pt.append([b['p'][0]+s.OX,b['p'][1]+s.OY,k*math.cos(a),k*math.sin(a),s.fx.uniform(.25,.6),COL[c][0],s.fx.uniform(4,10)])
    def step(s):
        dt=1/FPS/s.SUB;R=s.rad
        for _ in range(s.SUB):
            s.t+=dt
            if s.t<s.GO:continue
            s.a+=1.5*dt;ca,sa=math.cos(s.a),math.sin(s.a);cx,cy=s.AW/2,s.AH/2
            for b in s.b:
                p,v=b['p'],b['v'];b['im']-=dt;b['fl']-=dt;p[0]+=v[0]*dt;p[1]+=v[1]*dt
                for k,L in ((0,s.AW),(1,s.AH)):
                    if p[k]<R:p[k]=R;v[k]=abs(v[k])
                    elif p[k]>L-R:p[k]=L-R;v[k]=-abs(v[k])
                dx,dy=p[0]-cx,p[1]-cy
                if dx*dx+dy*dy<(s.SL+R+20)**2:
                    u=min(s.SL,max(-s.SL,dx*ca+dy*sa));qx,qy=cx+u*ca,cy+u*sa;ex,ey=p[0]-qx,p[1]-qy;d=math.hypot(ex,ey)
                    if 0<d<R+14:
                        nx,ny=ex/d,ey/d;p[0]=qx+nx*(R+14);p[1]=qy+ny*(R+14);k=(v[0]+1.5*u*sa)*nx+(v[1]-1.5*u*ca)*ny
                        if k<0:v[0]-=2*k*nx;v[1]-=2*k*ny
                q=math.hypot(*v) or 1;w=min(1050,max(380,q))
                if w!=q:v[0]*=w/q;v[1]*=w/q
                if s.star and s.win is None and math.hypot(p[0]-s.star[0],p[1]-s.star[1])<R+42:
                    X=s.star;s.star=None;s.nx=s.t+2.6;s.sh=1;s.ev.append((s.t,'b',0,.8));s.ev.append((s.t,'l',7+b['c'],.45));s.wv.append([X[0],X[1],b['c'],s.t])
                    for o in s.b:
                        if o['c']!=b['c'] and math.hypot(o['p'][0]-X[0],o['p'][1]-X[1])<210:s.flip(o,b['c'])
            B=s.b
            for x in range(s.N):
                A=B[x];ax,ay=A['p']
                for y in range(x):
                    C=B[y];dx=C['p'][0]-ax
                    if dx>2*R or dx<-2*R:continue
                    dy=C['p'][1]-ay
                    if dy>2*R or dy<-2*R:continue
                    d=math.hypot(dx,dy)
                    if 0<d<2*R:
                        nx,ny=dx/d,dy/d;o=(2*R-d)/2;va,vc=math.hypot(*A['v']),math.hypot(*C['v'])
                        A['p'][0]-=nx*o;A['p'][1]-=ny*o;C['p'][0]+=nx*o;C['p'][1]+=ny*o;ax,ay=A['p'];k=(A['v'][0]-C['v'][0])*nx+(A['v'][1]-C['v'][1])*ny
                        if k>0:
                            A['v'][0]-=k*nx;A['v'][1]-=k*ny;C['v'][0]+=k*nx;C['v'][1]+=k*ny
                            if A['c']!=C['c'] and A['im']<=0 and C['im']<=0 and s.win is None:
                                w,l=(A,C) if va>vc else (C,A);s.flip(l,w['c']);s.snd('n',(5 if w['c'] else 9)+s.rn.randrange(3),.42)
                            else:s.snd('n',2,.1,.07)
            n=sum(b['c'] for b in s.b)
            if n in (0,s.N) and s.win is None:
                s.win=1 if n else 0;s.wt=s.t;s.end=s.t+2.;s.star=None;s.ev.append((s.t,'b',0,1.2));[s.ev.append((s.t+.08+.1*q,'l',5+2*q,.45)) for q in range(6)]
        if s.star is None and s.win is None and s.t>s.nx:s.star=[s.rn.uniform(120,840),s.rn.choice((s.rn.uniform(110,270),s.rn.uniform(810,970)))];s.nx=1e9;s.ev.append((s.t,'n',16,.2))
        s.hist.append(sum(b['c'] for b in s.b))
    def draw(s):
        f=s.bg.copy();s.sh*=.86;oy=s.OY+int(9*s.sh*math.sin(s.t*80));s.tr=cv2.subtract(cv2.convertScaleAbs(s.tr,alpha=.84),(3,3,3,0))
        for b in s.b:circ(s.tr,b['p'][0]+s.OX,b['p'][1]+oy,s.rad*.75,tuple(int(c*.45) for c in COL[b['c']][0]))
        f=cv2.add(f,s.tr)
        for X in s.wv:
            q=(s.t-X[3])/.45
            if q<1:circ(f,X[0]+s.OX,X[1]+oy,210*q**.5,COL[X[2]][0],max(2,int(26*(1-q))))
        cv2.rectangle(f,(s.OX-8,oy-8),(s.OX+s.AW+7,oy+s.AH+7),(225,212,205),14,AA)
        if s.t<s.GO:cv2.line(f,(540,oy),(540,oy+s.AH),(225,212,205),14)
        else:
            x,y=540,oy+s.AH/2;dx,dy=s.SL*math.cos(s.a),s.SL*math.sin(s.a);cv2.line(f,(int(x-dx),int(y-dy)),(int(x+dx),int(y+dy)),(80,205,255),28,AA);circ(f,x,y,24,(40,120,200))
        if s.star:
            x,y=s.star[0]+s.OX,s.star[1]+oy;z=46+5*math.sin(s.t*9);P=np.int32([(x+(z if k%2==0 else z*.48)*math.sin(k*math.pi/5+s.t*2),y-(z if k%2==0 else z*.48)*math.cos(k*math.pi/5+s.t*2)) for k in range(10)]);cv2.fillPoly(f,[P],(255,255,255),AA)
        for b in s.b:
            x,y=b['p'][0]+s.OX,b['p'][1]+oy;g=max(0,b['fl'])/.3;r=s.rad*(1+.3*g+(.16*math.sin((s.t-s.wt)*12+b['p'][0]) if s.win is not None else 0));circ(f,x,y,r,COL[b['c']][0]);circ(f,x,y,r,(255,255,255),4+int(6*g));circ(f,x-13,y-14,7,(255,255,255))
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*3),q[5]);n.append(q)
        s.pt=n;k=sum(b['c'] for b in s.b);s.sx+=((s.N-k)/s.N-s.sx)*.18;m=int(60+960*s.sx)
        cv2.rectangle(f,(60,375),(1020,465),COL[1][0],-1);cv2.rectangle(f,(60,375),(max(60,m),465),COL[0][0],-1);cv2.line(f,(540,366),(540,474),(255,255,255),5)
        if 60<m<1020:cv2.line(f,(m,375),(m,465),(255,255,255),8)
        if k<s.N:text(f,str(s.N-k),115,420,70)
        if k:text(f,str(k),965,420,70)
        if s.win is None:
            text(f,'ONE COLOR TAKES ALL',CX,185,80);lo=min(k,s.N-k);u=COL[1 if k<s.N-k else 0]
            if s.t<3:q,c='Pick red or blue!',(90,225,255)
            elif s.t<6:q,c='Faster ball wins the hit',(90,225,255)
            elif s.t<8.5:q,c='Star = takes everyone near',(90,225,255)
            elif lo<=4:q,c=f'{u[1]} has {lo} left!',u[0]
            else:q,c='Who takes it all?',(90,225,255)
            text(f,q,CX,300,72,c)
        else:text(f,COL[s.win][1]+' TAKES ALL!',CX,235,122,COL[s.win][0])
        return f
# ---- 7: dig through the wall before the clock hits zero
class Dig:
    T=26;SUB=6;rad=30;C,RW=10,13;BW,BH=96,64;X0,Y0=60,740;GO=1.;LIM=20.;TOP=470
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.ev=[];s.pt=[];s.win=None;s.end=None;s.sim=sim;s.last=-1;s.n=0;s.sh=0;s.bl=[];s.low=0
        s.FL=s.Y0+s.RW*s.BH;s.hp=[[1 if q<5 else 2 for _ in range(s.C)] for q in range(s.RW)];s.mx=[list(q) for q in s.hp];s.k=[['']*s.C for _ in range(s.RW)]
        for q,z in ((1,'2'),(4,'2'),(7,'2'),(3,'b'),(6,'b'),(9,'b')):
            for c in r.sample(range(1,s.C-1),2 if z=='b' else 1):s.k[q][c]=z;s.hp[q][c]=s.mx[q][c]=1
        s.b=[dict(p=[CX+r.uniform(-60,60),560.],v=[r.choice((-1,1))*r.uniform(200,420),0.])]
        if not sim:s.bg=bg((40,30,22));s.tr=np.zeros((H,W,3),np.uint8)
    def snd(s,k,n,g,m=.035):
        if s.t-s.last>m:s.ev.append((s.t,k,n,g));s.last=s.t
    def col(s,q):return hsv(.02+.055*q,.68,1)
    def bust(s,q,c):
        s.hp[q][c]=0;s.n+=1;x,y=s.X0+(c+.5)*s.BW,s.Y0+(q+.5)*s.BH;z=s.k[q][c]
        if not s.sim:
            for _ in range(10):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(80,560);s.pt.append([x,y,k*math.cos(a),k*math.sin(a)-150,s.fx.uniform(.35,.8),s.col(q),s.fx.uniform(6,14)])
        if z=='2' and len(s.b)<5:
            s.b.append(dict(p=[x,y],v=[s.rn.choice((-1,1))*s.rn.uniform(200,500),-700.]));s.ev.append((s.t,'l',9,.45))
        if z=='b':
            s.ev.append((s.t,'b',0,1.));s.sh=1;s.bl.append([x,y,s.t])
            for i in range(s.RW):
                for j in range(s.C):
                    if s.hp[i][j]>0 and math.hypot(s.X0+(j+.5)*s.BW-x,s.Y0+(i+.5)*s.BH-y)<125:
                        s.hp[i][j]-=2
                        if s.hp[i][j]<=0:s.bust(i,j)
    def step(s):
        dt=1/FPS/s.SUB;R=s.rad
        for _ in range(s.SUB):
            s.t+=dt
            if s.t<s.GO:continue
            for b in list(s.b):
                p,v=b['p'],b['v'];v[1]+=1500*dt;p[0]+=v[0]*dt;p[1]+=v[1]*dt
                if p[0]<s.X0+R:p[0]=s.X0+R;v[0]=abs(v[0])
                if p[0]>1020-R:p[0]=1020-R;v[0]=-abs(v[0])
                if p[1]<s.TOP+R:p[1]=s.TOP+R;v[1]=abs(v[1])*.6
                if p[1]>s.FL-R:
                    p[1]=s.FL-R;v[1]=-abs(v[1])*.85
                    if s.win is None:
                        s.win=1;s.wt=s.t;s.end=s.t+2.;s.wb=b;s.ev.append((s.t,'b',0,1.2));[s.ev.append((s.t+.08+.1*q,'l',5+2*q,.45)) for q in range(6)]
                        if not s.sim:
                            for _ in range(170):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(200,1300);s.pt.append([p[0],p[1],k*math.cos(a),k*math.sin(a)-500,s.fx.uniform(.8,1.8),(60,215,255) if s.fx.random()<.7 else (255,255,255),s.fx.uniform(6,16)])
                c0,q0=int((p[0]-s.X0)//s.BW),int((p[1]-s.Y0)//s.BH);best=None
                for q in range(max(0,q0-1),min(s.RW,q0+2)):
                    for c in range(max(0,c0-1),min(s.C,c0+2)):
                        if s.hp[q][c]>0:
                            x,y=s.X0+c*s.BW,s.Y0+q*s.BH;nx,ny=min(x+s.BW,max(x,p[0])),min(y+s.BH,max(y,p[1]));d=math.hypot(p[0]-nx,p[1]-ny)
                            if d<R and (best is None or d<best[0]):best=(d,q,c,nx,ny)
                if best:
                    d,q,c,nx,ny=best
                    if d==0:n=(0,-1)
                    else:n=((p[0]-nx)/d,(p[1]-ny)/d)
                    p[0]+=n[0]*(R-d);p[1]+=n[1]*(R-d);k=v[0]*n[0]+v[1]*n[1]
                    if k<0:
                        v[0]-=1.95*k*n[0];v[1]-=1.95*k*n[1];j=s.rn.uniform(-.25,.25);ca,sa=math.cos(j),math.sin(j);v[0],v[1]=v[0]*ca-v[1]*sa,v[0]*sa+v[1]*ca;sp=math.hypot(*v) or 1;w=min(1100,max(620,sp));v[0]*=w/sp;v[1]*=w/sp
                        if s.win is None and -k>120:
                            s.hp[q][c]-=1;s.snd('n',2+q,.36)
                            if s.hp[q][c]<=0:s.bust(q,c);s.low=max(s.low,q+1)
            if s.win is None and s.t>s.GO+s.LIM:s.win=0;s.wt=s.t;s.end=s.t+2.;s.wb=s.b[0]
    def draw(s):
        f=s.bg.copy();s.sh*=.85;oy=int(12*s.sh*math.sin(s.t*85));s.tr=cv2.subtract(cv2.convertScaleAbs(s.tr,alpha=.88),(3,3,3,0))
        for i,b in enumerate(s.b):circ(s.tr,b['p'][0],b['p'][1]+oy,s.rad*.8,(120,110,100))
        f=cv2.add(f,s.tr);g=.5+.5*math.sin(s.t*5);cv2.rectangle(f,(s.X0,s.FL+oy),(1020,s.FL+54+oy),(int(40+40*g),int(185+30*g),255),-1);text(f,'GOLD',CX,s.FL+28+oy,46)
        for q in range(s.RW):
            for c in range(s.C):
                h=s.hp[q][c]
                if h>0:
                    x,y=s.X0+c*s.BW,s.Y0+q*s.BH+oy;z=s.k[q][c];k=(.62+.38*h/s.mx[q][c]) if s.mx[q][c]>1 else 1
                    cc=tuple(int(e*k) for e in s.col(q)) if not z else ((245,245,245) if z=='2' else (45,40,50));cv2.rectangle(f,(x+3,y+3),(x+s.BW-4,y+s.BH-4),cc,-1);cv2.rectangle(f,(x+3,y+3),(x+s.BW-4,y+11),tuple(min(255,int(e*1.0+45)) for e in cc),-1)
                    if h<s.mx[q][c]:
                        for (a0,b0,a1,b1) in ([(20,10,48,36),(48,36,38,56)] if h==s.mx[q][c]-1 else [(20,10,48,36),(48,36,38,56),(48,36,82,18),(48,36,76,54)]):cv2.line(f,(x+a0,y+b0),(x+a1,y+b1),(30,25,30),5,AA)
                    if z=='2':text(f,'+1',x+48,y+34,46,(90,225,255))
                    if z=='b':circ(f,x+46,y+36,17,(70,60,255));cv2.line(f,(x+57,y+24),(x+68,y+14),(60,215,255),6,AA)
        for X in s.bl:
            q=(s.t-X[2])/.4
            if q<1:circ(f,X[0],X[1]+oy,150*q**.5,(120,220,255),max(2,int(26*(1-q))))
        for x in (s.X0-9,1029):cv2.line(f,(x,s.TOP+oy),(x,s.FL+54+oy),(225,212,205),14)
        cv2.line(f,(s.X0-9,s.TOP-4+oy),(1029,s.TOP-4+oy),(225,212,205),14)
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=1100/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*2),q[5]);n.append(q)
        s.pt=n
        for i,b in enumerate(s.b):
            x,y=b['p'][0],b['p'][1]+oy;circ(f,x,y,s.rad,(90,225,255) if i==0 else (255,220,120));circ(f,x,y,s.rad,(255,255,255),5);circ(f,x-9,y-10,6,(255,255,255))
        left=max(0,s.LIM-max(0,s.t-s.GO)) if s.win is None else max(0,s.LIM-(s.wt-s.GO));c=(255,255,255) if left>5 else (80,80,255)
        if s.win is None:text(f,'REACH THE GOLD',CX,185,112);text(f,f'{left:.1f}',CX,345,165,c)
        elif s.win:text(f,'MADE IT!',CX,185,140,(90,225,255));text(f,f'{left:.1f} sec left',CX,345,120)
        else:text(f,'TOO LATE!',CX,185,140,(80,80,255));text(f,'0.0',CX,345,165,c)
        return f
# ---- 8: a hundred balls, one moving hole, gravity flips
class Hundred:
    T=30;SUB=6;N=100;rad=29;RR=470;GO=.8
    def __init__(s,seed=0,sim=False):
        s.r=np.random.default_rng(seed);s.fx=random.Random(1);s.t=0;s.ev=[];s.pt=[];s.win=None;s.end=None;s.sim=sim;s.last=-1;s.lb=-1;s.out=[];s.hist=[];s.g=1;s.gy=1.;s.fl=0
        P=[(x*62+(31 if q%2 else 0),q*54) for q in range(-8,9) for x in range(-8,9)];P=[p for p in P if math.hypot(*p)<s.RR-s.rad-6];P.sort(key=lambda p:math.hypot(p[0],p[1]-60));s.p=np.array(P[:s.N],float)
        s.v=s.r.uniform(-260,260,(s.N,2));s.c=np.arange(s.N)%4;s.r.shuffle(s.c);s.w=s.r.choice([-1,1])*1.3;s.a=math.pi/2-s.w*s.r.uniform(.75,1.);s.G=math.radians(12)
        if not sim:s.bg=bg((50,30,30));s.top=np.clip((np.arange(480)-395)/80,0,1)[:,None,None]
    def snd(s,k,n,g,m=.04):
        if s.t-s.last>m:s.ev.append((s.t,k,n,g));s.last=s.t
    def step(s):
        dt=1/FPS/s.SUB;R=s.rad
        for _ in range(s.SUB):
            s.t+=dt
            if s.t<s.GO:continue
            if ((s.a-s.g*math.pi/2)*np.sign(s.w))%math.tau<1.5 and ((s.a-s.g*math.pi/2)*np.sign(s.w))%math.tau>1. and s.win is None:s.g=-s.g;s.fl=1;s.ev.append((s.t,'b',0,.7));s.ev.append((s.t,'l',4 if s.g>0 else 9,.4))
            for o in s.out:o[3]+=1500*o[5]*dt;o[0]+=o[2]*dt;o[1]+=o[3]*dt
            if s.win is not None:continue
            s.a=(s.a+s.w*dt)%math.tau;s.v[:,1]+=1500*s.g*dt;s.p+=s.v*dt;n=len(s.p)
            D=s.p[:,None]-s.p[None];d=np.hypot(D[...,0],D[...,1]);I,J=np.where(np.triu(d<2*R,1))
            if len(I):
                q=np.maximum(d[I,J],1e-6);u=D[I,J]/q[:,None];o=(2*R-q)[:,None]*u*.42;np.add.at(s.p,I,o);np.add.at(s.p,J,-o)
                k=((s.v[I]-s.v[J])*u).sum(1);m=k<0;z=(-.5*1.62*k*m)[:,None]*u*.8;np.add.at(s.v,I,z);np.add.at(s.v,J,-z)
                if m.any() and -k.min()>330:s.snd('n',int(s.r.integers(4,12)),.16,.06)
            d=np.hypot(*s.p.T);h=np.where(d+R>s.RR)[0]
            if len(h):
                an=(np.arctan2(s.p[h,1],s.p[h,0])-s.a+math.pi)%math.tau-math.pi;ok=np.abs(an)<s.G*.72;b=h[~ok];n=s.p[b]/d[b,None];vn=(s.v[b]*n).sum(1)
                s.v[b]-=np.where(vn>0,1.72*vn,0)[:,None]*n;s.p[b]=n*(s.RR-R)
                if len(vn) and vn.max()>420:s.snd('n',int(s.r.integers(0,6)),.2,.06)
                go=[i for i in h[ok] if d[i]>s.RR-4]
                for i in sorted(go,reverse=True):
                    if len(s.p)==1:break
                    s.out.append([*s.p[i],*(s.v[i]+s.p[i]/d[i]*260),s.c[i],1 if s.p[i][1]>0 else -1]);s.p=np.delete(s.p,i,0);s.v=np.delete(s.v,i,0);s.c=np.delete(s.c,i);s.lo=s.t
                    if s.t-s.lb>.05:s.ev.append((s.t,'l' if len(s.p)<10 else 'n',int(7+(100-len(s.p))//12),.34));s.lb=s.t
                    if not s.sim:
                        for _ in range(5):a=s.a+s.fx.uniform(-.5,.5);k=s.fx.uniform(200,700);s.pt.append([CX+s.out[-1][0],CY+s.out[-1][1],k*math.cos(a),k*math.sin(a),s.fx.uniform(.2,.5),COL[s.out[-1][4]][0],s.fx.uniform(4,9)])
                if len(s.p)==1:
                    s.win=int(s.c[0]);s.wt=s.t;s.end=s.t+2.;s.ev.append((s.t,'b',0,1.2));[s.ev.append((s.t+.08+.1*q,'l',5+2*q,.45)) for q in range(6)]
                    if not s.sim:
                        for _ in range(150):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(200,1100);s.pt.append([CX+s.p[0][0],CY+s.p[0][1],k*math.cos(a),k*math.sin(a),s.fx.uniform(.7,1.6),COL[s.win][0] if s.fx.random()<.65 else (255,255,255),s.fx.uniform(6,15)])
        s.hist.append((len(s.p),len(set(s.c))))
    def draw(s):
        f=s.bg.copy();s.fl*=.93;s.gy+=(s.g-s.gy)*.16
        ar=.10+.28*s.fl  # big arrow: which way is down
        o=f.copy();y=CY+150*s.gy;cv2.line(o,(CX,int(CY-170*s.gy)),(CX,int(y-20*s.gy)),(230,215,205),54,AA);cv2.fillPoly(o,[np.int32([(CX-125,y-20*s.gy),(CX+125,y-20*s.gy),(CX,y+120*s.gy)])],(230,215,205),AA);f=cv2.addWeighted(o,ar,f,1-ar,0)
        for q in s.out:
            if -60<q[1]+CY<H+60:circ(f,q[0]+CX,q[1]+CY,s.rad,COL[q[4]][0]);circ(f,q[0]+CX,q[1]+CY,s.rad,(255,255,255),3)
        a,g=math.degrees(s.a),math.degrees(s.G);cv2.ellipse(f,(CX,CY),(s.RR+10,)*2,0,a+g,a+360-g,(225,212,205),18,AA)
        for z in (-1,1):q=s.a+z*s.G;circ(f,CX+(s.RR+10)*math.cos(q),CY+(s.RR+10)*math.sin(q),17,(80,205,255))
        e=s.t-s.wt if s.win is not None else 0
        for (x,y),c in zip(s.p,s.c):
            if s.win is not None:q=1-(1-min(1,e*2.2))**3;x,y=x*(1-q),y*(1-q);r=s.rad+190*q
            else:r=s.rad
            if len(s.p)<=5 and s.win is None:circ(f,x+CX,y+CY,r+13+5*math.sin(s.t*9),COL[c][0],5)
            circ(f,x+CX,y+CY,r,COL[c][0]);circ(f,x+CX,y+CY,r,(255,255,255),3 if r<60 else 10);circ(f,x+CX-r*.32,y+CY-r*.36,r*.17,(255,255,255))
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=900*s.g/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*3),q[5]);n.append(q)
        s.pt=n;f[:480]=(f[:480]*s.top+s.bg[:480]*(1-s.top)).astype(np.uint8)
        Y=(90,225,255);k=len(s.p)
        if s.win is None:
            text(f,'LAST BALL INSIDE WINS',CX,185,80)
            if s.t<2.6:text(f,'Pick a color!',CX,320,92,Y)
            elif s.t<4.8:text(f,'Gravity keeps flipping!',CX,320,84,(80,80,255))
            else:text(f,f'{k} left',CX,320,118,Y)
        else:text(f,COL[s.win][1]+' WINS!',CX,250,150,COL[s.win][0])
        for i in range(4):
            x=60+245*i;m=int((s.c==i).sum());c=COL[i][0] if m else tuple(int(q*.3) for q in COL[i][0]);cv2.rectangle(f,(x,1560),(x+225,1680),c,-1);text(f,str(m),x+112,1620,76,(255,255,255) if m else (150,140,140))
        return f
# ---- 9: every bounce makes you bigger, the bigger ball bites the smaller one
class Grow:
    T=30;SUB=4;AW,AH=960,1080;OX,OY=60,490;GO=.9;MIN=27
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.ev=[];s.pt=[];s.win=None;s.end=None;s.sim=sim;s.last=-1;s.star=None;s.nx=3.4;s.sh=0;s.b=[];s.lead=[];s.rat=[];s.ko=[];s.cut=0;s.cd={}
        o=list(range(8));r.shuffle(o)
        for k,i in enumerate(o):a=r.uniform(0,math.tau);s.b.append(dict(p=[165+210*(k%4),300+480*(k//4)],v=[math.cos(a),math.sin(a)],r=46.,d=46.,i=i,fl=0,kx=0.,al=True))
        if not sim:s.bg=bg((38,40,26));s.tr=np.zeros((H,W,3),np.uint8)
    def snd(s,k,n,g,m=.045):
        if s.t-s.last>m:s.ev.append((s.t,k,n,g));s.last=s.t
    def puff(s,x,y,i,n,K):
        if not s.sim:
            for _ in range(n):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(.2,1)*K;s.pt.append([x+s.OX,y+s.OY,k*math.cos(a),k*math.sin(a),s.fx.uniform(.3,.9),RC[i][0] if s.fx.random()<.75 else (255,255,255),s.fx.uniform(5,14)])
    def step(s):
        dt=1/FPS/s.SUB
        for _ in range(s.SUB):
            s.t+=dt
            if s.t<s.GO or s.win is not None:continue
            L=[b for b in s.b if b['al']];cap=262 if len(L)==2 else 215
            for b in L:
                p,v,R=b['p'],b['v'],b['r'];b['fl']-=dt;b['kx']*=math.exp(-3*dt);sp=(760-1.25*R+9*s.t)*(1+b['kx']);p[0]+=v[0]*sp*dt;p[1]+=v[1]*sp*dt;hit=False
                for k,M in ((0,s.AW),(1,s.AH)):
                    if (p[k]<R and v[k]<0) or (p[k]>M-R and v[k]>0):
                        v[k]=-v[k];j=s.rn.uniform(-.28,.28);c,q=math.cos(j),math.sin(j);w=[v[0]*c-v[1]*q,v[0]*q+v[1]*c]
                        if w[k]*v[k]>.05:b['v']=v=w
                        hit=True
                    p[k]=min(M-R,max(R,p[k]))
                if hit:b['r']=min(cap,R+2.6);s.snd('n',max(0,int(13-R/16)),.27)
                if s.star and math.hypot(p[0]-s.star[0],p[1]-s.star[1])<R+34:
                    X=s.star;s.star=None;s.nx=s.t+2.5;s.cut+=1;s.sh=1;b['r']=max(s.MIN+5,R*.58);b['fl']=.35;s.ev.append((s.t,'b',0,.8));s.ev.append((s.t,'l',3,.35));s.puff(X[0],X[1],b['i'],40,900)
            for x in range(len(L)):
                for y in range(x):
                    A,B=L[x],L[y]
                    if not(A['al'] and B['al']):continue
                    dx,dy=B['p'][0]-A['p'][0],B['p'][1]-A['p'][1];d=math.hypot(dx,dy);S=A['r']+B['r']
                    if 0<d<S:
                        n=(dx/d,dy/d);ma,mb=A['r']**2,B['r']**2
                        for C,g,u in ((A,-1,mb/(ma+mb)),(B,1,ma/(ma+mb))):
                            for z in (0,1):C['p'][z]+=g*n[z]*(S-d)*u
                            k=C['v'][0]*n[0]*g+C['v'][1]*n[1]*g
                            if k<0:C['v'][0]-=2*k*n[0]*g;C['v'][1]-=2*k*n[1]*g
                            e=.55 if C is (A if ma<mb else B) else .12
                            for z in (0,1):C['v'][z]+=e*g*n[z]
                            h=math.hypot(*C['v']) or 1;C['v']=[C['v'][0]/h,C['v'][1]/h]
                        key=(min(A['i'],B['i']),max(A['i'],B['i']))
                        if s.t>s.cd.get(key,0):
                            s.cd[key]=s.t+.25;w,l=(A,B) if ma>mb else (B,A);e=(.34 if len(L)>2 else .42)*l['r']**2;w['r']=min(cap,math.sqrt(w['r']**2+.8*e));l['r']=math.sqrt(l['r']**2-e);l['fl']=.25;l['kx']=.7;s.snd('n',3+s.rn.randrange(3),.5,.03);s.puff(A['p'][0]+n[0]*A['r'],A['p'][1]+n[1]*A['r'],l['i'],9,500)
                            if l['r']<s.MIN:
                                l['al']=False;w['r']=min(cap,w['r']+7);s.ko.append(s.t);s.sh=.7;s.ev.append((s.t,'b',0,1.));s.ev.append((s.t,'l',4+len(s.ko),.4));s.puff(*l['p'],l['i'],45,800)
                                if len(s.ko)==7:s.win=w['i'];s.wt=s.t;s.end=s.t+2.1;s.star=None;s.wb=w;s.ev.append((s.t,'b',0,1.2));[s.ev.append((s.t+.08+.1*q,'l',5+2*q,.45)) for q in range(6)]
        if s.star is None and s.win is None and s.t>s.nx:
            s.star=[s.rn.uniform(110,850),s.rn.uniform(110,970)]
            if any(b['al'] and math.hypot(b['p'][0]-s.star[0],b['p'][1]-s.star[1])<b['r']+90 for b in s.b):s.star=None
            else:s.nx=1e9;s.ev.append((s.t,'n',16,.2))
        if len(s.ko)==6:s.rat.append([b['r'] for b in s.b if b['al']])
        l=max((b for b in s.b if b['al']),key=lambda b:b['r'])['i']
        if s.win is None and s.t>2 and (not s.lead or s.lead[-1][1]!=l):s.lead.append((s.t,l))
    def num(s,f,b,x,y,r):text(f,str(b['i']+1),x,y,max(28,int(r*1.15)//6*6))
    def draw(s):
        f=s.bg.copy();s.sh*=.86;oy=s.OY+int(10*s.sh*math.sin(s.t*80));A=sorted((b for b in s.b if b['al']),key=lambda b:b['r'])
        cv2.rectangle(f,(s.OX-8,oy-8),(s.OX+s.AW+7,oy+s.AH+7),(225,212,205),14,AA)
        if s.star:
            x,y=s.star[0]+s.OX,s.star[1]+oy;z=52+4*math.sin(s.t*9);P=np.int32([(x+(z if k%2==0 else z*.62)*math.sin(k*math.pi/10+s.t*3),y-(z if k%2==0 else z*.62)*math.cos(k*math.pi/10+s.t*3)) for k in range(20)]);cv2.fillPoly(f,[P],(235,235,240),AA);cv2.polylines(f,[P],True,(70,60,255),6,AA);circ(f,x,y,13,(70,60,255))
        for b in A:
            b['d']+=(b['r']-b['d'])*.3;r=b['d'];x,y=b['p'][0]+s.OX,b['p'][1]+oy
            if s.win is not None:continue
            g=max(0,b['fl'])/.35;circ(f,x,y,r,RC[b['i']][0]);circ(f,x,y,r,(255,255,255),5+int(8*g));circ(f,x-r*.42,y-r*.46,r*.12,(255,255,255));s.num(f,b,x,y,r)
        if s.win is not None:
            b=s.wb;q=1-(1-min(1,(s.t-s.wt)/.8))**3;R=f[s.OY:s.OY+s.AH,s.OX:s.OX+s.AW];x=b['p'][0]+(480-b['p'][0])*q;y=b['p'][1]+(540-b['p'][1])*q;r=b['r']+(735-b['r'])*q
            T=R.copy();circ(T,x,y,r,RC[b['i']][0]);circ(T,x,y,r,(255,255,255),10);R[:]=T;text(f,str(b['i']+1),x+s.OX,y+s.OY,int(b['r']*1.15+(430-b['r']*1.15)*q)//8*8)
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=700/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*3),q[5]);n.append(q)
        s.pt=n;Y=(90,225,255)
        if s.win is None:
            text(f,'BIG EATS SMALL',CX,165,116);l=A[-1]
            if s.t<2.6:q,c='Pick a number!',Y
            elif s.t<5:q,c='Every bounce = bigger',Y
            elif s.t<7.5:q,c='Saw = cut in half',(80,80,255)
            elif len(A)==2:q,c='FINAL TWO!',(80,80,255)
            else:q,c=f'{RC[l["i"]][1]} is biggest',RC[l['i']][0]
            text(f,q,CX,295,80,c)
        else:text(f,RC[s.win][1]+' ATE THEM ALL!',CX,225,104 if len(RC[s.win][1])<5 else 77,RC[s.win][0])
        for i in range(8):
            b=next(b for b in s.b if b['i']==i);x=125+118.5*i;c=RC[i][0] if b['al'] else tuple(int(q*.3) for q in RC[i][0]);circ(f,x,412,42,c);circ(f,x,412,42,(255,255,255) if b['al'] else (110,100,100),7 if b is A[-1] else 3);text(f,str(i+1),x,412,48,(255,255,255) if b['al'] else (130,120,120))
            if not b['al']:cv2.line(f,(int(x-30),382),(int(x+30),442),(235,235,235),7,AA)
        return f
# ---- 10: strings tie you to the wall, other balls cut them, no strings = out
class Strings:
    T=32;SUB=6;RR=470;rad=40;LOCK=12.;IM=.6
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.ev=[];s.pt=[];s.sn=[];s.win=None;s.end=None;s.sim=sim;s.last=-1;s.sh=0;s.ko=[];s.min=99;s.lk=False;s.b=[]
        for i in range(4):
            a=i*math.tau/4+r.uniform(0,.9);v=r.uniform(0,math.tau);s.b.append(dict(p=[250*math.cos(a),250*math.sin(a)],v=[math.cos(v),math.sin(v)],i=i,al=True,fl=0,st=[[a+(k-2)*.3,0] for k in range(5)],low=5))
        s.ev.append((0,'n',7,.45))
        if not sim:s.bg=bg((44,30,44));s.tr=np.zeros((H,W,3),np.uint8)
    def snd(s,k,n,g,m=.04):
        if s.t-s.last>m:s.ev.append((s.t,k,n,g));s.last=s.t
    def puff(s,x,y,c,n,K):
        if not s.sim:
            for _ in range(n):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(.2,1)*K;s.pt.append([x+CX,y+CY,k*math.cos(a),k*math.sin(a),s.fx.uniform(.3,.8),c,s.fx.uniform(4,11)])
    def step(s):
        dt=1/FPS/s.SUB;R=s.rad
        for _ in range(s.SUB):
            s.t+=dt
            if s.win is not None:continue
            if not s.lk and s.t>s.LOCK:s.lk=True;s.sh=1;s.ev.append((s.t,'b',0,.9));s.ev.append((s.t,'l',2,.5))
            L=[b for b in s.b if b['al']];sp=690+13*s.t
            for b in L:
                p,v=b['p'],b['v'];b['fl']-=dt;p[0]+=v[0]*sp*dt;p[1]+=v[1]*sp*dt;d=math.hypot(*p)
                for q in b['st']:q[1]+=dt
                if d+R>s.RR and p[0]*v[0]+p[1]*v[1]>0:
                    n=(p[0]/d,p[1]/d);k=v[0]*n[0]+v[1]*n[1];v[0]-=2*k*n[0];v[1]-=2*k*n[1];b['p']=[n[0]*(s.RR-R),n[1]*(s.RR-R)];j=s.rn.uniform(-.3,.3);c,z=math.cos(j),math.sin(j);w=[v[0]*c-v[1]*z,v[0]*z+v[1]*c]
                    if w[0]*n[0]+w[1]*n[1]<-.1:b['v']=w
                    if not s.lk and len(b['st'])<9:b['st'].append([math.atan2(n[1],n[0]),0]);s.snd('n',5+b['i']*2,.32)
                    else:s.snd('n',2+b['i'],.18)
            for x in range(len(L)):
                for y in range(x):
                    A,B=L[x],L[y];dx,dy=B['p'][0]-A['p'][0],B['p'][1]-A['p'][1];d=math.hypot(dx,dy)
                    if 0<d<2*R:
                        n=(dx/d,dy/d);o=(2*R-d)/2;k=(A['v'][0]-B['v'][0])*n[0]+(A['v'][1]-B['v'][1])*n[1]
                        for C,g in ((A,-1),(B,1)):
                            for z in (0,1):C['p'][z]+=g*n[z]*o;C['v'][z]+=g*max(0,k)*n[z]
                            h=math.hypot(*C['v']) or 1;C['v']=[C['v'][0]/h,C['v'][1]/h]
                        if k>0:s.snd('n',12,.25)
            for o in L:
                for b in L:
                    if b is o or not b['al'] or not o['al']:continue
                    x0,y0=o['p']
                    for q in list(o['st']):
                        ax,ay=s.RR*math.cos(q[0]),s.RR*math.sin(q[0]);ex,ey=ax-x0,ay-y0;m=ex*ex+ey*ey
                        if m<1 or q[1]<.25 or b is o or o.get('im',0)>s.t:continue
                        u=((b['p'][0]-x0)*ex+(b['p'][1]-y0)*ey)/m
                        if not .0<u<1 or u*math.sqrt(m)<2*R:continue
                        hx,hy=x0+u*ex,y0+u*ey
                        if math.hypot(b['p'][0]-hx,b['p'][1]-hy)<R*.55 and s.t>.35:
                            o['st'].remove(q);o['fl']=.25;o['im']=s.t+s.IM;s.snd('n',14-min(9,len(o['st'])),.45,.02);s.puff(hx,hy,COL[o['i']][0],8,420)
                            if not s.sim:s.sn.append([x0,y0,hx,hy,ax,ay,s.t,o['i']])
                            if not o['st']:
                                o['al']=False;s.ko.append(s.t);s.sh=1;s.ev.append((s.t,'b',0,1.1));s.puff(*o['p'],COL[o['i']][0],70,900)
                                A=[c for c in s.b if c['al']]
                                if len(A)==1:
                                    s.win=A[0]['i'];s.wt=s.t;s.end=s.t+1.2;s.left=len(A[0]['st']);[s.ev.append((s.t+.06+.09*z,'l',5+2*z,.45)) for z in range(6)]
                                    s.puff(*A[0]['p'],COL[s.win][0],120,1100)
                                break
    def draw(s):
        f=s.bg.copy();s.sh*=.86;oy=int(10*s.sh*math.sin(s.t*80));s.tr=cv2.subtract(cv2.convertScaleAbs(s.tr,alpha=.86),(3,3,3,0))
        for b in s.b:
            if b['al']:circ(s.tr,b['p'][0]+CX,b['p'][1]+CY,s.rad*.75,tuple(int(c*.4) for c in COL[b['i']][0]))
        f=cv2.add(f,s.tr);rc=(225,212,205) if not s.lk else (70,60,255);cv2.circle(f,(CX,CY+oy),s.RR+9,rc,16,AA)
        pt=lambda x,y:(int((x+CX)*16),int((y+CY+oy)*16))
        for X in s.sn:
            q=(s.t-X[6])/.3
            if q<1:
                c=COL[X[7]][0]
                for a,b in (((X[2],X[3]),(X[0],X[1])),((X[2],X[3]),(X[4],X[5]))):cv2.line(f,pt(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q),pt(*b),c,max(2,int(8*(1-q))),AA,4)
        s.sn=[X for X in s.sn if s.t-X[6]<.3]
        for b in s.b:
            if not b['al']:continue
            c=COL[b['i']][0];c=tuple(int(z+(255-z)*.25) for z in c)
            for a,_ in b['st']:
                x,y=s.RR*math.cos(a),s.RR*math.sin(a);cv2.line(f,pt(*b['p']),pt(x,y),c,7,AA,4);circ(f,x+CX,y+CY+oy,13,c)
        for b in s.b:
            if not b['al']:continue
            x,y=b['p'][0]+CX,b['p'][1]+CY+oy;g=max(0,b['fl'])/.25;r=s.rad*(1+.2*g)
            if s.win is not None:r*=1+.9*(1-(1-min(1,(s.t-s.wt)*3))**3)
            circ(f,x,y,r,COL[b['i']][0]);circ(f,x,y,r,(255,255,255),5+int(5*g));text(f,str(len(b['st'])),x,y,50 if s.win is None else 90)
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=800/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*3),q[5]);n.append(q)
        s.pt=n;Y=(90,225,255);A=[b for b in s.b if b['al']]
        if s.win is None:
            text(f,'NO STRINGS = OUT',CX,185,104);w=min(A,key=lambda b:len(b['st']))
            if s.t<2.8:q,c='Pick a color!',Y
            elif s.t<5.5:q,c='Each bounce = +1 string',Y
            elif s.t<8:q,c='Cross a string = cut it',Y
            elif s.LOCK<s.t<s.LOCK+2.5:q,c='NO MORE NEW STRINGS!',(80,80,255)
            elif len(w['st'])==1:q,c=f'{COL[w["i"]][1]} has 1 left!',COL[w['i']][0]
            elif len(A)==2:q,c='FINAL TWO!',(80,80,255)
            else:q,c='Who hangs on?',Y
            text(f,q,CX,320,76,c)
        else:text(f,COL[s.win][1]+' WINS!',CX,250,150,COL[s.win][0])
        for b in s.b:
            x=60+245*b['i'];c=COL[b['i']][0] if b['al'] else tuple(int(q*.3) for q in COL[b['i']][0]);cv2.rectangle(f,(x,1560),(x+225,1680),c,-1);text(f,str(len(b['st'])) if b['al'] else 'OUT',x+112,1620,76,(255,255,255) if b['al'] else (150,140,140))
        return f
# ---- 11: everyone jumps on the beat, every landing cracks the floor
class Floor:
    T=34;C,RW=10,11;Z=96;OX,OY=60,500;HP=3
    def __init__(s,seed=0,sim=False):
        r=random.Random(seed);s.rn=r;s.fx=random.Random(1);s.t=0;s.ev=[];s.pt=[];s.win=None;s.end=None;s.sim=sim;s.sh=0;s.ko=[];s.hp=[[s.HP]*s.C for _ in range(s.RW)];s.gone={};s.fall=[];s.beat=0;s.warn=None;s.rows=0;s.close=0
        P=r.sample([(x,y) for x in range(s.C) for y in range(s.RW)],8);s.b=[dict(i=i,c=P[i],n=P[i],al=True,h=[r.choice((-1,0,1)),r.choice((-1,1))]) for i in range(8)];s.t0=-.2;s.D=.44;s.aim()
        s.ev.append((0,'n',5,.4));s.ev.append((.04,'n',9,.3))
        if not sim:s.bg=bg((40,26,40))
    def aim(s):
        L=[b for b in s.b if b['al']];s.rn.shuffle(L);tk=set()
        for b in L:
            O=[]
            for dx in (-2,-1,0,1,2):
                for dy in (-2,-1,0,1,2):
                    x,y=b['c'][0]+dx,b['c'][1]+dy
                    if (dx,dy)==(0,0) or abs(dx)+abs(dy)>2 or not(0<=x<s.C and 0<=y<s.RW) or (x,y) in tk:continue
                    w=1.+1.2*(dx*b['h'][0]+dy*b['h'][1]>0)
                    if s.hp[y][x]<=0:w*=.05
                    if s.warn and s.warn[0]==y:w*=.3
                    O.append((w,(x,y)))
            if O:b['n']=s.rn.choices([o[1] for o in O],[o[0] for o in O])[0]
            else:b['n']=b['c']
            tk.add(b['n']);b['h']=[b['n'][0]-b['c'][0],b['n'][1]-b['c'][1]]
    def xy(s,c):return s.OX+(c[0]+.5)*s.Z,s.OY+(c[1]+.5)*s.Z
    def puff(s,x,y,c,n,K):
        if not s.sim:
            for _ in range(n):a=s.fx.uniform(0,math.tau);k=s.fx.uniform(.2,1)*K;s.pt.append([x,y,k*math.cos(a),k*math.sin(a),s.fx.uniform(.25,.7),c,s.fx.uniform(4,11)])
    def drop(s,x,y):s.hp[y][x]=0;s.gone[(x,y)]=s.t;s.puff(*s.xy((x,y)),(200,170,170),5,300)
    def step(s):
        s.t+=1/FPS
        if s.win is not None:return
        if s.warn and s.t>s.warn[1]:
            y=s.warn[0];s.warn=None;s.rows+=1;s.sh=1;s.ev.append((s.t,'b',0,1.))
            for x in range(s.C):
                if s.hp[y][x]>0:s.drop(x,y)
        if s.warn is None and s.rows<4 and s.t>5.2+4.6*s.rows:
            O=[y for y in range(s.RW) if sum(h>0 for h in s.hp[y])>3]
            if O:s.warn=[s.rn.choice(O),s.t+1.3];s.ev.append((s.t,'l',1,.4))
        if s.t-s.t0<s.D:return
        s.t0+=s.D;s.beat+=1;s.D=max(.34,.44-.005*s.t);br=0;out=[]
        for b in s.b:
            if not b['al']:continue
            b['c']=b['n'];x,y=b['c']
            if s.hp[y][x]<=0:out.append(b)
            else:
                s.hp[y][x]-=1;s.puff(*s.xy(b['c']),RC[b['i']][0],3,260)
                if s.hp[y][x]==0:s.drop(x,y);br+=1;b['lo']=1
        m=[0,2,4,2,5,4,2,1][s.beat%8];s.ev.append((s.t,'n',5+m,.42));s.ev.append((s.t,'n',m,.3))
        if br:s.ev.append((s.t,'b',0,.22+.05*br))
        for b in out:b['al']=False;s.ko.append(s.t);s.fall.append([b['i'],*s.xy(b['c']),s.t]);s.sh=.8;s.ev.append((s.t,'b',0,.9));s.ev.append((s.t,'l',12-len(s.ko),.35))
        A=[b for b in s.b if b['al']]
        if len(A)<=1:
            s.win=A[0]['i'] if A else -1;s.wt=s.t;s.end=s.t+1.2
            if A:s.wb=A[0];[s.ev.append((s.t+.06+.09*q,'l',5+2*q,.45)) for q in range(6)];s.puff(*s.xy(A[0]['c']),RC[s.win][0],130,1000)
            return
        s.aim()
    def draw(s):
        f=s.bg.copy();s.sh*=.86;oy=int(11*s.sh*math.sin(s.t*80));hu=.62
        cv2.rectangle(f,(s.OX-10,s.OY-10+oy),(s.OX+s.Z*s.C+9,s.OY+s.Z*s.RW+9+oy),(14,9,14),-1)
        for y in range(s.RW):
            for x in range(s.C):
                X,Y=s.OX+x*s.Z,s.OY+y*s.Z+oy;h=s.hp[y][x]
                if h<=0:
                    q=(s.t-s.gone[(x,y)])/.35
                    if q<1:m=int(s.Z/2*q);k=1-q;cv2.rectangle(f,(X+4+m,Y+4+m),(X+s.Z-5-m,Y+s.Z-5-m),(int(90*k),int(70*k),int(200*k)),-1)
                    continue
                c=[(70,80,235),(70,165,245),(190,150,110)][h-1]
                if s.warn and s.warn[0]==y and (s.t-s.warn[1]+1.3)%.5<.28:c=(235,235,255)
                cv2.rectangle(f,(X+4,Y+4),(X+s.Z-5,Y+s.Z-5),c,-1);cv2.rectangle(f,(X+4,Y+4),(X+s.Z-5,Y+13),tuple(min(255,z+40) for z in c),-1)
                if h<3:
                    for a0,b0,a1,b1 in [(16,14,43,46),(43,46,35,83),(43,46,78,32)]+([(35,83,14,67),(78,32,85,69),(43,46,67,80)] if h==1 else []):cv2.line(f,(X+a0,Y+b0),(X+a1,Y+b1),(25,20,40),6,AA)
        cv2.rectangle(f,(s.OX-10,s.OY-10+oy),(s.OX+s.Z*s.C+9,s.OY+s.Z*s.RW+9+oy),(225,212,205),12,AA)
        if s.warn:
            y=s.OY+(s.warn[0]+.5)*s.Z+oy
            for x,g in ((18,1),(1062,-1)):cv2.fillPoly(f,[np.int32([(x-14*g,y-30),(x-14*g,y+30),(x+30*g,y)])],(70,60,255),AA)
        for q in s.fall:
            k=(s.t-q[3])/.55
            if k<1:r=37*(1-k);c=tuple(int(z*(1-.7*k)) for z in RC[q[0]][0]);circ(f,q[1],q[2]+oy,r,c);circ(f,q[1],q[2]+oy,r,(200,200,200),3);text(f,str(q[0]+1),q[1],q[2]+oy,max(12,int(48*(1-k))//6*6))
        u=min(1,max(0,(s.t-s.t0)/s.D));B=[]
        for b in s.b:
            if b['al'] and not(s.win is not None):
                x0,y0=s.xy(b['c']);x1,y1=s.xy(b['n']);e=u;z=math.sin(math.pi*u);B.append((x0+(x1-x0)*e,y0+(y1-y0)*e+oy,z,b))
        for x,y,z,b in B:
            o=f[max(0,int(y)-60):int(y)+70,max(0,int(x)-60):int(x)+60];m=o.copy();cv2.ellipse(f,(int(x),int(y+10)),(int(33-8*z),int(25-7*z)),0,0,360,(20,14,20),-1,AA);o[:]=cv2.addWeighted(o,.55,m,.45,0)
        for x,y,z,b in sorted(B,key=lambda q:q[1]):
            r=36+12*z;y=y-54*z;circ(f,x,y,r,RC[b['i']][0]);circ(f,x,y,r,(255,255,255),5);circ(f,x-r*.45,y-r*.5,r*.13,(255,255,255));text(f,str(b['i']+1),x,y,int(48+14*z)//4*4)
        n=[]
        for q in s.pt:
            q[0]+=q[2]/FPS;q[1]+=q[3]/FPS;q[3]+=700/FPS;q[4]-=1/FPS
            if q[4]>0:circ(f,q[0],q[1],q[6]*min(1,q[4]*3),q[5]);n.append(q)
        s.pt=n;Y=(90,225,255);A=[b for b in s.b if b['al']]
        if s.win is not None and s.win>=0:
            q=1-(1-min(1,(s.t-s.wt)*2.5))**3;x,y=s.xy(s.wb['c']);x+=(CX-x)*q;y+=(1040-y)*q;r=36+194*q;circ(f,x,y,r,RC[s.win][0]);circ(f,x,y,r,(255,255,255),10);text(f,str(s.win+1),x,y,int(54+200*q)//8*8);text(f,RC[s.win][1]+' SURVIVES!',CX,230,112 if len(RC[s.win][1])<5 else 92,RC[s.win][0])
        else:
            text(f,'THE FLOOR IS BREAKING',CX,165,80)
            if s.t<2.6:q,c='Pick a number!',Y
            elif s.t<5.2:q,c='3 landings = a hole',Y
            elif s.warn:q,c='ROW DROPS!',(80,80,255)
            elif len(A)==2:q,c='FINAL TWO!',(80,80,255)
            else:q,c=f'{len(A)} left',Y
            text(f,q,CX,290,90,c)
        for i in range(8):
            a=s.b[i]['al'];x=125+118.5*i;c=RC[i][0] if a else tuple(int(q*.3) for q in RC[i][0]);circ(f,x,412,42,c);circ(f,x,412,42,(255,255,255) if a else (110,100,100),3);text(f,str(i+1),x,412,48,(255,255,255) if a else (130,120,120))
            if not a:cv2.line(f,(int(x-30),382),(int(x+30),442),(235,235,235),7,AA)
        return f
def pick(cls,n=120):
    out=[]
    for z in range(n):
        o=cls(z,True);N=int(o.T*FPS)
        for _ in range(N):
            o.step()
            if o.win is not None:break
        if o.win is None:continue
        if cls is Race:out.append((round(o.wt,1),z,o.win+1,round(o.gap),len(o.ch),[round(o.wt-c,1) for c in o.ch[-3:]]))
        elif cls is Takeover:w=[k if o.win else o.N-k for k in o.hist];out.append((min(w),z,'t',round(o.wt,1),'win',COL[o.win][1],'low at',round(w.index(min(w))/FPS,1)))
        elif cls is Strings:out.append((round(o.wt,1),z,COL[o.win][1],'ko',[round(x,1) for x in o.ko],'strings left',o.left))
        elif cls is Floor:
            if o.win>=0:out.append((round(o.wt,1),z,o.win+1,'ko',[round(x,1) for x in o.ko],'holes',sum(h<=0 for q in o.hp for h in q)))
        elif cls is Dig:out.append((round(o.LIM+o.GO-o.wt,2) if o.win else 99,z,'bricks',o.n,'balls',len(o.b)))
        elif cls is Hundred:
            k=next(i for i,h in enumerate(o.hist) if h[1]==1);a=[next(i for i,h in enumerate(o.hist) if h[0]<=m)/FPS for m in (50,10,5,3,2)];out.append((round(o.wt,1),z,COL[o.win][1],'one colour left',round(o.wt-k/FPS,1),'s before end; 50/10/5/3/2 left at',[round(x,1) for x in a]))
        elif cls is Grow:out.append((round(o.wt,1),z,o.win+1,'ko',[round(x,1) for x in o.ko],'cuts',o.cut,'loser/winner 3 s before end',(lambda q:round(min(q[-180])/max(q[-180]),2) if len(q)>180 else 0)(o.rat),'lead',[(round(a,1),b+1) for a,b in o.lead[-3:]],len(o.lead)))
        else:
            q=sorted(o.pc)[::-1];out.append((round(q[0]-q[1],2),z,[round(c,1) for c in o.pc],o.stars,len(o.lead),[(round(a,1),b) for a,b in o.lead[-3:]]))
    return sorted(out)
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
    if sys.argv[1]=='pick':
        for q in pick({'race':Race,'paint':Paint,'takeover':Takeover,'dig':Dig,'hundred':Hundred,'grow':Grow,'strings':Strings,'floor':Floor}[n],int(sys.argv[3])):print(*q)
        sys.exit()
    z=int(sys.argv[3]);o={'race':lambda:Race(z),'paint':lambda:Paint(z),'takeover':lambda:Takeover(z),'dig':lambda:Dig(z),'hundred':lambda:Hundred(z),'grow':lambda:Grow(z),'strings':lambda:Strings(z),'floor':lambda:Floor(z),'split':Split,'last':lambda:Last(z),'escape':lambda:Escape(z)}[n]()
    N=int(o.T*FPS)
    if sys.argv[1]=='still':
        ims=[];w=[float(q) for q in sys.argv[4:]]
        for i in range(N):
            o.step();f=o.draw() if any(0<=q-i/FPS<.35 for q in w) else None
            if any(abs(q-i/FPS)<.5/FPS for q in w):ims.append(cv2.resize(f,(405,720),interpolation=cv2.INTER_AREA))
        cv2.imwrite(n+'.jpg',np.hstack(ims));print(n,len(getattr(o,'p',[])),getattr(o,'bt',None))
    else:
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p {n}.v.mp4'.split(),stdin=subprocess.PIPE)
        k=0
        for i in range(N):
            o.step();p.stdin.write(cv2.cvtColor(o.draw(),cv2.COLOR_BGR2RGB).tobytes());k+=1
            if getattr(o,'end',None) and o.t>=o.end:break
        N=k;p.stdin.close();assert p.wait()==0;audio(n,o.ev,N/FPS)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{n}.v.mp4','-i',f'{n}.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[4]],check=True)
