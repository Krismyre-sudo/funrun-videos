"""Regn på vindu foran en ekte by. Dråpene kan BARE bevege seg nedover (vy >= 0).
Bruk: python3 regnvindu.py bilde.jpg ut.mp4 [sekunder] [frø]   |   python3 regnvindu.py bilde.jpg still.jpg 0 [frø]"""
import sys,subprocess,numpy as np,cv2
from scipy.signal import butter,sosfilt
W,H,FPS=1080,1920,30
src,out=sys.argv[1:3];T=float(sys.argv[3]) if len(sys.argv)>3 else 30;seed=int(sys.argv[4]) if len(sys.argv)>4 else 1
R=np.random.default_rng(seed)
im=cv2.imread(src);M=1.05;PX=float(sys.argv[5]) if len(sys.argv)>5 else .5;LYS=float(sys.argv[6]) if len(sys.argv)>6 else .76   # PX: utsnitt 0=venstre 1=høyre, LYS: lavere = lysere by
k=max(W*M/im.shape[1],H*M/im.shape[0]);im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
y0=(im.shape[0]-int(H*M))//2;x0=int((im.shape[1]-int(W*M))*PX);im=im[y0:y0+int(H*M),x0:x0+int(W*M)].astype(np.float32)/255
im=im**LYS;drop=None
def glow(a,s):
    hi=np.maximum(a-.45,0);return a+.9*cv2.GaussianBlur(hi,(0,0),s)
near=glow(cv2.GaussianBlur(im,(0,0),.7),10)       # klar rute: byen er tydelig
fog=glow(cv2.GaussianBlur(im,(0,0),1.7),14)*.98+.006   # dugget rute: litt mykere
sharp=np.clip(im*1.35,0,1.4)
drop=glow(cv2.GaussianBlur(sharp,(0,0),4),10)*.92
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
# stående dråper
N=2600
def newdrops(n):
    r=np.clip(R.lognormal(1.25,.55,n),1.6,15);return np.c_[R.uniform(0,W,n),R.uniform(0,H,n),r,R.uniform(.9,1.25,n)]
D=newdrops(N)
OX=np.zeros((H,W),np.float32);OY=OX.copy();A=OX.copy();S=OX.copy()
def stamp(L,x,y,r,asp,clip=None,tail=0.):
    ox,oy,a,s=L;ry=r*asp;top=ry*(1+tail)
    xa,xb=int(max(0,x-r-1)),int(min(W,x+r+2));ya,yb=int(max(0,y-top-1)),int(min(H,y+ry+2))
    if clip:xa,xb,ya,yb=max(xa,clip[0]),min(xb,clip[1]),max(ya,clip[2]),min(yb,clip[3])
    if xa>=xb or ya>=yb:return
    v=(YY[ya:yb,xa:xb]-y);v=np.where(v<0,v/top,v/ry);u=(XX[ya:yb,xa:xb]-x)/r
    if tail:u=u/np.clip(1-.42*np.clip(-v,0,1)**1.1,.3,1)+.10*np.sin(v*3+x*.05)
    elif r>4:u=u+.16*np.sin(v*2.2+x);v=v*(1+.13*np.sin(u*2+y))
    d=np.sqrt(u*u+v*v);m=np.clip((1-d)*r*.8,0,1)
    if m.max()<=0:return
    g=np.minimum(d,1)**2;amp=70+7*min(r,30)
    q=(slice(ya,yb),slice(xa,xb));w=m
    ox[q]=ox[q]*(1-w)-u*amp*(.5+.5*g)*w;oy[q]=oy[q]*(1-w)-v*amp*1.35*(.5+.5*g)*w
    sh=1.05-.62*g*g+.30*g*v                      # mørk kant, lysere nederst
    hl=np.exp(-(((u+.35)/.2)**2+((v+.45)/.16)**2))*(.5 if r>5 else .2)
    s[q]=s[q]*(1-w)+(sh+hl)*w;a[q]=np.maximum(a[q],m)
