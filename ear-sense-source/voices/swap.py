"""Put one finished clip into ../voices.js:  python3 swap.py h1            (takes new/pick/h1.wav)
                                          python3 swap.py h1 my.wav     (any mono or stereo wav, 44.1 kHz)
Cuts it to the line's time limit, levels it to a 0.89 peak, 32 kHz mono mp3 at 64 kbit/s, like all the others."""
import sys,json,base64,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from lines import L
k=sys.argv[1];x,sr=sf.read(sys.argv[2] if len(sys.argv)>2 else f'new/pick/{k}.wav');x=x if x.ndim==1 else x.mean(1);assert sr==44100
lim=4. if k=='title' else L[k][2] if k in L else 1.;x=x[:int(lim*sr)];f=int(.01*sr);x[-f:]*=np.linspace(1,0,f);z=resample_poly(x,320,441);g=.87/abs(resample_poly(z,4,1)).max()
for _ in range(8):
    # ffmpeg must write to a real file: through a pipe it cannot finish the header, and Chromium then starts the clip 35 ms late
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','64k','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0','/tmp/swap.mp3'],input=(z*g).astype(np.float32).tobytes(),check=True);b=open('/tmp/swap.mp3','rb').read()
    d=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/swap.mp3','-f','f32le','-ac','1','-'],capture_output=True).stdout,np.float32);pk=abs(resample_poly(d,4,1)).max()
    if pk<=.9:break
    g*=.88/pk
s=open('../voices.js').read();a=s.index('{');e=s.rindex('}')+1;V=json.loads(s[a:e]);new=k not in V;V[k]=base64.b64encode(b).decode();open('../voices.js','w').write(s[:a]+json.dumps(V,separators=(',',':'))+s[e:])
print(k,'added' if new else 'replaced',f'{len(d)/32000:.2f} s, peak {pk:.2f}, {len(b)} bytes. Now run ../build.py')
