EYE='''<g id="eyeL">
<path fill="#c9777a" d="M128 100C150 60 240 44 338 128C300 156 236 166 196 152C164 140 142 124 128 100z" opacity=".55"/>
<path fill="#fff" d="M150 96C176 74 220 72 258 84C290 94 316 110 334 126C304 146 262 154 224 150C186 146 162 124 150 96z"/>
<g clip-path="url(#ec)"><path fill="#8fa3c9" d="M140 60H340V106C290 84 230 84 150 108z" opacity=".75"/>
<ellipse cx="238" cy="110" rx="41" ry="45" fill="#0b0410"/><ellipse cx="238" cy="111" rx="36" ry="40" fill="url(#iris)"/>
<path d="M238 74a36 40 0 0 1 36 34c-20-12-52-12-72 0a36 40 0 0 1 36-34z" fill="#0b0410" opacity=".7"/>
<g stroke="var(--f3,#ffe25a)" stroke-width="2.500" opacity=".65"><path d="M238 128v20M222 126l-9 16M254 126l9 16M211 116l-9 8M265 116l9 8"/></g>
<ellipse cx="238" cy="112" rx="10" ry="22" fill="#0b0410"/><ellipse cx="238" cy="112" rx="3" ry="15" fill="var(--f3,#ffe25a)"/>
<circle cx="220" cy="96" r="11" fill="#fff"/><circle cx="257" cy="131" r="6" fill="#fff"/><circle cx="251" cy="92" r="3.500" fill="#fff"/></g>
<path fill="#0b0410" d="M112 58L138 66C190 44 270 56 322 104L350 134L326 126C296 102 256 88 214 86C186 86 166 94 156 108L146 96L118 92L136 82z"/>
<path fill="none" stroke="#0b0410" stroke-width="5" stroke-linecap="round" d="M176 138C204 158 268 160 322 134"/><path fill="none" stroke="#0b0410" stroke-width="4" d="M182 140l-12 8M198 149l-9 10"/>
<path fill="none" stroke="#a04a55" stroke-width="4" stroke-linecap="round" d="M150 48C200 32 270 42 316 78"/>
<path fill="url(#hairg)" stroke="#0b0410" stroke-width="5" stroke-linejoin="round" d="M96 26C150 4 250 14 350 86L344 60C270-6 180-20 104 4z"/>
</g>'''
EYES='''<symbol id="eyes" viewBox="0 0 840 190" preserveAspectRatio="xMidYMid slice"><defs><clipPath id="ec"><path d="M150 96C176 74 220 72 258 84C290 94 316 110 334 126C304 146 262 154 224 150C186 146 162 124 150 96z"/></clipPath>
<linearGradient id="iris" x2="0" y2="1"><stop offset=".1" stop-color="var(--f1,#e0200c)"/><stop offset=".62" stop-color="var(--f2,#ff7a14)"/><stop offset="1" stop-color="var(--f3,#ffe25a)"/></linearGradient>
<linearGradient id="hairg" x2="0" y2="1"><stop stop-color="#120818"/><stop offset="1" stop-color="#3a1f4a"/></linearGradient>
<linearGradient id="skin" x2="0" y2="1"><stop stop-color="#d98d86"/><stop offset=".3" stop-color="#f7c3ad"/><stop offset="1" stop-color="#ffe3d0"/></linearGradient>
<linearGradient id="edge"><stop stop-color="#0b0410"/><stop offset=".16" stop-color="#0b0410" stop-opacity="0"/><stop offset=".84" stop-color="#0b0410" stop-opacity="0"/><stop offset="1" stop-color="#0b0410"/></linearGradient></defs>
<path fill="url(#skin)" d="M0 0h840v190H0z"/>
<path fill="#c96f72" opacity=".6" d="M0 0h840v44L770 26L742 92L706 34L640 58L560 30L486 74L446 40L418 150L392 40L330 66L276 26L196 60L132 30L96 96L64 30L0 60z"/>
'''+EYE+'''<use href="#eyeL" transform="matrix(-1 0 0 1 840 0)"/>
<path fill="none" stroke="#a04a55" stroke-width="5" stroke-linecap="round" d="M396 118C402 134 400 152 392 168M430 176l14 6"/>
<g fill="#d8202a"><path d="M150 176l70-10-60 24h-30zM206 178l50-8-44 20h-24z"/><path d="M690 176l-70-10 60 24h30zM634 178l-50-8 44 20h24z"/></g>
<g fill="url(#hairg)" stroke="#0b0410" stroke-width="5" stroke-linejoin="round"><path d="M-10-10H860V18L782 8L752 62L716 6L652 34L570-2L494 48L454 4L424 124L384 6L336 40L270-4L196 34L128 0L92 66L54 4L-10 30z"/>
<path d="M-10-10H52C70 60 62 130 96 200H40C24 150 20 90-10 60z"/><path d="M850-10H788C770 60 778 130 744 200H800C816 150 820 90 850 60z"/></g>
<g fill="var(--f2,#ff7a14)" opacity=".9"><path d="M412 14L424 104L430 16z"/><path d="M12 6C34 60 34 130 58 200H46C28 140 28 70 4 14zM828 6C806 60 806 130 782 200H794C812 140 812 70 836 14z"/><path d="M88 12l6 42 14-40zM748 14l4 38 14-42z"/></g>
<path fill="url(#edge)" d="M0 0h840v190H0z"/></symbol>'''
HERO='''<g id="hero"><path fill="#d81f2a" d="M5-76C20-86 34-73 50-81C64-88 74-78 90-86L86-76C72-69 62-78 48-71C33-63 18-72 5-67zM5-72C18-70 30-60 46-64C58-67 66-60 76-64L72-56C62-53 56-59 45-56C30-52 16-62 4-66z"/>
<g fill="#120a1c"><path d="M-7-50L-15-26L-22 0H-6L0-30L6 0H22L16-26L8-50z"/><path d="M-13-73L-4-77H4L13-73L10-60L9-46H-9L-10-60z"/><path d="M12-73L21-55L18-38L13-39L14-53L7-62zM-12-73L-23-57L-11-44L-8-49L-16-57L-8-64z"/>
<circle cx="0" cy="-84" r="8"/><path d="M-9-80L-17-86L-11-88L-17-98L-7-95L-6-106L2-97L10-105L10-95L19-97L12-88L18-84L9-79z"/><path d="M-11-50H11V-45H-11z"/><path d="M-9-48L-30-34L-28-31L-6-44z"/></g>
<path fill="#eef6ff" d="M15-39L46 3L49 9L43 5L13-37z"/><path fill="#ffc94a" d="M10-41l9-1 1 4-9 2z"/><path fill="#ff9ec4" opacity=".8" d="M-13-73l-10 16 2 1 9-14zM-17-98l8 6-6 2zM-7-50l-8 24-7 26h2l7-25 7-24z"/></g>'''
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    h='<body style="margin:0;background:#7a5ab8"><svg width=0 height=0 style="position:absolute">'+EYES+'</svg><svg width="840" height="190"><use href="#eyes"/></svg><br><svg width="390" height="96" style="margin:10px"><use href="#eyes" width="390" height="96"/></svg><svg width="500" height="480" viewBox="-60 -112 170 124">'+HERO+'</svg><svg width="80" height="70" viewBox="-60 -112 170 124">'+HERO+'</svg>'
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':1000,'height':720});g.set_content(h);g.screenshot(path='s.png')
