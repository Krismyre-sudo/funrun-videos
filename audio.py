"""python3 audio.py <ep> <dur>  -> out/<ep>.wav + out/<ep>.env.js"""
import numpy as np,json,sys,os,subprocess,soundfile as sf
ep,D=sys.argv[1],float(sys.argv[2]);J=json.load(open(f'eps/{ep}.json'));sr=44100;n=int(sr*D);L=np.zeros(n+sr*8);rng=np.random.default_rng(3);os.makedirs('out/v',exist_ok=True)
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
def steps(a,b,g=.22):
    t=a
    while t<b:add(ns(.09,150,1800,40),t,g);t+=np.pi/15

def ding(t):
    x=T(1.2);add((np.sin(2*np.pi*1318*x)+.5*np.sin(2*np.pi*2637*x))*np.exp(-4*x),t,.22);add(np.sin(2*np.pi*1046*x)*np.exp(-4*x),t+.16,.18)
def buzz(t,d,g=.25):
    x=T(d);add(np.sign(np.sin(2*np.pi*100*x))*(rng.random(int(d*18)+2).repeat(int(sr/18)+1)[:len(x)]>.45)*g*.4,t)
def rumble(t,d,g=.5):
    x=lp(rng.standard_normal(int(d*sr)),90);add(x/abs(x).max()*g*np.minimum(1,T(d)/.2)*np.minimum(1,(d-T(d))/.2),t)
def slide(t,d,g=.35):
    x=bp(rng.standard_normal(int(d*sr)),200,1800);add(x/abs(x).max()*np.sin(np.pi*T(d)/d)*g,t);add(swp(120,60,.2,14),t+d,.6)
def zap(t):add(ns(.18,1500,9000,18),t,.35);add(np.sign(np.sin(2*np.pi*90*T(.15)))*.12,t)
def heart(a,b,bpm=90,g=.6):
    t=a
    while t<b:add(swp(70,40,.16,16),t,g);add(swp(60,38,.16,18),t+.17,g*.7);t+=60/bpm
def sting(t,g=.5):
    x=T(1.4);add(sum(np.sin(2*np.pi*f*x*(1+.004*np.sin(35*x)))+.4*np.sin(4*np.pi*f*x) for f in(311,329,466,493))*np.exp(-2.6*x)*g/5,t);boom(t,g)
def whoosh(t,d=.5,g=.4):
    x=bp(rng.standard_normal(int(d*sr)),300,4000);add(x/abs(x).max()*np.sin(np.pi*T(d)/d)**2*g,t)
def thud(t,g=.6):add(swp(170,60,.25,12,.3),t,g)
def crackle(a,b):
    t=a
    while t<b:crack(t);t+=.1+rng.random()*.25
def _crack(t):crack(t)
def TICK(a,b,r=2,g=.5):
    t=a;k=0
    while t<b-.02:add(ns(.05,1800 if k%2 else 1200,7000,90),t,g);add(swp(900 if k%2 else 700,500,.05,60),t,g*.5);t+=1/r;k+=1
FX=dict(TICK=TICK,boom=boom,pop=pop,crack=crack,roar=roar,drone=drone,riser=riser,steps=steps,drums=drums,ding=ding,buzz=buzz,rumble=rumble,slide=slide,zap=zap,heart=heart,sting=sting,whoosh=whoosh,thud=thud,crackle=crackle)
for name,*a in J['sfx']:FX[name](*a)
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.int8.onnx','voices-v1.0.bin');vx=np.zeros(n+sr*3);env={};nf=int(D*30)+2;ls=J['lines'];text=[]
for i,(t0,c,tx,sp) in enumerate(ls):
    vo,p=J['voices'][c];x,r0=k.create(tx,voice=vo,speed=sp,lang='en-us');f=f'out/v/{ep}_{i}.wav';sf.write('out/v/r.wav',x,r0);tp=1/p**(.6 if p>1 else .8)
    subprocess.run(['ffmpeg','-v','error','-y','-i','out/v/r.wav','-af',f'asetrate={int(r0*p)},aresample=44100,atempo={max(.5,tp):.3f}',f],check=True)
    v,_=sf.read(f);a=np.where(abs(v)>.02*abs(v).max())[0];v=v[max(0,a[0]-300):a[-1]+1500];d=len(v)/sr
    nx=ls[i+1][0] if i+1<len(ls) else D;print(f'{t0:6.2f} {d:.2f}s {c} {tx}',f'  <-- OVERLAPS next by {t0+d-nx:.2f}s' if t0+d>nx+.05 else '')
    rms=np.sqrt(np.convolve(v*v,np.ones(882)/882,'same'));v=np.tanh(v*(.17/np.sqrt(np.mean(v[rms>.15*rms.max()]**2)))*1.6)/1.25;mx=rms.max()
    if c in J.get('reverb',[]):
        z=np.concatenate([v,np.zeros(sr)]);w=z.copy()
        for dl,g in((3100,.25),(7300,.14),(13000,.08)):w[dl:]+=z[:-dl]*g
        v=w
    a=int(t0*sr);m=min(len(v),len(vx)-a);vx[a:a+m]+=v[:m];e=env.setdefault(c,[-1]*nf)
    for q in range(int(t0*30),min(nf,int((t0+len(rms)/sr)*30)+1)):e[q]=round(float(min(1,rms[min(max(int((q/30-t0+.02)*sr),0),len(rms)-1)]/mx*1.15)),2)
vx=vx[:n];act=np.convolve((abs(vx)>.02).astype(float),np.ones(6000)/6000,'same').clip(0,.25)*4
y=np.tanh(L[:n]*1.15);y=y*(1-.62*act)*.6+vx*1.15;y[-2500:]*=np.linspace(1,0,2500);y*=.89/abs(y).max()
sf.write(f'out/{ep}.wav',y,sr);open(f'out/{ep}.env.js','w').write('window.ENV='+json.dumps(env))
