"""Regn over EKTE video av bølger. Bruk: python3 bolgeregn.py klipp.mp4 ut.mp4 start sekunder x(0-1) [still-tid]"""
import sys,subprocess,numpy as np,cv2
from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d as gf
W,H,FPS=1080,1920,30;src,out=sys.argv[1:3];st,T,px=map(float,sys.argv[3:6]);still=len(sys.argv)>6
R=np.random.default_rng(4)
if still:st+=float(sys.argv[6])
# nederste 1920 av 2160 linjer: mer hav, mindre himmel
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(st),'-i',src,'-t',str(T),'-vf',f'fps={FPS},crop=1080:1920:(iw-1080)*{px}:ih-1920','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
Y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
layers=[(520,1700,2300,.030,1,.10),(230,2600,3500,.036,1,.15),(40,3600,4700,.042,3,.07)]
S=[np.c_[R.uniform(-50,W+250,n),R.uniform(0,H,n),R.uniform(a,b,n),R.uniform(.4,1,n)] for n,a,b,*_ in layers]
yy,xx=np.mgrid[0:H,0:W];vig=(1-.30*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2,0,1))[...,None].astype(np.float32)
def grade(f):
    f=f.astype(np.float32)/255;g=f.mean(2,keepdims=True)
    f=g+(f-g)*.75;f=np.clip(f,0,1)**1.75
    f=f*np.array([.98,.86,.76],np.float32)*(.60+.28*Y)      # kaldt og mørkt, himmelen mørkest
    return f+.012
def rain(f):
    for s,(n,a,b,l,w,g) in zip(S,layers):
        s[:,1]+=s[:,2]/FPS;s[:,0]-=s[:,2]*.10/FPS;o=s[:,1]>H+150;s[o,1]=R.uniform(-160,-10,o.sum());s[o,0]=R.uniform(-30,W+260,o.sum())
        m=np.zeros((H,W),np.uint8)
        for x,y,v,k in s:cv2.line(m,(int(x),int(y)),(int(x+v*l*.10),int(y-v*l)),int(255*k),w,cv2.LINE_AA)
        f=f+cv2.GaussianBlur(m,(0,0),.7+.5*w)[...,None].astype(np.float32)/255*g*np.array([1,.96,.92],np.float32)
    return f
def nxt():
    b=p.stdout.read(W*H*3);return np.frombuffer(b,np.uint8).reshape(H,W,3) if len(b)==W*H*3 else None
fin=lambda f:(np.clip(rain(grade(f))*vig,0,1)*255+R.random((H,W,1))*.9).astype(np.uint8)
if still:
    f=nxt();p.kill();cv2.imwrite(out,fin(f));sys.exit()
q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','20','-maxrate','16M','-bufsize','32M','-pix_fmt','yuv420p',out+'.v.mp4'],stdin=subprocess.PIPE)
E=[]
while (f:=nxt()) is not None:
    g=cv2.resize(f[H//2:],(135,120),interpolation=cv2.INTER_AREA).mean(2);E.append((g>200).mean());q.stdin.write(fin(f).tobytes())
q.stdin.close();q.wait();N=len(E);T=N/FPS
# lyd: brus som følger mengden hvitt skum i bildet, pluss regn
e=gf(np.array(E),9);e=(e-e.min())/(e.max()-e.min()+1e-6);sr=44100;n=int(T*sr);env=np.interp(np.arange(n)/sr,np.arange(N)/FPS,e)
x=np.zeros((n,2));bp=lambda w,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),w)
low=R.normal(0,1,n)
for c in range(2):
    w=low*.6+R.normal(0,1,n)*.8;r=R.normal(0,1,n)
    x[:,c]=bp(w,45,260)*(.7+1.5*env)+bp(w,260,1300)*(.18+.75*env**1.3)+bp(w,1300,4500)*(.03+.22*env**1.7)+bp(r,900,6500)*.12
x/=np.sqrt((x**2).mean());x=np.tanh(x*.16*1.3)/1.3
k=int(.2*sr);z=np.ones(n);z[:k]=np.linspace(0,1,k);z[-k:]=np.linspace(1,0,k)
import scipy.io.wavfile as wf;wf.write(out+'.wav',sr,(x*z[:,None]*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.v.mp4','-i',out+'.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
import os;os.remove(out+'.wav');os.remove(out+'.v.mp4')
