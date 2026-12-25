import numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
M=WhisperModel('wh',device='cpu',compute_type='int8',cpu_threads=2)
def hear2(y,sr=44100,beam=3):
    x=resample_poly(np.concatenate([np.zeros(sr//3),y,np.zeros(sr)]),160,441).astype(np.float32);x*=.7/abs(x).max()
    s,_=M.transcribe(x,language='ja',beam_size=beam,temperature=0,condition_on_previous_text=False,without_timestamps=True);s=list(s)
    return ''.join(a.text for a in s),(s[0].avg_logprob if s else -3.)
