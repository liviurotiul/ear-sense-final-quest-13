import subprocess,base64,sys,tempfile
TMP=tempfile.mkdtemp()
CF=['bangers','faster-one','rampart-one','metal-mania','potta-one','protest-guerrilla','new-rocker','protest-revolution','rubik-wet-paint']
# cut-down fonts give up their reserved names, as their licence asks (--name-IDs)
# only the characters each chapter shows
TX=['Major and minor Maj/min','Add diminished augmented All four triads power chords +dim+aug+5Triad Aug or dim aug/dim','Add sus4 sus2 or Triads and sus3+','Major 7 or dominant 7 Add minor half-diminished diminished 7sus4 augmented 7 Triads and sevenths+min7+maj7+3','Major add9 Minor add9 Major add2 +','Major 6 Minor Add 6/9 Adds and sixths+min6add','Major 9 or dominant Add minor 7 Sevenths and ninths+min97','Over the 2nd or 4th Add over and 7th Minor slash chords All slash chords Slash and triadsC/DCm/B3+','No ninths, no slash Every chord Mix Max']
DT='Home with or Add and All seven twelve Five notes Major Minor both Both Do Re Mi Fa Sol La Ti +' # the drone's chapters
TX=[t+DT if i in(2,3,5,6,7,8) else t for i,t in enumerate(TX)]
TX[4]+=' Add I IV V vi ii iii vii°+';TX[7]+=' Add V/3 I/3 I/5 IV/3 ii/3+' # the progressions
def css():
    o=''
    for i,p in enumerate(CF):
        subprocess.run([sys.executable,'-m','fontTools.subset',f'fonts/{p}-latin-400-normal.woff2','--text='+''.join(sorted(set(TX[i]+'LEVEL0123456789 .'))),'--flavor=woff2',f'--output-file={TMP}/c{i}.woff2',"--layout-features=",'--no-hinting','--name-IDs=0,13,14'],check=True)
        o+=f'@font-face{{font-family:C{i};src:url(data:font/woff2;base64,{base64.b64encode(open(f"{TMP}/c{i}.woff2","rb").read()).decode()})}}\n'
    return o
