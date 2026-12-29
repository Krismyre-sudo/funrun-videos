import numpy as np,wave
sr=44100;D=float(__import__('sys').argv[2]);EP=__import__('sys').argv[1];n=int(sr*D);L=np.zeros(n+sr*3);rng=np.random.default_rng(3)
def add(x,t,g=1.):
    i=int(t*sr);L[i:i+len(x)]+=x*g
T=lambda d:np.arange(int(d*sr))/sr
def swp(f0,f1,d,dec=6,h=0):
    t=T(d);f=f0*(f1/f0)**(t/d);p=2*np.pi*np.cumsum(f)/sr;x=np.sin(p)+h*np.sin(2*p)+h*.5*np.sin(3*p);return x*np.exp(-dec*t)*np.minimum(1,t/.004)
def lp(x,fc):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(f/fc)**4),len(x))
def bp(x,a,b):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);X[(f<a)|(f>b)]=0;return np.fft.irfft(X,len(x))
def ns(d,a,b,dec):
    x=bp(rng.standard_normal(int(d*sr)),a,b);x/=abs(x).max();return x*np.exp(-dec*T(d))
def boom(t,g=1): add(swp(110,36,.7,5),t,g);add(ns(.5,40,500,9),t,g*.6)
def voice(t,d,f0,f1,vow,g=.5,trem=0):
    F={'a':(800,1200,2600),'o':(450,800,2500),'m':(250,900,2200),'e':(500,1800,2500),'i':(300,2300,3000)}
    tt=T(d);f=f0*(f1/f0)**(tt/d)*(1+.02*np.sin(2*np.pi*6*tt)+trem*np.sin(2*np.pi*13*tt));p=np.cumsum(f)/sr;src=2*(p%1)-1
    X=np.fft.rfft(src);fr=np.fft.rfftfreq(len(src),1/sr);H=sum(k/(1+((fr-c)/w)**2) for c,w,k in zip(F[vow],(90,130,200),(1,.7,.35)));x=np.fft.irfft(X*H,len(src));x/=abs(x).max();e=np.minimum(1,np.minimum(tt/.025,(d-tt)/.06));add(x*e,t,g)
def voice(*a,**k):pass
def mar(t,m,g=.16):
    f=440*2**((m-69)/12);x=T(.35);add((np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*4*f*x)*np.exp(-20*x))*np.exp(-10*x),t,g)
def drums(a,b,bpm,g=.35,mel=True):
    s=60/bpm/2;k=0;t=a
    sc=[57,64,60,64,62,67,64,60, 57,64,60,69,67,64,62,60]
    while t<b-.03:
        if k%4==0:add(swp(130,48,.25,12),t,g*1.2)
        if k%4==2:add(swp(260,150,.16,18,.3),t,g*.7)
        if k%2:add(ns(.05,5000,12000,60),t,g*.25)
        if mel:mar(t,sc[k%16]+12,g*.38);
        if mel and k%4==0:mar(t,sc[k%16]-12,g*.6)
        t+=s;k+=1

def roar(t0,g=1.,d=1.15):
    t=T(d);x=np.sign(np.sin(2*np.pi*np.cumsum(75+25*np.sin(np.pi*t/d)+12*rng.standard_normal(len(t)).cumsum()*.002)/sr))*.5+rng.standard_normal(len(t))*.7
    x=lp(x,1100)*(1+.5*np.sin(2*np.pi*27*t));x/=abs(x).max();x*=np.minimum(1,t/.08)*np.minimum(1,(d-t)/.35);add(x,t0,g)
def drone(a,b,g=.3):
    t=T(b-a);x=sum(np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*.7*t)) for f in(55,58.3,82.4,110.5));add(x*g/4*np.minimum(1,t/.4)*np.minimum(1,(b-a-t)/.1)*(t/(b-a))**.6*2,a)
def riser(a,b,g=.35):
    t=T(b-a);x=bp(rng.standard_normal(len(t)),600,6000);add(x/abs(x).max()*(t/(b-a))**2.5*g,a);add(np.sin(2*np.pi*np.cumsum(120*(5**(t/(b-a))))/sr)*(t/(b-a))**2*g*.6,a)
def pop(t0):
    add(swp(220,1300,.13,6,.2),t0,.8);add(ns(.3,800,10000,14),t0,.7);boom(t0,.5)
def crack(*ts):
    for t in ts:add(ns(.07,1500,9000,60),t,.55);add(swp(900,300,.05,50),t,.25)
def pip(t,g=.4):voice(t,.12,650,950,'i',g);voice(t+.2,.18,700,1100,'i',g)
def steps(a,b,g=.22):
    t=a
    while t<b:add(ns(.09,150,1800,40),t,g);t+=np.pi/15
