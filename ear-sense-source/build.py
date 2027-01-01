#!/usr/bin/env python3
"""Assemble index.html from the source files in this folder. Run: python3 build.py [output.html]"""
import base64,json,os,shutil,subprocess,sys,tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'.')
TMP=tempfile.mkdtemp()+'/'
from words import sheet,CC
from wagara import PAT
from fonts9 import css
from art import EYES
from arena import arena
from dragon import HEAD
out=sys.argv[1] if len(sys.argv)>1 else 'index.html'
rd=lambda f:open(f,encoding='utf-8').read()
subprocess.run([sys.executable,'-m','fontTools.subset','fonts/new-rocker-latin-400-normal.woff2','--unicodes=20-7E','--flavor=woff2','--output-file='+TMP+'ed.woff2','--layout-features=','--no-hinting','--name-IDs=0,13,14'],check=True)
KANJI=rd('kanji.txt').strip()+' '  # every Japanese character the page shows in the JP face
subprocess.run([sys.executable,'-m','fontTools.subset','fonts/reggae-one.ttf','--text='+KANJI,'--flavor=woff2','--output-file='+TMP+'jp.woff2',"--layout-features=",'--no-hinting'],check=True)
logos,AR=sheet()
FK=[1,.72,.9,1.12,.86,1,1.12,1.12,1]
chap=''.join(f'.ch{k}{{--a1:{c[0]};--a2:{c[1]};--a3:{c[2]};--pt:{PAT[k]};--cf:C{k};--fk:{FK[k]}}}\n' for k,c in enumerate(CC))
page=rd('page.html');app=rd('app.js')
def put(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
for a,b in {'<!--@ARENA-->':arena(),'<!--@LOGOS-->':logos+EYES+'</svg>','<!--@DHEAD-->':'<template id="dhead">'+HEAD+'</template>','/*@FONTS9*/':'/* nine chapter typefaces (all SIL Open Font License), only the characters used */\n'+css(),'@JPFONT@':base64.b64encode(open(TMP+'jp.woff2','rb').read()).decode(),'@EDFONT@':base64.b64encode(open(TMP+'ed.woff2','rb').read()).decode(),'/*@CHAPTERS*/':chap}.items():page=put(page,a,b)
for k in ('chords','drone','moves'):page=put(page,f'@SLICE_{k.upper()}@','data:image/webp;base64,'+base64.b64encode(open(f'slices/{k}.webp','rb').read()).decode())
if '<!--@TITLE-->' in page:
    try:from title import title_html,title_css
    except ImportError:title_html=lambda:'<div id="logo" style="font:var(--pop);font-size:60px;text-align:center;height:320px">EAR SENSE FINAL QUEST 13</div>';title_css=lambda:''
    page=put(page,'<!--@TITLE-->',title_html());page=put(page,'/*@TITLE_CSS*/',title_css())
app=put(app,'/*@AR*/{}',json.dumps(AR,separators=(',',':')));app=put(app,'/*@FX*/',rd('fx.js'))
open(out,'w',encoding='utf-8',newline='\n').write(page+'<script>\n'+rd('voices.js')+'\n</script>\n<script>\n{\n'+app+'}\n</script>\n</body>\n</html>\n')
open(TMP+'x.js','w',encoding='utf-8').write(app)
def node():  # Node.js if installed, otherwise the copy that comes with Playwright
    n=shutil.which('node')
    if n:return n
    import glob,playwright;return glob.glob(os.path.dirname(playwright.__file__)+'/driver/node*')[0]
subprocess.run([node(),'--check',TMP+'x.js'],check=True);shutil.rmtree(TMP);print(out,os.path.getsize(out))
