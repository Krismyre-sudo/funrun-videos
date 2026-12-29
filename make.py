"""python3 make.py <ep> frames [t1 t2 ..]  -> audio + test sheet out/<ep>.sheet.jpg (default: 3 frames per scene)
python3 make.py <ep> render             -> out/<ep>.mp4 + final sheet + speech check"""
import sys,os,base64,subprocess,glob,multiprocessing as mp
from playwright.sync_api import sync_playwright
ep,mode=sys.argv[1],sys.argv[2];X=lambda *a:subprocess.run(a,check=True);os.makedirs('out',exist_ok=True)
def page(p):
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page()
    g.on('pageerror',lambda e:print('PAGE ERROR',e));g.on('console',lambda m:print('CONSOLE',m.text[:300]) if m.type=='error' else None)
    g.goto('file://'+os.path.abspath(f'out/{ep}.html'));g.evaluate("document.fonts.load('100px Cap')");return g
snap=lambda g,t:base64.b64decode(g.evaluate(f'shot({t})').split(',')[1])
def part(a):
    i,f0,f1=a;o=f'out/{ep}.p{i}.mp4'
    with sync_playwright() as p:
        g=page(p);ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for f in range(f0,f1):ff.stdin.write(snap(g,f/30))
        ff.stdin.close();assert ff.wait()==0
    return o
if __name__=='__main__':
    X('node_modules/.bin/esbuild' if os.path.exists('node_modules/.bin/esbuild') else 'esbuild',f'eps/{ep}.js','--bundle',f'--outfile=out/{ep}.js','--format=iife','--log-level=error')
    open(f'out/{ep}.html','w').write(f"<meta charset=utf8><style>@font-face{{font-family:Cap;src:url(../cap.font)}}body{{margin:0}}</style><body><script src={ep}.env.js></script><script src={ep}.js></script>")
    if not os.path.exists(f'out/{ep}.env.js'):open(f'out/{ep}.env.js','w').write('')
    with sync_playwright() as p:D=page(p).evaluate('DUR')
    print('duration',round(D,2));X(sys.executable,'audio.py',ep,str(D))
    if mode=='frames':
        with sync_playwright() as p:
            g=page(p);st=g.evaluate('STARTS')+[D];ts=[float(x) for x in sys.argv[3:]] or [a+(b-a)*k for a,b in zip(st,st[1:]) for k in(.12,.5,.92)]
            for f in glob.glob('out/s_*.jpg'):os.remove(f)
            for i,t in enumerate(ts):open(f'out/s_{i:03d}.jpg','wb').write(snap(g,t))
        c=min(9,len(ts));X('ffmpeg','-v','error','-y','-framerate','1','-i','out/s_%03d.jpg','-vf',f'scale=240:-1,tile={c}x{-(-len(ts)//c)}','-frames:v','1',f'out/{ep}.sheet.jpg')
    else:
        N=round(D*30);h=N//2
        with mp.Pool(2) as P:ps=P.map(part,[(0,0,h),(1,h,N)])
        open(f'out/{ep}.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in ps))
        X('ffmpeg','-v','error','-y','-f','concat','-i',f'out/{ep}.txt','-i',f'out/{ep}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest',f'out/{ep}.mp4')
        X('ffmpeg','-v','error','-y','-i',f'out/{ep}.mp4','-vf',f'fps={20/D:.4f},scale=216:-1,tile=10x2','-frames:v','1',f'out/{ep}.sheet.jpg')
        try:
            import sherpa_onnx as s,soundfile as sf
            d=glob.glob('w/*')[0]+'/base.en-';r=s.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt')
            X('ffmpeg','-v','error','-y','-i',f'out/{ep}.mp4','-ac','1','-ar','16000','out/m.wav');y,q=sf.read('out/m.wav',dtype='float32');z=r.create_stream();z.accept_waveform(q,y);r.decode_stream(z);print('HEARD:',z.result.text)
        except Exception as e:print('speech check skipped',e)
        print('done',f'out/{ep}.mp4',os.path.getsize(f'out/{ep}.mp4')//1000000,'MB')
