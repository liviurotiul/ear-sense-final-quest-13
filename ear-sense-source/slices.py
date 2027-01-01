"""The three pictures on the screen that asks for chords, drone or progressions: the game's own scenery in three chapter moods.
Run after build.py, needs a graphics chip and Microsoft Edge: python slices.py. Writes slices/*.webp, which build.py puts into the page"""
import io,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'test')
from shot import load,serve
from playwright.sync_api import sync_playwright
from PIL import Image
W,H=430,800
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge',args=['--use-angle=d3d11','--ignore-gpu-blocklist','--enable-gpu']);g=b.new_page(viewport={'width':W,'height':H},device_scale_factor=2)
    g.route('**/*',serve(load('index.html'),False));g.goto('http://x.test/');g.wait_for_timeout(1500);g.click('#title');g.wait_for_timeout(800)
    g.add_style_tag(content='*{visibility:hidden!important}canvas{visibility:visible!important}');os.makedirs('slices',exist_ok=True)
    for name,mood,top,bottom in(('chords',1,.17,.61),('drone',0,.235,.745),('moves',2,.42,.84)):
        g.evaluate('v=>{X.FX.vibe=v}',mood);g.wait_for_timeout(2500);im=Image.open(io.BytesIO(g.screenshot())).convert('RGB')
        im=im.crop((0,int(im.height*top),im.width,int(im.height*bottom)));im=im.resize((780,im.height*780//im.width),Image.LANCZOS);f=f'slices/{name}.webp';im.save(f,quality=66,method=6);print(f,im.size,os.path.getsize(f))
    b.close()
