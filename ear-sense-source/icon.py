"""The app icon: the title's demon with the lava 13 over its chin. python3 icon.py <outdir>"""
import title,re,sys
from playwright.sync_api import sync_playwright
out=sys.argv[1]
html='''<!DOCTYPE html><meta charset=utf-8><style>%s</style><style>
html,body{margin:0;background:#14040a;overflow:hidden}*{animation:none!important;transition:none!important}
#logo{position:absolute!important;left:0;top:0;width:512px!important;margin:0!important;--h:512px!important;overflow:hidden!important;background:radial-gradient(circle at 50%% 42%%,#ff5a1c,#a30d16 38%%,#2a0510 72%%,#0b0207)}
#logo .tls>*{visibility:hidden}#logo #tlB0,#logo #tlMa,#logo #tlO,#logo #tl13{visibility:visible;opacity:1!important}
#logo .tls{transform-origin:50%% 22%%}
</style>%s<script>
const q=s=>document.querySelector(s),put=(s,x,y,w)=>{const e=q(s),b=e.viewBox.baseVal;document.querySelector('#logo').append(e);e.style.cssText=`position:absolute;visibility:visible;opacity:1;left:${x}px;top:${y}px;width:${w}px;height:${w*b.height/b.width}px;overflow:visible`};
put('#tlB0',-190,-10,890);put('#tlMa',21,48,470);put('#tlO',49.5,62.2,413);put('#tl13',156,264,200);
</script>'''%(title.title_css(),title.title_html())
with sync_playwright() as p:
    b=p.chromium.launch()
    for z in(192,512):
        g=b.new_page(viewport={'width':512,'height':512},device_scale_factor=z/512,reduced_motion='reduce');g.on('pageerror',lambda e:print(e));g.set_content(html);g.wait_for_timeout(500);g.screenshot(path=f'{out}/icon-{z}.png')
    b.close()
