import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
M=WhisperModel('wh',device='cpu',compute_type='int8',cpu_threads=2)
def hear(y,sr=44100):
    x=resample_poly(np.concatenate([np.zeros(sr//3),y,np.zeros(sr)]),160,441).astype(np.float32);x*=.7/abs(x).max()
    s,_=M.transcribe(x,language='ja',beam_size=5,condition_on_previous_text=False,without_timestamps=True);return ''.join(a.text for a in s)
if __name__=='__main__':
    from shout import S,say,trim
    for k,(t,m,c,w) in S.items():
        fast=1.45 if m<=.85 and len(t)>4 else 1.2
        r=trim(say(t,6,fast)[0]);y,_=sf.read(f'out/{k}.wav');print(f'{k:6}{t:10} plain {len(r)/44100:.2f}s "{hear(r)}"  shout {len(y)/44100:.2f}s "{hear(y)}"')