L=(OX,OY,A,S)
for d in D:stamp(L,*d)
def wipe(idx):
    global D
    b=D[idx];D=np.delete(D,idx,0)
    for x,y,r,q in b:
        c=(int(max(0,x-r-2)),int(min(W,x+r+3)),int(max(0,y-r*q-2)),int(min(H,y+r*q+3)))
        for l in L:l[c[2]:c[3],c[0]:c[1]]=0
        n=(np.abs(D[:,0]-x)<r+D[:,2]+4)&(np.abs(D[:,1]-y)<(r+D[:,2])*1.3+4)
        for e in D[n]:stamp(L,*e,clip=c)
def add(x,y,r,q=1.05):
    global D
    if 0<=x<W and 0<=y<H:D=np.vstack([D,[x,y,r,q]]);stamp(L,x,y,r,q)
clear=np.zeros((H,W),np.float32)
runs=[]   # x,y,r,vy,mål,neste fase,slyng,siste spor
def spawn(y=None):runs.append(dict(x=R.uniform(20,W-20),y=R.uniform(-60,H*.75) if y is None else y,r=R.uniform(9,17),v=0.,g=R.uniform(120,520),t=R.uniform(.1,1.),p=R.uniform(0,6.3),l=0.))
for _ in range(16):spawn()
def step(dt,t):
    global clear
    clear*=np.float32(1-dt*.30)
    if R.random()<dt*7:spawn(R.uniform(-40,H*.35))
    if R.random()<dt*2:spawn(R.uniform(0,H*.7))
    for q in runs:
        q['t']-=dt
        if q['t']<=0:
            stop=R.random()<.32;q['g']=R.uniform(4,25) if stop else R.uniform(160,620)*(q['r']/13)**.7;q['t']=R.uniform(.15,.7) if stop else R.uniform(.3,1.4)
        q['v']+=(q['g']-q['v'])*min(1,dt*5);dy=max(0.,q['v']*dt);oy=q['y'];ox=q['x']
        q['y']+=dy;q['x']+=np.sin(q['y']*.021+q['p'])*dy*.13+R.normal(0,.05)*dy*.4
        cv2.line(clear,(int(ox),int(oy)),(int(q['x']),int(q['y'])),1.,max(2,int(q['r']*1.35)),cv2.LINE_AA)
        hit=np.where((np.abs(D[:,0]-q['x'])<q['r']*.9+D[:,2]*.6)&(D[:,1]>oy-q['r'])&(D[:,1]<q['y']+q['r']*1.1+D[:,2]*.5))[0]
        if len(hit):q['r']=min(25,(q['r']**3+.35*(D[hit,2]**3).sum())**(1/3));wipe(hit)
        q['l']+=dy
        if q['l']>R.uniform(26,90) and q['r']>6:
            q['l']=0;rr=R.uniform(1.6,min(5.2,q['r']*.36));add(q['x']+R.normal(0,2),q['y']-q['r']*2.4,rr,1.25);q['r']=(q['r']**3-rr**3*1.2)**(1/3)
    # to løpere som møtes blir én
    runs.sort(key=lambda q:-q['y']);i=0
    while i<len(runs):
        a=runs[i];j=i+1
        while j<len(runs):
            b=runs[j]
            if abs(a['x']-b['x'])<(a['r']+b['r'])*.8 and abs(a['y']-b['y'])<(a['r']+b['r']):
                a['r']=min(26,(a['r']**3+b['r']**3)**(1/3));a['g']=520;runs.pop(j)
            else:j+=1
        i+=1
    runs[:]=[q for q in runs if q['y']<H+80]
    for _ in range(R.poisson(dt*330)):
        if len(D)<N*1.15:
            e=newdrops(1)[0];e[2]=min(e[2],9);add(*e)
