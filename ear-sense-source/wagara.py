# traditional patterns, one per chapter, as white line art
import urllib.parse as U
def sv(w,h,b):return "url(\"data:image/svg+xml,"+U.quote(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' fill='none' stroke='#fff' stroke-width='1.4'>{b}</svg>",safe="=:/' <>,.-()#".replace('#','').replace('<','').replace('>',''))+"\")"
def seig():
    o=''
    for cx,cy in((0,12),(24,12),(12,18),(0,24),(24,24),(12,6),(12,30)):
        for r in(11,7,3):o+=f"<path d='M{cx-r} {cy}A{r} {r} 0 0 1 {cx+r} {cy}'/>"
    return sv(24,12,o)
def asa(w=30,h=52):
    import math
    o='';R=15
    for cx,cy in((0,0),(30,0),(15,26),(0,52),(30,52)):
        for k in range(6):
            a=math.radians(60*k);x,y=cx+R*1.0*math.cos(a)*1.0,cy+R*math.sin(a);o+=f"<path d='M{cx} {cy}L{cx+R*math.cos(a):.1f} {cy+R*math.sin(a)*1.0:.1f}'/>"
            b=a+math.radians(30);c=a+math.radians(60);px,py=cx+8.7*math.cos(b),cy+8.7*math.sin(b)
            o+=f"<path d='M{cx} {cy}L{px:.1f} {py:.1f}M{px:.1f} {py:.1f}L{cx+R*math.cos(a):.1f} {cy+R*math.sin(a):.1f}M{px:.1f} {py:.1f}L{cx+R*math.cos(c):.1f} {cy+R*math.sin(c):.1f}M{cx+R*math.cos(a):.1f} {cy+R*math.sin(a):.1f}L{cx+R*math.cos(c):.1f} {cy+R*math.sin(c):.1f}'/>"
    return sv(30,52,o)
PAT=[seig(),sv(22,20,"<path fill='#fff' stroke='none' d='M11 0L22 20H0z'/>"),sv(24,24,"<circle cx='12' cy='12' r='12'/><circle cx='0' cy='0' r='12'/><circle cx='24' cy='0' r='12'/><circle cx='0' cy='24' r='12'/><circle cx='24' cy='24' r='12'/>"),
 sv(28,48,"<path d='M14 0L28 8V24L14 32L0 24V8zM14 6L23 11V21L14 26L5 21V11zM0 24V48M28 24V48M14 32V48M14 32L0 40M14 32L28 40'/>"),asa(),sv(20,20,"<path fill='#fff' stroke='none' d='M0 0h10v10H0zM10 10h10v10H10z'/>"),
 sv(24,36,"<path fill='#fff' stroke='none' d='M0 0L6 6L12 0V18L6 24L0 18zM12 18L18 24L24 18V36L18 42L12 36zM12-18L18-12L24-18V0L18 6L12 0z'/>"),sv(18,18,"<path stroke-width='4' d='M-4 22L22-4M-4 4L4-4M14 22L22 14'/>"),
 sv(40,40,"<path fill='#fff' stroke='none' d='M20 0L24 14L38 10L27 20L38 30L24 26L20 40L16 26L2 30L13 20L2 10L16 14z'/>")]
