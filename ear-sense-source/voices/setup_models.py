"""Fetch the two speech models from the npm registry (about 350 MB) into st/ and wh/. Run once, inside this folder.
st/ = Supertonic 3 text to speech (ONNX), wh/ = Whisper small for faster-whisper (CTranslate2 int8)."""
import base64,glob,json,os,re,shutil,subprocess,tarfile
PK=['@3sln/donki-lle-voice-multi@0.1.1','@3sln/donki-lle-voice-multi-2@0.1.1','@3sln/donki-lle-voice-multi-3@0.1.1']+[f'@tabatajahoda/clapia-whisper-small-p{i}@1.0.0' for i in range(4)]
os.makedirs('dl',exist_ok=True)
for p in PK:
    n=p[1:].rsplit('@',1);t=n[0].replace('/','-');d='dl/'+t
    if os.path.isdir(d):continue
    subprocess.run(['npm','pack',p,'--silent','--pack-destination','dl'],check=True)
    with tarfile.open(f'dl/{t}-{n[1]}.tgz') as z:z.extractall(d,filter='data')
    os.remove(f'dl/{t}-{n[1]}.tgz')
v=open('dl/3sln-donki-lle-voice-multi/package/voice.js').read();j=json.loads(v[v.index('{'):v.rindex('}')+1]);os.makedirs('st',exist_ok=True)
for n,f in j['files'].items():
    b=b''
    for p in f['parts']:
        m=re.match(r'@3sln/(.+?)@0\.1\.1/(.+)',p);t=open(f'dl/3sln-{m[1]}/package/{m[2]}').read();b+=base64.b64decode(t[t.index('"')+1:t.rindex('"')])
    assert len(b)==f['size'],n;open('st/'+n,'wb').write(b)
os.makedirs('wh',exist_ok=True);w='dl/tabatajahoda-clapia-whisper-small-p%d/package/'
for f in ('config.json','preprocessor_config.json','tokenizer.json','vocabulary.json'):shutil.copy(w%0+f,'wh/'+f)
with open('wh/model.bin','wb') as o:
    for i in range(4):shutil.copyfileobj(open(w%i+f'model.bin.part{i}','rb'),o)
shutil.rmtree('dl');print('ready:',os.listdir('st'),os.listdir('wh'))