# regn ute, faller nedover
rs=np.c_[R.uniform(-100,W+100,260),R.uniform(0,H,260),R.uniform(1500,2600,260),R.uniform(.25,1,260)]
def outside(dt):
    rs[:,1]+=rs[:,2]*dt;rs[:,0]-=rs[:,2]*dt*.06;o=rs[:,1]>H+80;rs[o,1]=-80;rs[o,0]=R.uniform(-60,W+100,o.sum())
    l=np.zeros((H//2,W//2),np.float32)
    for x,y,v,b in rs:cv2.line(l,(int(x/2),int(y/2)),(int((x+v*.0022)/2),int((y-v*.036)/2)),float(b),1,cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(l,(0,0),.8),(W,H))[...,None]*np.array([.17,.155,.145],np.float32)
vig=(1-.28*np.clip(((XX/W-.5)**2+(YY/H-.5)**2)*2,0,1))[...,None]
def frame(t,dt):
    z=1.045-.035*t/max(T,30);cx,cy=im.shape[1]/2,im.shape[0]/2
    def cam(a,dx=0,dy=0):
        return cv2.remap(a,(XX-W/2+dx)*z+cx,(YY-H/2+dy)*z+cy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    c=cv2.GaussianBlur(clear,(0,0),1.8)[...,None];c=np.clip(c,0,1)
    f=cam(fog)*(1-c)+cam(near)*c+outside(dt)
    gx=cv2.Sobel(c[...,0],cv2.CV_32F,1,0,ksize=5)/26            # vannsporet bryter lyset i kantene
    wet=cam(near,gx*13,c[...,0]*4);e=np.minimum(np.abs(gx),1)[...,None]
    f=f*(1-c)+wet*c;f=f*(1+.20*np.clip(-gx,-1,1)[...,None])+e*.035
    F=tuple(l.copy() for l in L)
    for q in runs:stamp(F,q['x'],q['y'],q['r'],1.12,tail=min(.75,.15+q['v']/800))
    ox,oy,a,s=F
    # snudd bybilde inne i dråpen, slik ekte dråper gjør
    g=cam(drop,ox*1.0,oy*1.0)
    g=(g*.95+.035)*s[...,None];a=a[...,None]
    f=(f*(1-a)+g*a)*vig
    return (np.clip(f,0,1)*255+R.random((H,W,1))*.9).astype(np.uint8)
dt=1/FPS
for i in range(FPS*9):step(dt,0)     # ruta er våt fra første bilde
if T==0:
    cv2.imwrite(out,frame(0,dt));sys.exit()
def audio(p):
    sr=44100;n=int(T*sr);x=np.zeros((n,2))
    for c in range(2):
        w=R.normal(0,1,n)
        b=lambda lo,hi,g:sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),w)*g
        x[:,c]=b(90,420,.5)+b(400,1700,.55)+b(1700,5200,.25)
    x*=(1+.12*np.sin(np.arange(n)/sr*.42)+.07*np.sin(np.arange(n)/sr*1.1))[:,None]
    for _ in range(int(T*34)):                   # trommer på glasset
        i=R.integers(0,n-4000);m=3500;tt=np.arange(m)/sr;f=R.uniform(700,2600);g=R.lognormal(-2.1,.6)
        s=(np.sin(2*np.pi*f*tt*(1-tt*2))*np.exp(-tt*R.uniform(140,320))+R.normal(0,.4,m)*np.exp(-tt*600))*g;pn=R.uniform(.25,.75)
        x[i:i+m,0]+=s*(1-pn);x[i:i+m,1]+=s*pn
    x/=np.sqrt((x**2).mean());x*=.16;x=np.tanh(x*1.5)/1.5
    e=np.ones(n);k=int(.25*sr);e[:k]=np.linspace(0,1,k);e[-k:]=np.linspace(1,0,k);x*=e[:,None]
    import scipy.io.wavfile as wf;wf.write(p,sr,(x*32767).astype(np.int16))
wav=out+'.wav';audio(wav)
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-preset','medium','-crf','19','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(int(T*FPS)):
    t0=[(id(q),q['y']) for q in runs];step(dt,i*dt);P.stdin.write(frame(i*dt,dt).tobytes())
    now={id(q):q['y'] for q in runs}
    assert all(now.get(a,1e9)>=y-1e-6 for a,y in t0),'dråpe gikk oppover'
P.stdin.close();P.wait()
