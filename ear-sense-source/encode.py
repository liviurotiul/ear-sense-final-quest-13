"""Pack the song and the dragon's frames into files the page loads after it has started: python encode.py song|dragon [frames folder]
song:   music/song.mp3 + music/meta.json  -> ../music.js
dragon: <folder>/bite_p, play_p, bite_l, play_l (png) + meta.json  -> ../dragon-tall.js, ../dragon-wide.js"""
import base64,concurrent.futures as cf,glob,io,json,os,sys
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__));what=sys.argv[1]
def wr(f,name,o):
    s=f'window.{name}='+json.dumps(o,separators=(',',':'))+';\n';open(f'{here}/../{f}','w',encoding='utf-8',newline='\n').write(s);print(f,len(s))
def webp(f):
    b=io.BytesIO();Image.open(f).convert('RGBA').save(b,'WEBP',quality=Q,alpha_quality=80,method=6);return base64.b64encode(b.getvalue()).decode()
if what=='song':
    m=json.load(open(here+'/music/meta.json'));wr('music.js','SONG',{'pre':m['pre'],'loop':m['loop'],'b':base64.b64encode(open(here+'/music/song.mp3','rb').read()).decode()})
else:
    d=sys.argv[2];Q=int(sys.argv[3]) if len(sys.argv)>3 else 72;m=json.load(open(d+'/meta.json'))
    for out,name,t in(('dragon-tall.js','DRAGON_TALL','p'),('dragon-wide.js','DRAGON_WIDE','l')):
        o={'fps':m.get('fps',24)}
        for k in('bite','play'):
            F=sorted(glob.glob(f'{d}/{k}_{t}/*.png'));assert len(F)==m[k]['n'],(k,t,len(F));o['w'],o['h']=Image.open(F[0]).size
            with cf.ThreadPoolExecutor(12) as x:o[k]={'cover':m[k]['cover'],'f':list(x.map(webp,F))}
        wr(out,name,o)