if EP=='1':
    drums(0,4.7,150);drums(9.75,11.5,120,.25);drums(13.7,15.6,190,.5)
    for a,b in((0,2.2),(13.7,15.95)):
        t=a+.05
        while t<b:add(ns(.09,150,1800,40),t,.22);t+=np.pi/15
    voice(.15,.22,170,210,'o');voice(.38,.2,200,190,'o');voice(.6,.5,230,150,'o',.55)
    add(swp(180,70,.3,10,.3),2.3,.5)
    for t in(2.45,2.85):voice(t,.12,150,190,'m',.35);voice(t+.11,.2,200,150,'a',.45)
    voice(3.6,.3,190,300,'e',.45);voice(3.95,.4,300,180,'e',.45)
    for i in range(16):add(ns(.03,300,2500,90),5.05+i*.115,.14+.012*i)
    for t in(5.3,5.6,5.85,6.15,6.4,6.6,6.75):add(ns(.07,1500,9000,60),t,.55);add(swp(900,300,.05,50),t,.25)
    voice(6.08,.45,150,330,'a',.5)
    t=T(.6);add(bp(rng.standard_normal(len(t)),300,3000)*(t/.6)**2*.25,6.4)
    add(swp(220,1300,.13,6,.2),7,.8);add(ns(.3,800,10000,14),7,.7);boom(7,.6)
    voice(7.95,.14,620,900,'i',.35);voice(8.2,.22,650,1050,'i',.4);voice(7.12,.5,420,260,'a',.3,.04)
    add(swp(300,1000,.5,2),9.12,.25);add(swp(170,70,.3,9,.4),9.72,.7)
    for t in(9.74,9.98):voice(t,.08,560,600,'m',.35);voice(t+.08,.15,700,620,'a',.5)
    voice(10.55,.6,260,170,'o',.45);[mar(10.55+i*.07,m,.2) for i,m in enumerate((72,76,79,84))]
    for t,g in((11.55,.6),(12.05,.85),(12.55,1.1)):boom(t,g)
    d=1.15;t=T(d);x=np.sign(np.sin(2*np.pi*np.cumsum(75+25*np.sin(np.pi*t/d)+12*rng.standard_normal(len(t)).cumsum()*.002)/sr))*.5+rng.standard_normal(len(t))*.7
    x=lp(x,1100)*(1+.5*np.sin(2*np.pi*27*t));x/=abs(x).max();x*=np.minimum(1,t/.08)*np.minimum(1,(d-t)/.35);add(x,12.72,1.0);pass
    voice(13.85,1.7,420,330,'o',.55,.05)
    for t in np.arange(14,15.6,.42):boom(t,.45)
    
    
    add(ns(.45,400,3500,5),15.95,.6);voice(16.05,.9,230,480,'o',.55,.03)
    for i in range(6):add(ns(.05,800,5000,50),16.2+i*.13,.25)
    add(swp(900,250,1.0,1.5),16.1,.18)
    for t in(16.95,17.2,17.4):boom(t,.9)
    roar(16.95,1.,.75);drone(17.4,19.2,.4);riser(18.1,19.05,.4);boom(19.02,1.0)
else:
    
    roar(0,.9,1.0);drone(0,1.9,.4);voice(.1,1.2,330,300,'o',.5,.06)
    t=T(.85);x=lp(rng.standard_normal(len(t)),900);x/=abs(x).max();add(x*np.sin(np.pi*t/.85)*(1+.6*np.sin(2*np.pi*22*t)),2.35,.7);add(swp(180,700,.8,1),2.35,.35);pip(2.7,.25)
    voice(3.45,.45,150,340,'a',.5)
    drums(4.3,7,132,.22)
    for t,g in((4.65,.6),(5.15,.8),(5.75,1.1)):boom(t,g);add(swp(300,120,.2,14,.3),t,.4)
    voice(6.3,.35,240,200,'o',.4);voice(6.65,.3,200,130,'o',.4)
    drums(7,9.1,150,.3)
    for t,f in((7.12,130),(7.32,150),(7.55,110)):voice(t,.17,f,f*.9,'a',.6)
    for t in np.arange(7.3,9.2,.45):boom(t,.35)
    voice(8.02,.8,260,420,'e',.55,.04)
    drums(9.2,12.1,140,.22)
    crack(9.4,9.65,9.85,10.35,10.6,10.8);pop(10.1);pip(10.3);pop(11.0);pip(11.2);pip(11.6,.3)
    voice(12.0,.45,220,330,'a',.4)
    drone(12.6,15.55,.6)
    for t in(12.8,12.95,13.6,13.75,14.3,14.45,14.9,15.05,15.35,15.47):add(swp(75,45,.18,14),t,.9)
    crack(13.1,13.5,13.8,14.1,14.4,14.7);voice(13.0,.3,280,250,'m',.25,.08);riser(14.2,15.54,.5)
    pop(15.55);roar(15.6,.35,.6);drone(15.6,18.9,.6);voice(16.4,.9,300,520,'a',.45,.06);riser(16.2,17.2,.35);boom(17.2,1.0);boom(18.6,1.1)
y=L[:n];y=np.tanh(y*1.15)
import json,soundfile as sf
ls=json.load(open('lines.json'))[EP];vx=np.zeros(n+sr*2);env={}
nf=int(D*30)+1
for i,(t0,c,tx) in enumerate(ls):
    v,_=sf.read(f'v/{EP}_{i}.wav');rms=np.sqrt(np.convolve(v*v,np.ones(882)/882,'same'));v=v*(.17/np.sqrt(np.mean(v[rms>.03]**2)));v=np.tanh(v*1.6)/1.25;a=int(t0*sr)
    if c=='X':
        z=np.concatenate([v,np.zeros(sr)]);w_=z.copy()
        for dl,g in((3100,.5),(7300,.35),(13000,.25)):w_[dl:]+=z[:-dl]*g
        v=w_*1.2
    m=min(len(v),len(vx)-a);vx[a:a+m]+=v[:m];e=env.setdefault(c,[-1]*nf);mx=rms.max()
    for f in range(int(t0*30),min(nf,int((t0+len(rms)/sr)*30)+1)):
        q=int((f/30-t0+.02)*sr);e[f]=round(float(min(1,rms[min(max(q,0),len(rms)-1)]/mx*1.15)),2)
vx=vx[:n];act=np.convolve((abs(vx)>.02).astype(float),np.ones(6000)/6000,'same').clip(0,.25)*4
y=y*(1-.62*act)*.6+vx*1.15
open(f'env{EP}.js','w').write('window.ENV='+json.dumps(env));y[-2500:]*=np.linspace(1,0,2500);y*=.89/abs(y).max()
w=wave.open(f'a{EP}.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((y*32767).astype('<i2').tobytes())
