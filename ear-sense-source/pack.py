"""Make the installable web app in the folder above this one (the site's root): python pack.py [folder] [--icons to redraw the icons]
Run build.py first. The offline worker's cache is named after the files' contents, so every release replaces the old one by itself."""
import base64,hashlib,json,os,re,subprocess,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));A=[a for a in sys.argv[1:] if a!='--icons'];OUT=A[0] if A else '..'
rd=lambda f:open(f,encoding='utf-8').read()
def wr(f,s):open(f'{OUT}/{f}','w',encoding='utf-8',newline='\n').write(s)
def ff(n,pat,st,w):return '@font-face{font-family:"%s";font-style:%s;font-weight:%s;src:url(data:font/woff2;base64,%s)}\n'%(n,st,w,base64.b64encode(open('fonts/'+pat,'rb').read()).decode())
fonts=ff('Kanit','kanit-latin-900-italic.woff2','italic',900)+ff('Barlow Semi Condensed','barlow-semi-condensed-latin-500-normal.woff2','normal',500)+ff('Barlow Semi Condensed','barlow-semi-condensed-latin-700-normal.woff2','normal',700)
s,n=re.subn(r'<link rel="stylesheet" href="https://fonts[^>]+>\n','<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-192.png">\n<meta name="theme-color" content="#060207">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Ear Sense 13">\n',rd('index.html'));assert n==1
assert s.count('</body>')==1
s=s.replace('<style>','<style>\n'+fonts,1).replace('</body>',"<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).catch(()=>{})</script>\n</body>")
wr('index.html',s)
wr('manifest.webmanifest',json.dumps({"name":"Ear Sense Final Quest 13","short_name":"Ear Sense 13","description":"Hear a chord, name it in 3 seconds.","lang":"en","categories":["games","music","education"],"start_url":"./","scope":"./","display":"fullscreen","display_override":["fullscreen","standalone"],"orientation":"any","background_color":"#060207","theme_color":"#060207",
 "icons":[{"src":f"icon-{z}.png","sizes":f"{z}x{z}","type":"image/png","purpose":p} for z in(192,512) for p in("any","maskable")]},indent=1)+'\n')
if '--icons' in sys.argv or not os.path.exists(f'{OUT}/icon-512.png'):subprocess.run([sys.executable,'icon.py',OUT],check=True)
F=['index.html','manifest.webmanifest','music.js','dragon-tall.js','dragon-wide.js','icon-192.png','icon-512.png']
h=hashlib.sha256()
for f in F:h.update(open(f'{OUT}/{f}','rb').read())
wr('sw.js',rd('sw.js').replace('@VERSION@',h.hexdigest()[:12]).replace('@FILES@',json.dumps(['./']+F,separators=(',',':'))))
print('version',h.hexdigest()[:12],{f:os.path.getsize(f'{OUT}/{f}') for f in F})
