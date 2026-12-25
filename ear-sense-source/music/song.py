"""
EAR SENSE FINAL QUEST 13 - menu song (original composition, everything synthesised here)

    python song.py            render loop.wav, song.mp3, meta.json
    python song.py --stems    also write stems/*.wav (post fader, before the master)
    python song.py --check    only check the score (theory), no audio

135 bpm, light 16th shuffle, 32 bars = 2 508 800 samples = 56.8889 s, seamless by construction:
every note is added to a circular buffer and every filter, delay and reverb is circular too.

CHORD CHART (C minor / E flat major, B section in G major)

A   | Abmaj9      | Bb13          | Gm7           | C7#5b9        |   royal road, IV V iii VI
    | Fm9         | Bb9sus Bb13b9 | Eb69          | Dm7b5  G7#5b9 |   ii V I, then minor ii V
A'  | Abmaj9      | Bb13          | Gm7           | C7#5b9 Gb13   |   tritone substitute
    | Fm9         | Abm9   Db13   | Ebmaj9        | Am9    D13    |   borrowed iv, then ii V of G
B   | Cmaj9       | B7#5#9        | Em9           | Dm9    G13    |   IV III7 vi, ii V of IV
    | Cmaj9       | Cm9    F13    | Bm11   E7b9   | Am9    D7#5b9 |   borrowed iv, iii VI ii V
C   | Gm9         | C7#5b9        | Fm9           | Bbm9   Eb13   |   solos trade: shamisen / sax
    | Abmaj9      | Abm9   Db13   | Cm9    F13    | Dm7b5  G7#5b9 |   unison riff, back to the top

In the bars listed in PUSH the band plays the next chord an 8th early.
"""
import json, os, re, shutil, subprocess, sys, time, wave
import numpy as np
from scipy import fft as sfft
from scipy.signal import lfilter, butter, sosfreqz, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
FFMPEG = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
if not FFMPEG:
    import imageio_ffmpeg; FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR, BPM, BARS = 44100, 135, 32
STEP = SR * 60 // BPM // 4            # 4900 samples, exact
BAR = STEP * 16
N = BAR * BARS                        # 2 508 800
SWING = .15                           # odd 16ths come late by this share of a step
RNG = np.random.default_rng(1313)
TAU = 2 * np.pi

# ------------------------------------------------------------------ score

PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(n):
    p, i = PC[n[0]], 1
    while n[i] in '#b': p += 1 if n[i] == '#' else -1; i += 1
    return p + 12 * (int(n[i:]) + 1)
def pcs(s): return {midi(x + '4') % 12 for x in s.split()}
def hz(m): return 440 * 2 ** ((m - 69) / 12)

# name: root, chord tones (with the written extensions), further usable tensions, electric piano voicing
CH = {
 'Abmaj9': ('Ab', 'Ab C Eb G Bb',    'D F',    'C4 Eb4 G4 Bb4'),
 'Bb13':   ('Bb', 'Bb D F Ab C G',   'E',      'Ab3 C4 D4 G4'),
 'Gm7':    ('G',  'G Bb D F',        'C A',    'Bb3 D4 F4 G4'),
 'C7alt':  ('C',  'C E G# Bb Db',    'D# F#',  'Bb3 Db4 E4 Ab4'),
 'Fm9':    ('F',  'F Ab C Eb G',     'Bb D',   'Ab3 C4 Eb4 G4'),
 'Bb9sus': ('Bb', 'Bb Eb F Ab C',    'G',      'Ab3 C4 Eb4 F4'),
 'Bb13b9': ('Bb', 'Bb D F Ab B G',   'E',      'Ab3 B3 D4 G4'),
 'Ebmaj9': ('Eb', 'Eb G Bb D F',     'C A',    'G3 Bb3 D4 F4'),
 'Eb69':   ('Eb', 'Eb G Bb C F',     'D A',    'G3 Bb3 C4 F4'),
 'Dm7b5':  ('D',  'D F Ab C',        'G Bb',   'Ab3 C4 D4 F4'),
 'G7alt':  ('G',  'G B Eb F Ab Bb',  'Db',     'F3 B3 Eb4 Ab4'),
 'Gb13':   ('Gb', 'Gb Bb Db E Ab Eb','C',      'E3 Bb3 Eb4 Ab4'),
 'Abm9':   ('Ab', 'Ab B Eb Gb Bb',   'Db F',   'Gb3 B3 Eb4 Bb4'),
 'Db13':   ('Db', 'Db F Ab B Eb Bb', 'G',      'F3 B3 Eb4 Bb4'),
 'Am9':    ('A',  'A C E G B',       'D F#',   'G3 C4 E4 B4'),
 'D13':    ('D',  'D F# A C E B',    'G#',     'F#3 C4 E4 B4'),
 'Cmaj9':  ('C',  'C E G B D',       'A F#',   'E3 B3 D4 G4'),
 'B7alt':  ('B',  'B D# G A D',      'C F',    'D#3 A3 D4 G4'),
 'Em9':    ('E',  'E G B D F#',      'A C#',   'G3 B3 D4 E4'),
 'Dm9':    ('D',  'D F A C E',       'G B',    'F3 A3 C4 E4'),
 'G13':    ('G',  'G B D F A E',     'C#',     'F3 A3 B3 E4'),
 'Cm9':    ('C',  'C Eb G Bb D',     'F A',    'Eb3 Bb3 C4 G4'),
 'F13':    ('F',  'F A C Eb G D',    'B',      'Eb3 A3 D4 G4'),
 'Bm11':   ('B',  'B D F# A E',      'C#',     'D3 A3 E4 F#4'),
 'E7b9':   ('E',  'E G# B D F',      'C G',    'D3 G#3 B3 F4'),
 'Am9b':   ('A',  'A C E G B',       'D F#',   'G3 A3 C4 E4'),
 'D7alt':  ('D',  'D F# Bb C Eb',    'F Ab',   'F#3 C4 Eb4 Bb4'),
 'Gm9':    ('G',  'G Bb D F A',      'C Eb',   'F3 Bb3 D4 A4'),
 'C7alt2': ('C',  'C E G# Bb Db',    'D# F#',  'E3 Bb3 Db4 Ab4'),
 'Fm9b':   ('F',  'F Ab C Eb G',     'Bb D',   'Eb3 Ab3 C4 G4'),
 'Bbm9':   ('Bb', 'Bb Db F Ab C',    'Eb G',   'Ab3 Bb3 Db4 F4'),
 'Eb13':   ('Eb', 'Eb G Bb Db F C',  'A',      'G3 C4 Db4 F4'),
 'Abmaj9b':('Ab', 'Ab C Eb G Bb',    'D F',    'G3 Bb3 C4 Eb4'),
}
FIFTH = {'C7alt': 8, 'C7alt2': 8, 'G7alt': 8, 'B7alt': 8, 'D7alt': 8, 'Dm7b5': 6}   # others 7
CHART = [c.split() for c in """Abmaj9|Bb13|Gm7|C7alt|Fm9|Bb9sus Bb13b9|Eb69|Dm7b5 G7alt
Abmaj9|Bb13|Gm7|C7alt Gb13|Fm9|Abm9 Db13|Ebmaj9|Am9 D13
Cmaj9|B7alt|Em9|Dm9 G13|Cmaj9|Cm9 F13|Bm11 E7b9|Am9b D7alt
Gm9|C7alt2|Fm9b|Bbm9 Eb13|Abmaj9b|Abm9 Db13|Cm9 F13|Dm7b5 G7alt""".replace('\n', '|').split('|')]
def chord_at(bar, step):
    bar, step = (bar + step // 16) % BARS, step % 16
    c = CHART[bar]; return c[0] if len(c) == 1 or step < 8 else c[1]

# melody: (step, length, note); a trailing ~ is a grace note a scale step below, > an accent
def tune(first, text):
    out = []
    for b, line in enumerate(text.strip().splitlines()):
        for w in line.split():
            s, l, n = w.split(':')
            out.append((first + b, int(s), int(l), midi(n.rstrip('~>')), '~' in n, '>' in n))
    return out

# A: the hook is three rising notes into a long syncopated one, then a fall; each bar answers the last
HOOK = tune(0, """
0:2:C5 2:1:Eb5 3:3:F5 6:4:G5~> 10:2:F5 12:2:Eb5 14:2:C5
0:3:D5 4:2:F5 6:6:G5>
0:2:Bb4 2:1:C5 3:3:D5 6:4:F5~> 10:2:D5 12:2:C5 14:2:Bb4
0:3:C5 3:3:E5 6:4:Ab5> 10:2:Bb5 12:3:Ab5""")
ANSWER = tune(4, """
0:3:G5> 4:2:Eb5 6:4:C5 10:2:Eb5 12:2:F5 14:2:Ab5
0:3:G5> 3:3:F5 6:2:Eb5 8:3:F5 11:1:D5 12:2:B4 14:2:D5
0:2:Eb5 2:1:G5 3:7:Bb5>
0:3:F5 3:3:Ab5 6:2:F5 8:3:Eb5 11:3:B4""")
HOOK2 = tune(8, """
0:2:C5 2:1:Eb5 3:3:F5 6:4:G5> 10:2:F5 12:2:Eb5 14:2:C5
0:3:D5 4:2:F5 6:4:G5> 10:2:Bb5 12:3:G5
0:2:Bb4 2:1:C5 3:3:D5 6:4:F5> 10:2:D5 12:2:C5 14:2:Bb4
0:3:C5 3:3:E5 6:2:Ab5 8:4:Bb5> 12:3:Ab5""")
ANSWER2 = tune(12, """
0:3:G5> 3:3:Ab5 6:2:G5 8:2:F5 10:4:Eb5
0:5:Gb5> 6:2:Eb5 8:5:F5 14:2:Db5
0:3:D5 3:3:Eb5 6:5:G5>
0:6:G5> 6:2:E5 8:4:F#5 12:2:A5 14:2:B5""")
# B: long lines; the bamboo flute alone in its upper octave (it picks up the B5 that ends A'), then the saxophone joins below it
BRIDGE = tune(16, """
0:6:B5> 6:2:G5 8:2:A5 10:2:B5 12:4:D6
0:3:D6 3:3:B5 6:5:G5 14:2:D5
0:2:E5 2:2:F#5 4:2:G5 6:6:B5> 12:2:A5 14:2:G5
0:5:A5 6:2:G5 8:5:E5
0:6:B4> 6:2:G4 8:2:A4 10:2:B4 12:4:E5
0:6:Eb5> 6:6:D5 14:2:A4
0:3:B4 3:1:A4 4:4:F#4 8:4:G#4 12:2:B4 14:2:D5
0:3:C5 3:3:B4 6:2:C5 8:4:Eb5> 12:2:Bb4 14:2:C5""")
# C: shamisen and saxophone trade, then the band joins on one riff
SOLO_SH = tune(24, """
0:2:D5> 2:1:G5 3:1:A5 4:2:Bb5> 6:1:A5 7:1:G5 8:1:Eb5 9:2:D5> 11:1:Bb4 12:1:A4 13:1:Bb4 14:2:D5
0:3:E5> 3:1:Db5 4:2:Bb4 6:2:Db5 8:2:E5 10:2:Ab5> 12:1:Bb5 13:1:Ab5 14:2:E5""") + tune(28, """
0:2:G5> 2:1:Eb5 3:1:D5 4:1:C5 5:1:Ab4 6:2:C5 8:1:D5 9:1:Eb5 10:2:G5> 12:4:Bb5>""")
SOLO_SX = tune(26, """
0:1:F5 1:3:G5> 4:2:Ab5 6:2:G5 8:3:Eb5 11:1:C5 12:2:Eb5 14:2:F5
0:3:Ab5> 3:3:F5 6:2:Db5 8:3:C5 11:1:Db5 12:2:F5 14:2:G5""") + tune(29, """
0:3:Bb5> 3:3:Gb5 6:2:Eb5 8:3:F5 11:3:Eb5 14:2:Db5""")
RIFF = tune(30, """
0:2:C5> 2:1:D5 3:3:Eb5> 6:2:G5 8:2:D5> 10:1:Eb5 11:3:G5> 14:2:A5
0:3:Ab5> 3:3:F5 6:2:D5 8:3:Eb5> 11:3:B4> 14:2:Bb4""")
# answers in the gaps: koto runs (step may pass the bar line)
KOTO = tune(1, "12:1:G4 13:1:C5 14:1:D5 15:1:F5") + tune(6, "12:1:Bb4 13:1:D5 14:1:F5 15:1:G5") + \
       tune(7, "14:1:B4 15:1:Eb5") + tune(10, "10:1:G4 11:1:Bb4 12:1:D5 13:1:F5 14:1:G5 15:1:Bb5") + \
       tune(13, "10:1:Ab4 11:1:Bb4 12:1:Db5 13:1:Eb5") + tune(14, "11:1:G4 12:1:Bb4 13:1:D5 14:1:E5 15:1:G5") + \
       tune(16, "1:1:E4 3:1:G4 5:1:D5 7:1:E5 9:1:G5 11:1:E5") + tune(18, "7:1:D5 8:1:E5 9:1:G5 10:1:E5 11:1:D5") + \
       tune(20, "1:1:E4 3:1:G4 5:1:D5 7:1:E5 9:1:G5 11:1:D5") + tune(21, "7:1:Bb4 8:1:D5 9:1:F5 10:1:G5 11:1:D5")
LEADS = {'hook': HOOK, 'answer': ANSWER, 'hook2': HOOK2, 'answer2': ANSWER2, 'bridge': BRIDGE,
         'solo sh': SOLO_SH, 'solo sx': SOLO_SX, 'riff': RIFF}

# electric piano rhythms: (step, length, accent); accents below .55 are light touches of the upper notes only
COMP = {'a': [(0, 3, .85), (6, 3, .92), (11, 1, .45), (14, 2, .8)],
        'b': [(3, 3, .9), (7, 1, .4), (10, 3, .85)],
        'c': [(0, 1, .7), (3, 3, .9), (8, 1, .45), (11, 2, .8), (15, 1, .6)],
        'd': [(0, 5, .8), (9, 1, .4), (10, 2, .78), (14, 2, .8)],
        'e': [(2, 1, .45), (3, 3, .85), (8, 3, .8), (13, 1, .4), (14, 2, .85)],
        'h': [(0, 3, .85), (6, 1, .45), (8, 3, .85), (14, 2, .75)],
        'i': [(0, 2, .8), (3, 2, .65), (8, 1, .5), (10, 3, .88), (15, 1, .45)],
        'l': [(0, 6, .8), (6, 2, .5), (8, 5, .75), (14, 2, .6)],
        'm': [(0, 5, .78), (6, 6, .7), (13, 1, .4), (14, 2, .65)],
        'n': [(0, 6, .8), (8, 5, .8), (14, 2, .6)],
        's': [(0, 1, .9), (3, 1, .9), (6, 1, .8), (8, 1, .9), (11, 2, .95)]}
COMPS = 'abde cidh ebac ehdi lmln mnnh acbi ehss'.replace(' ', '')
# pushes: in these bars (from 0) the band plays the next bar's chord an 8th early, on step 14
PUSH = {0, 3, 4, 6, 9, 12, 14, 16, 18, 26, 28, 31}
def band_chord(bar, step): return chord_at(bar + 1, 0) if bar % BARS in PUSH and step >= 14 else chord_at(bar, step)

def rubs(a, b): return abs(a - b) == 1 or abs(a - b) == 13                  # semitone or minor ninth
def tune_at(at, l):
    """Melody notes that sound for at least a 16th with something at step at (whole loop), length l."""
    return [m for v in LEADS.values() for b, s, k, m, *_ in v if min(at + l, b * 16 + s + k) - max(at, b * 16 + s) >= 1]
def keys():
    """Electric piano part: [(bar, step, length, accent, notes)]. Each hit takes the chart voicing or one of its two
    neighbouring inversions, by least movement, rarely the same one twice running in a bar. A note a minor ninth
    under the tune steps down to the next chord tone (9 to root, 7 to 6) or stays out."""
    out = []; last = [midi(x) for x in CH[CHART[0][0]][3].split()]
    for bar in range(BARS):
        prev = None
        for s, l, v in COMP[COMPS[bar]]:
            c = band_chord(bar, s); V = sorted(midi(x) for x in CH[c][3].split()); opts = []
            for i, o in enumerate((V, sorted(V[1:] + [V[0] + 12]), sorted([V[-1] - 12] + V[:-1]))):
                if i and (o[0] < 53 or o[-1] > 72 or min(np.diff(o)) < 2 or (o[0] < 57 and o[1] - o[0] < 3)): continue
                t = tune_at(bar * 16 + s, l); ok = pcs(CH[c][1] + ' ' + CH[c][2]); raw = o; o = []
                for q in raw:
                    if any(rubs(m, q) for m in t): q = q - 2 if (q - 2) % 12 in ok and q - 2 not in raw and q - 1 not in raw and not any(rubs(m, q - 2) for m in t) else None
                    if q: o.append(q)
                mv = [q - p for p, q in zip(last, o)]
                cost = sum(map(abs, mv)) + 13 * (prev == (c, o)) + 5 * (len(set(np.sign(mv))) == 1 and mv[0] != 0)
                cost += 14 * (4 - len(o)) + 3 * (o != raw) + 8 * sum(o[-1] >= m for m in t); opts.append((cost, i, o))
            o = min(opts)[2]; last = o; prev = (c, o); out.append((bar, s, l, v, o[1:] if v < .55 else o))
    return out

# bass: step, degree, length. R root, 8 octave, 5 fifth, 7 seventh, 3 third, x ghost, a/A approach the next root
BASSP = {
 'A1': '0R2 3:81 4x1 6R1 7:51 8x1 10R2 12:81 13:71 14a2',
 'A2': '0R3 3R1 5x1 6:82 9:51 10:72 12:81 13x1 14A2',
 'H':  '0R2 3:81 4x1 5:51 6a2 8R2 11:81 12x1 13:51 14a2',
 'W':  '0R2 2:82 4:52 6:81 7x1 8:32 10:52 12:72 14a2',
 'WH': '0R2 2:82 4:52 6a2 8R2 10:82 12:52 14A2',
 'S':  '0R1 1R1 3:81 4x1 5R1 6:72 8R1 9R1 11:81 12:51 13:71 14a2',
 'U':  '0R2 2x1 3R3 6:82 8R2 10x1 11R3 14a2'}
BASSB = ['A1','A2','A1','A2','A1','H','A2','H', 'A1','A2','A1','H','A1','H','A2','H',
         'W','W','W','WH','W','WH','WH','WH', 'S','S','S','H','S','H','U','U']

# drums, one character per 16th: X accent, x normal, o soft, g ghost
def P(*lines): return [l.replace(' ', '') for l in lines]
KICK = P('X..x ..x. ..x. .x..', 'X... ..x. x..x ..x.', 'X..x ..x. ...x .x..', 'X.x. ..x. x... ..xx')
SNARE = P('.... X..g .g.. X..g', '.... X.g. .g.g X.g.', '.g.. X..g ..g. X..g', '.... X..g .gg. X.gx')
HAT = P('xgog xgog xgog xgog', 'x.og xgox x.og xgO.', 'xgox .gog xgxg x.og', 'xgog x.O. xgog xgog')
KICKB, SNAREB = P('X... x... x..x x...', 'X... x... x.x. x...', 'X... x..x x... x..x', 'X... x.x. x... x.x.'), P('.... X..g .g.. X..g', '.... X..g .gg. X.g.', '.... X.g. .g.. X..g', '..g. X..g .g.g X.gg')
KICKC, SNAREC = P('X..x ..x. X..x ..x.', 'X..x ..x. .x.x ..x.', 'X.x. ..x. X..x .x..', 'X..x ..x. ..xx ..x.'), P('.... X..g ..g. X.gg', '.... X.gg .g.. X.g.', '.g.. X..g .g.g X..g', '.... X.gg ..gx X.g.')
# taiko: D big don, d don, s shime (small tight drum), t soft shime, k rim, K kane bell
TAIKO = {'a': 'D..d ..d. D..d d.d.', 'b': 'D... ..d. D... d...', 's1': 's.ts .ts. s.ts .tst', 's2': 's.ts .ts. st.s stst'}

FILLS = {7: ('X..x..X.x.....X.', '....X..gT1.23.4.', None), 15: ('X..x..X.X..x..x.', '....X..gX.T1T2T34X', None),
         23: ('X...x...X.......', '....X..gXgXgT12T34', None), 31: ('X..X..x.X..X....', '................', None)}

# ------------------------------------------------------------------ helpers

def rfft(x, n=None): return sfft.rfft(x, n, workers=8)
def irfft(X, n): return sfft.irfft(X, n, workers=8)

def when(bar, step, human=0.):
    """Sample position with the shuffle; human = standard deviation in seconds."""
    s = bar * 16 + step
    return int(s * STEP + (SWING * STEP if int(s) % 2 and s == int(s) else 0) + np.clip(RNG.normal(0, 1), -2, 2) * human * SR)

class Bus:
    def __init__(self): self.x = np.zeros((2, N))
    def add(self, y, at, gain=1., pan=0.):
        """Add a mono (constant power pan) or stereo sound; what passes the loop's end wraps to its start."""
        if y.ndim == 1: a = (pan + 1) * np.pi / 4; y = np.stack([y * np.cos(a), y * np.sin(a)]) * 1.2
        at %= N; n = y.shape[1]; k = min(n, N - at)
        self.x[:, at:at + k] += y[:, :k] * gain
        if n > k: self.x[:, :n - k] += y[:, k:] * gain

FREQ = np.fft.rfftfreq(N, 1 / SR); Z1 = np.exp(-1j * TAU * FREQ / SR); Z2 = Z1 * Z1
def circ(x, H): return irfft(rfft(x) * H, N)
def hp(f, o=2): return butter(o, f, 'highpass', fs=SR, output='sos')
def lp(f, o=2): return butter(o, f, 'lowpass', fs=SR, output='sos')
def bp(a, b, o=2): return butter(o, [a, b], 'bandpass', fs=SR, output='sos')
def bell(f, db, q=1.):
    A = 10 ** (db / 40); w = TAU * f / SR; al = np.sin(w) / 2 / q; c = -2 * np.cos(w)
    return np.array([[1 + al * A, c, 1 - al * A, 1 + al / A, c, 1 - al / A]]) / (1 + al / A)
def shelf(f, db, high):
    A = 10 ** (db / 40); w = TAU * f / SR; c = np.cos(w); r = 2 * np.sqrt(A) * np.sin(w) / 2 * np.sqrt(2); s = 1 if high else -1
    b = [A * ((A + 1) + s * (A - 1) * c + r), -s * 2 * A * ((A - 1) + s * (A + 1) * c), A * ((A + 1) + s * (A - 1) * c - r)]
    a = [(A + 1) - s * (A - 1) * c + r, s * 2 * ((A - 1) - s * (A + 1) * c), (A + 1) - s * (A - 1) * c - r]
    return np.array([b + a]) / a[0]
def eq(x, *sos):
    """Circular filter: steady state, so there is no seam."""
    H = np.ones(len(FREQ), complex)
    for s in sos:
        for b0, b1, b2, a0, a1, a2 in np.atleast_2d(s): H *= (b0 + b1 * Z1 + b2 * Z2) / (a0 + a1 * Z1 + a2 * Z2)
    return circ(x, H)
def filt(x, sos):
    for s in np.atleast_2d(sos): x = lfilter(s[:3], s[3:], x)
    return x
def env(n, a, d, p=1.):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-(np.maximum(0, t - a) / d) ** p)
def fade(y, ms=8):
    k = min(len(y), int(ms * SR / 1000)); y[-k:] *= np.linspace(1, 0, k); return y
def noise(n): return RNG.normal(0, 1, n)

def comp(x, thr, ratio, att, rel, makeup=0.):
    """Bus compressor, detector at 1/32 rate, run twice round the loop so that the end meets the start."""
    M = 32; p = np.sqrt((x ** 2).mean(0).reshape(-1, M).mean(1) + 1e-12); lv = 20 * np.log10(p)
    want = np.minimum(0, (thr - lv) * (1 - 1 / ratio)); a, r = np.exp(-M / SR / att), np.exp(-M / SR / rel)
    g = 0.; out = np.empty(len(want)); w = want.tolist()
    for k in range(2):
        for i, v in enumerate(w): c = a if v < g else r; g = v + (g - v) * c; out[i] = g
    pos = (np.arange(N) + .5) / M - .5
    return x * 10 ** ((np.interp(pos, np.arange(len(out)), out, period=len(out)) + makeup) / 20), out

# ------------------------------------------------------------------ instruments

def string(f, dur, t60, bright, pick, exc, shape=.5):
    """Karplus-Strong string: loop = decay x 3 tap damping x Lagrange fractional delay, so it is in tune."""
    p = SR / f; b = .25 * (1 - bright); m = int(p - 2); d = p - 1 - m      # d in [1, 2)
    k = np.arange(4); L = np.array([np.prod([(d - j) / (i - j) for j in k if j != i]) for i in k])
    loop = np.convolve([b, 1 - 2 * b, b], L) * 10 ** (-3 * p / SR / t60)
    n = round(dur * SR); x = np.zeros(n); e = min(int(p * 1.0) + 1, n)
    burst = noise(e) * (1 - shape) + shape * 2.2 * np.sign(np.sin(np.linspace(0, TAU, e))) * np.linspace(1, .2, e)
    x[:e] = filt(burst, lp(min(exc, 18000), 1)); c = max(1, int(p * pick)); x[c:] -= .9 * x[:-c].copy()
    den = np.zeros(m + len(loop)); den[0] = 1; den[m:] -= loop
    return lfilter([1.], den, x)

def body(modes, n=3000):
    t = np.arange(n) / SR; h = sum(a * np.sin(TAU * f * t + i) * np.exp(-t / d) for i, (f, d, a) in enumerate(modes))
    return h / np.sqrt((h ** 2).sum())
def conv(x, h):
    n = len(x) + len(h) - 1; return irfft(rfft(x, n) * rfft(h, n), n)[:len(x)]
SKIN = body([(205, .030, .9), (410, .022, 1), (640, .016, .8), (930, .010, .6), (1500, .006, .35)])
KBOX = body([(150, .05, .8), (290, .045, 1), (440, .035, .8), (720, .02, .6), (1150, .012, .3)])

def shamisen(m, dur, vel):
    f = hz(m); n = int((dur + .35) * SR)
    y = string(f, n / SR, .75, .62 + .25 * vel, .09, 3500 + 5000 * vel, .35)
    t = np.arange(n) / SR
    buzz = filt(np.tanh(y * 3.5) * np.exp(-t / .22), hp(1400)) * .22          # sawari, the string's buzz
    skin = noise(n) * np.exp(-t / .006); skin = filt(skin, bp(350, 1500)) * .9 + np.sin(TAU * 190 * t) * np.exp(-t / .03) * .35
    y = .55 * y + .75 * conv(y, SKIN) + buzz + skin * (.35 + .5 * vel)
    y *= np.where(t < dur, 1, np.exp(-(t - dur) / .05))
    return fade(y) * (.35 + .65 * vel)

def koto(m, vel, ring=1.1):
    n = int(ring * SR); y = string(hz(m), ring, 1.9, .5 + .3 * vel, .16, 2600 + 4500 * vel, .6)
    t = np.arange(n) / SR
    y = .7 * y + .5 * conv(y, KBOX) + filt(noise(n) * np.exp(-t / .003), bp(900, 3000)) * .25
    return fade(y * np.exp(-t / .55), 60) * (.3 + .7 * vel)

def bassnote(m, dur, vel, slap):
    n = int((dur + .06) * SR); t = np.arange(n) / SR; f = hz(m)
    y = string(f, n / SR, 2.2, .35 + .4 * slap, .12 if slap > .5 else .33, 1500 + 4500 * slap * vel, .8)
    y = y / (np.abs(y).max() + 1e-9)
    y += .55 * np.sin(TAU * f * t) * np.exp(-t / .5) * np.minimum(1, t / .004)                 # fundamental, steady
    # warmth for small speakers: a lopsided curve adds the octave, not the twelfth, which would rub against flat fifths and sixths
    y = np.tanh(1.3 * y * np.exp(-t / .55) + .55) - np.tanh(.55); y -= lfilter([.004], [1, -.996], y); y = 1.25 * y + .10 * np.tanh(3 * filt(y, bp(180, 900)))
    if slap: y += filt(noise(n) * np.exp(-t / .004), bp(1200, 5000)) * .3 * vel
    return fade(y * np.where(t < dur, 1, np.exp(-(t - dur) / .014)), 6) * (.45 + .55 * vel)
def bassghost(m, vel):
    n = int(.05 * SR); t = np.arange(n) / SR
    return fade(np.sin(TAU * hz(m) * 2 * t) * np.exp(-t / .012) * .5 + filt(noise(n) * np.exp(-t / .006), bp(300, 1800)) * .55) * vel

def epiano(m, dur, vel):
    """Two FM pairs: 1:1 for the body, its index follows the velocity and falls; 14:1 for the tine."""
    f = hz(m); n = int((dur + .25) * SR); t = np.arange(n) / SR; T = 1.5 * 2 ** ((60 - m) / 24)
    i1 = (.25 + 2.1 * vel ** 1.6) * np.exp(-t / (.35 * T)) + .12
    y = np.sin(TAU * f * t + i1 * np.sin(TAU * f * 1.0007 * t)) * np.exp(-t / T)
    y += .30 * np.sin(TAU * f * 1.002 * t + .4 * np.sin(TAU * f * 3 * t) * np.exp(-t / .2)) * np.exp(-t / (T * .8))
    r = 14 if f * 14 < 9000 else 7
    y += .17 * vel ** 2 * np.sin(TAU * f * t + .9 * np.sin(TAU * f * r * t) * np.exp(-t / .05)) * np.exp(-t / .12)
    y = np.tanh(1.1 * y + .18) - np.tanh(.18)                                                  # uneven pickup
    return fade(y * np.minimum(1, t / .0025) * np.where(t < dur, 1, np.exp(-(t - dur) / .06)), 10) * (.3 + .7 * vel)

def chank(ms, dur, vel, mute):
    """Muted funk guitar chord, strings a few milliseconds apart."""
    n = int((dur + .1) * SR); y = np.zeros(n)
    for i, m in enumerate(ms):
        s = string(hz(m), n / SR, .05 if mute else .55, .55, .13, 5000, .3); k = int(i * .0035 * SR); y[k:] += s[:n - k]
    t = np.arange(n) / SR; return fade(np.tanh(.6 * y) * np.where(t < dur, 1, np.exp(-(t - dur) / .012))) * vel

def harmonics(f0, amp, bright, form, K, slope=1., phase=None, fund=1.):
    """Additive voice, no aliasing: harmonic k has k^-slope, a formant curve and a brightness that moves."""
    n = len(f0); ph = np.cumsum(f0) / SR * TAU; q = 128; g = np.arange(0, n + q, q); idx = np.minimum(g, n - 1)
    fc, bc = f0[idx], bright[idx]; y = np.zeros(n); pos = np.arange(n); lf = np.log(np.array([a for a, _ in form])); lg = np.array([b for _, b in form])
    for k in range(1, K + 1):
        fr = fc * k; a = k ** -slope * 10 ** (np.interp(np.log(fr), lf, lg) / 20) * np.exp(-(k - 1) * bc) * np.clip((15000 - fr) / 3000, 0, 1) * (fund if k == 1 else 1)
        if a.max() < 1e-4: continue
        y += np.interp(pos, g, a) * np.sin(k * ph + (0 if phase is None else phase[k % len(phase)]))
    return y * amp

def line(notes, lead=.02, scoop=.7, glide=.035, vib=.22, rate=5.4, vdelay=.16, att=.03, rel=.07, gate=.93, dip=.35):
    """Pitch, loudness and vibrato curves of a monophonic phrase; notes = [(start, length, midi, vel)] in seconds."""
    n = int((notes[-1][0] + notes[-1][1] + .5) * SR); p = np.zeros(n); a = np.zeros(n); v = np.zeros(n); acc = np.zeros(n)
    prev_end, prev = -9, None
    for i, (t0, d, m, vel) in enumerate(notes):
        s = int(t0 * SR); e = int((notes[i + 1][0] if i + 1 < len(notes) else t0 + d + .5) * SR); t = np.arange(e - s) / SR
        leg = t0 - prev_end < .04 and prev is not None
        p[s:e] = m + ((prev - m) * np.exp(-t / glide * 2) if leg else -scoop * (.6 + .6 * vel) * np.exp(-t / .035))
        if i == 0: p[:s] = p[s]
        w = np.clip((t - vdelay) / .22, 0, 1); v[s:e] = w * (.7 + .5 * vel)
        g = d * gate if i + 1 < len(notes) and notes[i + 1][0] - (t0 + d) > .01 or i + 1 == len(notes) else d
        on = (1 - (dip + .35 * (vel > .9) if leg else 1) * np.exp(-t / att * 2.2)); off = np.where(t < g, 1, np.exp(-(t - g) / rel))
        a[s:e] = on * off * (.55 + .45 * vel) * (1 - .12 * np.clip(t / .7, 0, 1)); acc[s:e] = vel * np.exp(-t / .18)
        prev_end, prev = t0 + d, m
    t = np.arange(n) / SR; drift = np.interp(t, np.arange(0, t[-1] + 1, .23), RNG.normal(0, .035, int((t[-1] + 1) / .23) + 1)[:len(np.arange(0, t[-1] + 1, .23))])
    a = lfilter([1 - np.exp(-1 / SR / .004)], [1, -np.exp(-1 / SR / .004)], a)
    q = np.cumsum(rate * (1 + 2.2 * drift)) / SR * TAU                                         # the vibrato's speed wanders too
    return hz(p + drift + v * vib * np.sin(q)), a, v * np.sin(q - .6), acc

SAXF = [(80, -4), (250, 0), (520, 3), (800, 2), (1200, 2), (1900, -2), (2700, -5), (3600, -6), (6000, -16), (15000, -40)]
def sax(notes):
    f, a, vb, acc = line(notes, vib=.20)
    w = filt(noise(len(f)), lp(22, 1)); w /= w.std(); f = f * 2 ** (w * .035 / 12); a = a * (1 + .05 * np.clip(w, -2, 2))      # the reed is never quite steady
    br = .24 - .16 * np.clip(a, 0, 1) - .05 * acc - .02 * vb; n = len(f)
    y = harmonics(f, a, br, SAXF, 18, .5, None, .65) + .35 * harmonics(f * 2 ** (6 / 1200), a, br + .05, SAXF, 12, .6, [1.3, .2, 2.1], .65)
    breath = filt(noise(n), bp(700, 3000, 1)) * a * (.035 + .10 * acc)
    return np.tanh(.8 * y + .12) - np.tanh(.12) + breath
FLUTEF = [(80, 0), (900, 0), (1500, -4), (2500, -10), (5000, -18), (15000, -40)]
def shaku(notes):
    """Bamboo flute: strong fundamental, breath that rides on the pitch, wide late vibrato, blown attacks."""
    f, a, vb, acc = line(notes, scoop=1.3, glide=.07, vib=.34, rate=4.9, vdelay=.24, att=.055, rel=.11, dip=.45)
    a = a * (1 + .22 * vb); n = len(f); ph = np.cumsum(f) / SR * TAU
    y = harmonics(f, a, .55 - .25 * a, FLUTEF, 6, .7)
    nz = filt(noise(n), lp(260, 1)); nz2 = filt(noise(n), lp(260, 1))
    tone = (nz * np.sin(ph) + nz2 * .8 * np.sin(2 * ph + 1)) * 2.4
    air = filt(noise(n), bp(500, 2600, 1)) * .10
    return y + (tone * (.22 + .8 * acc ** 2) + air * (.6 + 2.2 * acc ** 2)) * a
def soft(notes):
    """Mellow synthesiser under the shamisen, gives its long notes a body."""
    f, a, vb, acc = line(notes, scoop=0, glide=.02, vib=.10, vdelay=.2, att=.02)
    return harmonics(f, a, np.full(len(f), .55), [(80, 0), (15000, 0)], 7, 1.1) * .8

BRASSF = [(80, -3), (400, 0), (900, 2), (1500, 3), (2200, 0), (3500, -5), (6000, -13), (15000, -36)]
def brass(ms, dur, vel, fall=False):
    n = int((dur + (.28 if fall else .12)) * SR); t = np.arange(n) / SR; out = np.zeros((2, n))
    a = np.minimum(1, t / .022) * (.72 + .28 * np.exp(-t / .07)) * np.where(t < dur, 1, np.exp(-(t - dur) / (.11 if fall else .03)))
    br = .46 - .38 * vel * np.minimum(1, t / .05) * (.6 + .4 * np.exp(-t / .16))
    for i, m in enumerate(ms):
        for j, c in enumerate((-7, 1, 8)):
            late = int(RNG.uniform(0, .007) * SR); bend = -RNG.uniform(.5, 1.1) * np.exp(-t / .024) + (-5 * np.clip((t - dur) / .28, 0, 1) ** 1.3 if fall else 0)
            y = harmonics(hz(m + c / 100 + bend), a, br, BRASSF, 16, .72, RNG.uniform(0, 6, 7)); y = np.concatenate([np.zeros(late), y])[:n]
            q = (np.clip(-.6 + .4 * i + .25 * (j - 1), -.9, .9) + 1) * np.pi / 4; out += y * np.array([[np.cos(q)], [np.sin(q)]])
    out = np.tanh(out * .5); out[:, -300:] *= np.linspace(1, 0, 300); return out

def pad(ms, dur):
    """Warm strings, five detuned voices per note, slow attack."""
    n = int((dur + .5) * SR); t = np.arange(n) / SR; out = np.zeros((2, n))
    a = np.minimum(1, t / .22) * np.where(t < dur, 1, np.exp(-(t - dur) / .16)); br = np.full(n, .10)
    for m in ms:
        for c in (-11, -4, 3, 10):
            y = harmonics(hz(m + c / 100 + .04 * np.sin(TAU * RNG.uniform(4, 5.5) * t + RNG.uniform(0, 6))), a, br, [(80, 0), (900, 0), (1800, -8), (4000, -24), (15000, -60)], 12, 1., RNG.uniform(0, 6, 7))
            q = (c / 13 * .9 + 1) * np.pi / 4; out += y * np.array([[np.cos(q)], [np.sin(q)]])
    return fade(out[0], 20) * np.array([[1.], [0]]) + fade(out[1], 20) * np.array([[0.], [1]])

def chime(m, vel):
    n = int(.9 * SR); t = np.arange(n) / SR; f = hz(m)
    return fade(np.sin(TAU * f * t + 1.1 * vel * np.exp(-t / .06) * np.sin(TAU * f * 3.5 * t)) * np.exp(-t / .22), 60) * np.minimum(1, t / .002) * vel

# drums
def sweep(n, f0, f1, k): t = np.arange(n) / SR; return np.sin(TAU * (f1 * t + (f0 - f1) / k * (1 - np.exp(-t * k))))
def kick(v):
    n = int(.32 * SR); t = np.arange(n) / SR
    y = np.tanh(1.8 * sweep(n, 190, 54, 38) * np.exp(-(t / .13) ** 1.3)) + filt(noise(n) * np.exp(-t / .004), bp(1500, 5500)) * .35 * v
    return fade(y + .25 * np.sin(TAU * 118 * t) * np.exp(-t / .05), 20) * v
def snare(v, ghost=False):
    n = int((.1 if ghost else .24) * SR); t = np.arange(n) / SR
    tone = sweep(n, 260, 196, 60) * np.exp(-t / .05) + .6 * np.sin(TAU * 341 * t) * np.exp(-t / .035) + .3 * np.sin(TAU * 517 * t) * np.exp(-t / .02)
    wires = filt(noise(n), bp(1400, 8200, 1)) * (np.exp(-t / (.02 if ghost else .065)) + .25 * np.exp(-t / .012))
    y = np.tanh(1.3 * (tone * .8 + wires * (.45 if ghost else .8) + filt(noise(n) * np.exp(-t / .003), hp(2500)) * .4 * v))
    return fade(y) * v
METAL = np.array([205.3, 304.4, 369.6, 522.7, 540, 800, 1123, 1471.])
def metal(n, base=1.): t = np.arange(n) / SR; return sum(np.sign(np.sin(TAU * f * base * t + i)) for i, f in enumerate(METAL)) / 8
def hat(v, open_=False):
    n = int((.32 if open_ else .07) * SR); t = np.arange(n) / SR
    y = filt(metal(n, 1.9) * .8 + noise(n) * .7, np.vstack([hp(6200), lp(11000, 1)]))
    return fade(y * np.exp(-t / (.11 if open_ else .014 + .012 * v)), 10) * v
def ride(v, bell_=False):
    n = int(.8 * SR); t = np.arange(n) / SR; r = np.random.default_rng(5); y = np.zeros(n)
    for f in r.uniform(2600, 9500, 26): y += np.sin(TAU * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(.05, .32)) * r.uniform(.3, 1)
    if bell_: y += 3 * sum(np.sin(TAU * f * t) * np.exp(-t / .2) for f in (1130, 1720, 2610))
    return fade(y / 9 + filt(noise(n) * np.exp(-t / .004), hp(4000)) * .4, 60) * v
def crash(v, dur=1.7):
    n = int(dur * SR); t = np.arange(n) / SR; out = []
    for s in (7, 8):
        r = np.random.default_rng(s); y = filt(r.normal(0, 1, n), bp(2500, 10500, 1)) * .8
        for f in r.uniform(900, 8000, 40): y += .16 * np.sin(TAU * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(.2, .8))
        out.append(fade(y * np.exp(-t / .42) * np.minimum(1, t / .002), 200) * v)
    return np.array(out)
def tom(f, v):
    n = int(.4 * SR); t = np.arange(n) / SR
    y = sweep(n, f * 1.5, f, 28) * np.exp(-t / .13) + .35 * np.sin(TAU * f * 1.59 * t) * np.exp(-t / .06) + filt(noise(n) * np.exp(-t / .01), bp(400, 4000, 1)) * .45
    return fade(np.tanh(1.3 * y), 40) * v
def don(v, big):
    """Taiko: circular membrane modes with a pitch that falls, the stick, and the wooden shell."""
    n = int((1. if big else .5) * SR); t = np.arange(n) / SR; f = 66 if big else 98; y = np.zeros(n)
    for r, a, d in ((1, 1, .26), (1.59, .6, .13), (2.14, .45, .09), (2.30, .3, .08), (2.65, .28, .06), (3.16, .2, .045), (3.6, .16, .035)):
        d *= 1 if big else .6; y += a * sweep(n, f * r * (1.45 + .15 * v), f * r, 26) * np.exp(-t / d)
    y += filt(noise(n) * np.exp(-t / .012), bp(180, 1600, 1)) * .8 * v + filt(noise(n) * np.exp(-t / .003), bp(900, 4000, 1)) * .4 * v
    y += .22 * np.sin(TAU * 212 * t) * np.exp(-t / .09) + .14 * np.sin(TAU * 318 * t) * np.exp(-t / .06)
    return fade(np.tanh(1.25 * y), 50) * v
def shime(v, f=430):
    n = int(.2 * SR); t = np.arange(n) / SR
    y = sweep(n, f * 1.18, f, 70) * np.exp(-t / .035) + .5 * np.sin(TAU * f * 1.72 * t) * np.exp(-t / .022) + .3 * np.sin(TAU * f * 2.4 * t) * np.exp(-t / .014)
    return fade(np.tanh(1.2 * (y + filt(noise(n) * np.exp(-t / .006), bp(800, 4500, 1)) * .7))) * v
def rim(v):
    n = int(.07 * SR); t = np.arange(n) / SR
    return fade(np.sin(TAU * 830 * t) * np.exp(-t / .010) + .5 * np.sin(TAU * 1270 * t) * np.exp(-t / .007) + filt(noise(n) * np.exp(-t / .002), bp(700, 4000, 1)) * .8) * v
def kane(v):
    n = int(.35 * SR); t = np.arange(n) / SR
    return fade(sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((1870, 1, .07), (2790, .6, .05), (4030, .5, .04), (5610, .3, .03))) * .5, 40) * v
def clapper(v):
    """Hyoshigi, the wooden blocks of the theatre."""
    n = int(.14 * SR); t = np.arange(n) / SR
    return fade(np.sin(TAU * 1180 * t) * np.exp(-t / .022) + .6 * np.sin(TAU * 1930 * t) * np.exp(-t / .013) + .25 * filt(noise(n) * np.exp(-t / .003), hp(1500))) * v

# ------------------------------------------------------------------ performance

def seconds(notes, t0bar, late=0.):
    """Score notes -> (start, length, midi, velocity) in seconds from the first sample of bar t0bar."""
    out = []
    for bar, s, l, m, grace, acc in notes:
        a = when(bar, s, .003) / SR + late; b = when(bar, s + l) / SR + late; v = .95 if acc else .62 + .12 * (s % 4 == 0) + RNG.uniform(-.05, .05)
        out.append([a - t0bar * BAR / SR + .05, b - a, m, v])
    return out                                                              # .05 s lead-in, taken off again in place()
def voice(bus, fn, notes, gain, pan, late=0., shift=0):
    b0 = notes[0][0]; y = fn([(a, d, m + shift, v) for a, d, m, v in seconds(notes, b0, late)])
    bus.add(y, b0 * BAR - int(.05 * SR), gain, pan)
def pluck(bus, notes, gain, pan, fn=shamisen):
    for bar, s, l, m, grace, acc in notes:
        v = np.clip((.95 if acc else .66 + .1 * (s % 4 == 0)) + RNG.uniform(-.06, .06), 0, 1); at = when(bar, s, .003); d = l * STEP / SR
        if grace: bus.add(fn(m - 2, .05, .5), at - int(.045 * SR), gain * .8, pan)
        bus.add(fn(m, d * (.9 if l < 4 else .55), v), at, gain, pan)
        if l >= 4:                                                          # long notes are struck again, softly then louder
            for i, k in enumerate(range(2, l)):
                if l >= 5 and k < 3: continue
                bus.add(fn(m, STEP / SR * .8, .34 + .07 * i), when(bar, s + k, .004), gain * .8, pan)

def bars(notes, a, b): return [x for x in notes if a <= x[0] < b]

def perform():
    B = {k: Bus() for k in 'taiko drums bass ep guitar brass pad shamisen koto shaku sax soft fx'.split()}
    # leads
    pluck(B['shamisen'], HOOK, 1, -.16); voice(B['soft'], soft, HOOK, 1, .1, shift=0)
    voice(B['sax'], sax, ANSWER, 1, .14, .006)
    voice(B['sax'], sax, HOOK2, 1, .14, .006); pluck(B['shamisen'], HOOK2, .55, -.35)
    a, b = bars(ANSWER2, 12, 14), bars(ANSWER2, 14, 16)
    pluck(B['shamisen'], a, .95, -.16); voice(B['soft'], soft, a, 1, .1)
    voice(B['sax'], sax, b, 1, .14, .006); pluck(B['shamisen'], b, .5, -.35)
    voice(B['shaku'], shaku, bars(BRIDGE, 16, 20), 1, -.05)
    hi = bars(BRIDGE, 20, 24); voice(B['sax'], sax, hi, 1, .16, .006); voice(B['shaku'], shaku, hi, .62, -.25, shift=12)
    for p in (bars(SOLO_SH, 24, 26), bars(SOLO_SH, 28, 29)): pluck(B['shamisen'], p, .66, -.16); voice(B['soft'], soft, p, .62, .1)
    for p in (bars(SOLO_SX, 26, 28), bars(SOLO_SX, 29, 30)): voice(B['sax'], sax, p, 1, .14, .006)
    voice(B['sax'], sax, RIFF, .9, .14, .004); pluck(B['shamisen'], RIFF, .9, -.2)
    for bar, s, l, m, _, _ in KOTO: B['koto'].add(koto(m, .5 + .03 * (s % 5)), when(bar, s, .004), 1, -.5 + .04 * (m - 60) / 2)
    for bar, scale in ((8, 'G4 B4 Eb5 F5 G5 B5'), (24, 'D4 F#4 Bb4 C5 Eb5 F#5 Bb5'), (32, 'G4 B4 Eb5 F5 G5 B5')):   # sweeps into the sections
        w = scale.split()
        for i, k in enumerate(w): B['koto'].add(koto(midi(k), .45 + .06 * i), bar * BAR - int((len(w) - i) * .042 * SR), .8, -.6 + .15 * i)
    # keys, guitar, pad
    for bar, s, l, v, ms in keys():
        for i, x in enumerate(ms):
            B['ep'].add(epiano(x, l * STEP / SR * .92, np.clip(v + .05 * (i == len(ms) - 1) + RNG.uniform(-.07, .05), .2, 1)), when(bar, s, .003) + int(i * .0025 * SR), .5, 0)
    for bar in range(BARS):
        if bar < 16 or bar >= 24:
            for s, c in enumerate(('m.mC m.mm .mC. m.Cm', 'm.mm .mCm m.mC .m.C')[bar % 2].replace(' ', '')):
                if c != '.':
                    ms = [midi(x) + (12 if midi(x) < 58 else 0) for x in CH[band_chord(bar, s)][3].split()][1:]; ms = [x for x in ms if not any(rubs(x, q) for q in tune_at(bar * 16 + s, 1))]
                    B['guitar'].add(chank(sorted(ms), STEP / SR * (.3 if c == 'm' else .75), RNG.uniform(.3, .45) if c == 'm' else .85, c == 'm'), when(bar, s, .003), 1, .5)
        if 16 <= bar < 24:
            for h in range(len(CHART[bar])):
                c = CHART[bar][h]; w = 16 // len(CHART[bar])
                B['pad'].add(pad([midi(x) + (12 if midi(x) < 55 else 0) for x in CH[c][3].split()], w * STEP / SR * .97), when(bar, h * 8), .3)
    # bass
    lastm = None
    def root(c): r = midi(CH[c][0] + '1'); return r if r >= 28 + 2 else r + 12     # F#1 .. F2
    for bar in range(BARS):
        for w in BASSP[BASSB[bar]].split():
            s, dg, l = re.match(r'(\d+):?([R8573xaA])(\d)$', w).groups(); s, l = int(s), int(l); c = chord_at(bar, s); r = root(c); at = when(bar, s, .0025) + int(.003 * SR)
            if dg == 'x': B['bass'].add(bassghost(r, RNG.uniform(.35, .55)), at); continue
            nxt = root(chord_at(bar, (s // 8 + 1) * 8)); tones = pcs(CH[c][1])
            third = next(i for i in (4, 3, 5) if (r + i) % 12 in tones); sev = next((i for i in (10, 11, 9) if (r + i) % 12 in tones), 12)
            m = {'R': r, '8': r + 12, '5': r + FIFTH.get(c, 7), '7': r + sev, '3': r + third}.get(dg)
            if dg in 'aA':                                                 # last note before the change: a step from its root
                opts = [nxt - 1, nxt + 1, nxt - 2, nxt + 2] if dg == 'a' else [nxt + 1, nxt - 1, nxt + 2, nxt - 2]
                m = next((o for o in opts if o % 12 in tones | pcs(CH[c][2])), opts[0])
            v = {'8': .92, 'R': .85}.get(dg, .7) + RNG.uniform(-.05, .05)
            B['bass'].add(bassnote(m, l * STEP / SR * (.55 if dg == '8' else .88), v, 1. if dg == '8' else .45 if s == 0 else .25), at, .9 if dg == '8' else 1); NOTES['bass'].append((bar * 16 + s, l, m, dg in 'aA'))
    # brass answers, mostly where the tune breathes: bar, step, length, velocity, fall
    for bar, s, l, v, fl in [(1, 11, 1, .7, 0), (3, 0, 1, .7, 0), (6, 9, 1, .6, 0), (6, 14, 2, .85, 1), (7, 14, 1, .9, 0),
                             (8, 0, 2, .8, 0), (9, 3, 1, .6, 0), (11, 6, 1, .7, 0), (11, 8, 3, .75, 0), (13, 0, 1, .7, 0), (13, 8, 1, .7, 0), (14, 11, 1, .6, 0), (15, 8, 2, .75, 0), (15, 12, 4, .9, 0),
                             (19, 13, 1, .6, 0), (20, 0, 2, .7, 0), (21, 3, 1, .55, 0), (21, 8, 2, .7, 0), (23, 8, 2, .7, 0), (23, 11, 4, .85, 1),
                             (25, 14, 2, .7, 0), (27, 8, 1, .7, 0), (27, 14, 2, .85, 1), (28, 14, 2, .75, 0), (29, 14, 1, .6, 0),
                             (30, 0, 1, .9, 0), (30, 3, 2, .9, 0), (30, 8, 1, .9, 0), (30, 11, 2, .95, 0), (31, 0, 1, .95, 0), (31, 3, 2, .9, 0), (31, 8, 1, .95, 0), (31, 11, 3, 1., 1)]:
        ms = [midi(x) for x in CH[band_chord(bar, s)][3].split()]; ms = sorted({m + 12 if m < 61 else m for m in ms}); t = tune_at(bar * 16 + s, l)
        ms = [m for m in ms if m + 1 not in ms and not any(rubs(m, q) or (m > q - 2 and bar < 20) for q in t)]
        if bar >= 30 and t: ms = [m for m in ms if m < t[0] - 1][-3:] + [t[0]]    # the section carries the riff
        B['brass'].add(brass(ms, l * STEP / SR * .8, v, fl), when(bar, s, .002), .8); NOTES['brass'] += [(bar * 16 + s, l, m, False) for m in ms]
    # drum kit
    VEL = {'X': 1., 'x': .78, 'o': .5, 'g': .3, 'O': .8}
    for bar in range(BARS):
        sec = 0 if bar < 16 else 1 if bar < 24 else 2; K = (KICK, KICKB, KICKC)[sec][bar % 4]; Sn = (SNARE, SNAREB, SNAREC)[sec][bar % 4]; fill = bar in (7, 15, 23, 31)
        if bar == 30: K, Sn = 'X..X..x.X..X..x.', 'X..XgggxX..Xgxgx'
        if fill: K = FILLS[bar][0]; Sn = {7: '....X..g....', 15: '....X..g', 23: '....X..gX.g.', 31: 'X..X..g.X..X'}[bar].ljust(16, '.')
        if bar in PUSH and K[14] == '.': K = K[:14] + 'x' + K[15:]                # the kick marks the push
        for s in range(16):
            if K[s] != '.': B['drums'].add(kick(VEL[K[s]] + RNG.uniform(-.04, 0)), when(bar, s, .001), .95)
            if Sn[s] != '.':
                g = Sn[s] == 'g'; B['drums'].add(snare(VEL[Sn[s]] + RNG.uniform(-.05, .02), g), when(bar, s, .002) + int(.004 * SR), .75, .05)
            h = HAT[bar % 4][s]
            if sec == 1:
                if s % 4 == 2: B['drums'].add(hat(.62, True), when(bar, s, .002), .36, .3)
                elif s % 2 == 0 or s == (7, 15, 9, 3)[bar % 4]: B['drums'].add(ride(.5 + .2 * (s % 4 == 0), bar % 4 == 3 and s % 8 == 0), when(bar, s, .003), .32, .35)
            elif h != '.' and not (fill and s > 11 and bar != 31):
                B['drums'].add(hat(VEL[h] * RNG.uniform(.85, 1.05), h == 'O'), when(bar, s, .002), .50, .3)
        if bar in (0, 8, 16, 24): B['drums'].add(crash(.8), when(bar, 0), .34)
        if bar in (4, 12, 20, 28): B['drums'].add(crash(.5, 1.1), when(bar, 0), .26)
    for bar, seq in {7: [(12, 0), (13, 1), (14, 2), (15, 3)], 15: [(8, 0), (9, 0), (11, 1), (12, 2), (13, 2), (14, 3), (15, 3)], 23: [(10, 0), (11, 0), (12, 1), (13, 2), (14, 2), (15, 3)]}.items():
        for s, k in seq: B['drums'].add(tom((230, 180, 140, 105)[k], .75 + .04 * (s - 8)), when(bar, s, .002), .6, -.4 + .28 * k)
    # taiko: the old menu beat (don . . don . . don . don . . don don . don) carries on, now as 16ths
    for bar in range(BARS):
        sec = bar // 8; big = TAIKO['a' if bar % 2 == 0 or sec == 3 else 'b'].replace(' ', ''); small = TAIKO['s%d' % (1 + bar % 2)].replace(' ', '')
        if sec == 2: big = TAIKO['b'].replace(' ', '')
        if bar == 30: big = 'D..D..d.D..D..d.'
        if bar == 31: big, small = 'D..D..d.D..D.ddd', 'ssssssssssssssss'
        for s in range(16):
            if big[s] != '.': B['taiko'].add(don((.95 if big[s] == 'D' else .7) * RNG.uniform(.9, 1), big[s] == 'D'), when(bar, s, .003), .9, -.12 if big[s] == 'D' else .18)
            if small[s] != '.' and (sec != 2 or s % 4 == 3):
                v = (.62 if small[s] == 's' else .34) * (.55 + .5 * s / 16 if bar == 31 else 1); B['taiko'].add(shime(v * RNG.uniform(.88, 1.05), 430 if s % 3 else 455), when(bar, s, .003), .42, -.38)
            if s % 8 == 4 and sec in (0, 1, 3): B['taiko'].add(rim(.4), when(bar, s, .003), .5, .4)
            if sec in (1, 3) and s in (2, 6, 10, 14): B['taiko'].add(kane(.35 if s % 8 == 2 else .22), when(bar, s, .003), .28, .55)
    for i in range(6): B['taiko'].add(shime(.3 + .09 * i, 500), when(15, 12) + int(i * STEP * 4 / 6), .45, -.38)
    # colour: wooden clappers that speed up into B, reversed cymbals, chimes in A', risers
    t = 0.
    for i in range(9): B['fx'].add(clapper(.3 + .06 * i), 14 * BAR + int(t * STEP), .30, .45 - .1 * i); t += 5.2 * .8 ** i
    for bar, d in ((8, .9), (16, 1.7), (24, 1.2), (32, 1.2)):
        y = crash(.7, d)[:, ::-1] * np.linspace(0, 1, int(d * SR)) ** 1.5; y[:, -200:] *= np.linspace(1, 0, 200); B['fx'].add(y, bar * BAR - y.shape[1], .22)
    for bar in range(8, 14):
        for i, s in enumerate((3, 7, 10, 15)):
            v = [midi(x) + 12 for x in CH[band_chord(bar, s)][3].split()]; v = [x for x in v if not any(rubs(x, q) for q in tune_at(bar * 16 + s, 2))]; B['fx'].add(chime(v[(i * 3 + bar) % len(v)], .5), when(bar, s, .003), .11, (-.7, .7)[i % 2])
    n = 2 * BAR; t = np.arange(n) / SR; x = t / t[-1]; w = filt(noise(n), bp(500, 3000, 1)) * x ** 3 * .12
    B['fx'].add(fade(w * (1 + .5 * np.sin(TAU * SR / STEP / 2 * t))), 14 * BAR, .5)
    return {k: b.x for k, b in B.items()}
NOTES = {'bass': [], 'brass': []}

# ------------------------------------------------------------------ mix

def space(t60, pre, hf, seed, early=()):
    """Stereo impulse response: early taps, then noise whose high bands die sooner."""
    r = np.random.default_rng(seed); n = int((t60 * 1.15 + pre) * SR); t = np.arange(n) / SR; h = np.zeros((2, n)); p = int(pre * SR)
    for ch in range(2):
        for (a, b), k in zip(((120, 500), (500, 1800), (1800, 5000), (5000, 9000)), (1., 1., .8 * hf, .55 * hf)):
            z = filt(r.normal(0, 1, n - p), bp(a, b, 1)); h[ch, p:] += z * np.exp(-6.91 * t[:n - p] / (t60 * k)) * np.minimum(1, t[:n - p] / .012) * (1 if a < 1800 else .7)
        for ms, g in early: h[ch, int((ms + r.uniform(-2, 2)) * SR / 1000)] += g * r.choice([-1, 1]) * 12
    return rfft(h / np.sqrt((h ** 2).sum(1, keepdims=True)), N)
def echo(x, steps, fb, times=5):
    """Tempo echo, side to side."""
    y = np.zeros_like(x); s = x
    for i in range(times): s = eq(np.roll(s[::-1], int(steps * STEP), 1), hp(300, 1), lp(3500, 1)) * (1 if i == 0 else fb); y += s
    return y
def chorus(x, ms, depth, cyc):
    pos = np.arange(N); out = []
    for ch in range(2): out.append(np.interp((pos - (ms + depth * np.sin(TAU * cyc * pos / N + ch * np.pi / 2)) * SR / 1000) % N, pos, x[ch], period=N))
    return np.array(out)

# loudness of the finished stem (LUFS, gated: while it plays), room send, hall send, equaliser
MIX = {
 'drums':    (-17.2, .10, .02, [hp(35), bell(60, -2, .8), bell(320, -2, 1), bell(3500, 1.5, .7)]),
 'taiko':    (-19.5, .16, .10, [hp(45), bell(68, -3, .8), bell(230, 2.5, .8)]),
 'bass':     (-18, .00, .00, [hp(38), bell(65, -2.5, .8), bell(240, 3, .8), bell(700, 2, 1), lp(5500, 1)]),
 'ep':       (-19.8, .10, .10, [hp(140), bell(350, -1.5, 1), bell(2200, -1.5, .8), lp(7000, 1)]),
 'guitar':   (-27.3, .10, .05, [hp(300), bell(1500, 2, .8), lp(6000, 1)]),
 'brass':    (-20.8, .15, .12, [hp(180), bell(1900, -2, .8), lp(8000, 1)]),
 'pad':      (-25.5, .00, .25, [hp(220), lp(3500, 1)]),
 'shamisen': (-17.8, .14, .10, [hp(200), bell(2300, -4, .8), lp(8000, 1)]),
 'koto':     (-23.5, .12, .25, [hp(180), bell(2300, -3, .8), lp(8000, 1)]),
 'shaku':    (-19, .08, .30, [hp(250), bell(2300, -2, .8), lp(8000, 1)]),
 'sax':      (-18.2, .12, .16, [hp(200), bell(2100, -4, .6), lp(8000, 1)]),
 'soft':     (-23.5, .10, .15, [hp(200)]),
 'fx':       (-29, .10, .25, [hp(250), bell(2300, -4, .7), lp(9000, 1)]),
}
def mix(B):
    pos = np.arange(N); S = {}
    lfo = np.sin(TAU * 256 * pos / N)                                    # electric piano: tremolo from side to side, 4.5 Hz
    B['ep'] = chorus(B['ep'], 9, 1.6, 40) * .45 + B['ep'] * .8; B['ep'] *= np.stack([1 + .22 * lfo, 1 - .22 * lfo])
    wah = .5 + .5 * np.sin(TAU * 64 * pos / N); g = B['guitar']; B['guitar'] = eq(g, bp(500, 1300, 1)) * (1 - wah) * 1.6 + eq(g, bp(900, 2400, 1)) * wah * 1.4 + .25 * g
    B['bass'], _ = comp(B['bass'], -16, 4, .006, .09, 3)
    B['drums'] = B['drums'] * .7 + .45 * np.tanh(2.2 * B['drums']) * .6
    for k, h in (('shamisen', 1.5), ('koto', 1.7), ('guitar', 1.7), ('fx', 2.)):                 # rounds the plucks' spikes, keeps their ring
        r = h * np.percentile(np.abs(B[k])[np.abs(B[k]) > 1e-3], 98); B[k] = r * np.tanh(B[k] / r)
    for k, (db, _, _, q) in MIX.items(): S[k] = eq(B[k], *q); S[k] *= 10 ** ((db - lufs(S[k])) / 20)
    k = eq(B['drums'], lp(110)).mean(0); e = np.sqrt(np.maximum(eq(k ** 2, lp(14, 1)), 0)); duck = 1 - .22 * np.clip(e / (np.percentile(e, 98) + 1e-9), 0, 1)
    for q in ('bass', 'ep', 'pad'): S[q] *= duck
    e = np.sqrt(np.maximum(eq(sum(kweight(S[q]) for q in ('shamisen', 'sax', 'shaku', 'soft')).mean(0) ** 2, lp(1.5, 1)), 0)); lean = 1 - .22 * np.clip(e / np.percentile(e, 70), 0, 1)
    for q in ('ep', 'brass', 'pad', 'guitar'): S[q] *= lean                 # up to 2 dB, slow
    room = space(.42, .004, .9, 1, ((7, .5), (13, .42), (19, .35), (29, .25))); hall = space(1.7, .024, .8, 2, ((31, .3), (47, .2)))
    sr = sum(S[k] * MIX[k][1] for k in S); sh = sum(S[k] * MIX[k][2] for k in S)
    sh = sh + echo(S['sax'] * .10 + S['shamisen'] * .10 + S['shaku'] * .10 + S['koto'] * .16 + S['fx'] * .2, 3, .42)
    S['space'] = eq(irfft(rfft(sr) * room, N) * 1.3 + irfft(rfft(sh) * hall, N) * 1.5, hp(170), bell(2200, -3, .8), lp(7500, 1))
    S['space'] = S['space'] * 10 ** ((-25.5 - lufs(S['space'])) / 20) + echo(S['sax'] * .16 + S['shamisen'] * .13 + S['koto'] * .2 + S['shaku'] * .14, 3, .4)
    return S

KW = []
def kweight(x):
    if KW: return irfft(rfft(x) * KW[0], N)
    a = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585]]); b = np.array([[1, -2, 1, 1, -1.99004745483398, .99007225036621]])
    KW.append(sosfreqz(np.vstack([a, b]), FREQ, fs=48000)[1]); return kweight(x)
def lufs(x):
    y = (kweight(x) ** 2).sum(0); w, h = int(.4 * SR), int(.1 * SR); c = np.concatenate([[0], np.cumsum(np.concatenate([y, y[:w]]))])
    p = np.array([(c[i + w] - c[i]) / w for i in range(0, N, h)]) + 1e-12; L = -.691 + 10 * np.log10(p); p = p[L > -70]; L = L[L > -70]
    return -.691 + 10 * np.log10(p[L > -.691 + 10 * np.log10(p.mean()) - 10].mean()) if len(p) else -99
def truepeak(x): return 20 * np.log10(np.abs(resample_poly(np.concatenate([x[:, -99:], x, x[:, :99]], 1), 4, 1, axis=1)).max())

def master(x, target=-14.5, ceiling=-1.7):
    x = eq(x, hp(32), bell(55, -1, .8), bell(2000, -1.8, .7), shelf(9000, -1, True)); x *= 10 ** ((-16 - lufs(x)) / 20)
    x, gr = comp(x, -17, 2., .018, .16)
    x = np.tanh(x * 1.15) / 1.15
    for _ in range(2):
        x = x * 10 ** ((target - lufs(x)) / 20); y = np.abs(resample_poly(np.concatenate([x[:, -64:], x, x[:, :64]], 1), 4, 1, axis=1)).max(0)[256:-256].reshape(-1, 4).max(1)
        g = np.minimum(1, 10 ** (ceiling / 20) / np.maximum(y, 1e-9)); w = 221; g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1, mode='wrap'), w, mode='wrap')   # looks ahead 5 ms
        x = x * g
    return x, gr.min(), 20 * np.log10(g.min())

# ------------------------------------------------------------------ theory check

def check():
    bad = 0; tot = {'chord': 0, 'tension': 0, 'passing': 0}
    allm = [(n, *x) for n, l in LEADS.items() for x in l]
    seq = sorted(((b * 16 + s, l, m, n) for n, b, s, l, m, *_ in allm)); koto_ = [(b * 16 + s, l, m, 'koto') for b, s, l, m, *_ in KOTO]
    for part, group in (('lead', seq), ('koto', koto_)):
        for i, (at, l, m, n) in enumerate(group):
            c = band_chord(at // 16, at % 16); r, ct, tn, _ = CH[c]
            nc = CH[band_chord(at // 16, 14)]
            if at // 16 in PUSH and at % 16 + l > 14 and m % 12 not in pcs(nc[1] + ' ' + nc[2]): bad += 1; print(f"  BAD {part} bar {at//16+1} step {at%16} midi {m} against the pushed {band_chord(at//16, 14)}")
            if m % 12 in pcs(ct): tot['chord'] += 1; continue
            if m % 12 in pcs(tn): tot['tension'] += 1; continue
            nx = group[(i + 1) % len(group)][2]; ok = l <= 2 and abs(nx - m) <= 2; tot['passing'] += 1
            if not ok: bad += 1
            print(f"  {'ok ' if ok else 'BAD'} {part} bar {at//16+1} step {at%16} {c}: midi {m} length {l}, next {nx:+d}".replace('+', ''))
    print('melody notes', tot, 'unresolved', bad)
    KEYS = keys()
    # minor ninths (and close semitones) between the tune and the keys / brass that sound with it
    for at, l, m, n in seq:
        bar, s = at // 16, at % 16; mm = m
        for cb, cs, cl, _, ms in KEYS:
            ov = min(at + l, cb * 16 + cs + cl) - max(at, cb * 16 + cs)
            for x in ms if ov >= 1 else ():
                if rubs(mm, x): print(f'  rub: bar {bar+1} step {s} {n} {m} over keys {x} ({band_chord(cb, cs)}), {ov} steps')
        for bs, bl, bm, _ in NOTES['brass']:
            ov = min(at + l, bs + bl) - max(at, bs)
            if ov >= 1 and rubs(mm, bm): print(f'  rub: bar {bar+1} step {s} {n} {m} with brass {bm}, {ov} steps')
        for bs, bl, bm, ap in NOTES['bass']:
            ov = min(at + l, bs + bl) - max(at, bs)
            if ov >= 2 and not ap and (mm - bm) % 12 == 1: print(f'  rub: bar {bar+1} step {s} {n} {m} over bass {bm}, {ov} steps')
    return bad

def write(path, x):
    d = np.clip(np.round(x.T * 32767 + np.random.default_rng(1).triangular(-1, 0, 1, x.T.shape) * .5), -32768, 32767).astype('<i2')
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

def main():
    t0 = time.time(); B = perform(); print(f'notes {time.time()-t0:.1f}s')
    if check(): sys.exit('the melody has unresolved notes')
    if '--check' in sys.argv: return
    S = mix(B); x = sum(S.values()); y, gr, lim = master(x); print(f'mix {time.time()-t0:.1f}s, compressor {gr:.1f} dB, limiter {lim:.1f} dB')
    for k in S: print(f'  {k:9s} {lufs(S[k]):6.1f} LUFS')
    print(f'  master {lufs(y):.2f} LUFS, true peak {truepeak(y):.2f} dB, crest {20*np.log10(np.abs(y).max()/np.sqrt((y**2).mean())):.1f} dB')
    write(f'{HERE}/loop.wav', y); pre = SR // 2; tmp = f'{HERE}/_padded.wav'; write(tmp, np.concatenate([y[:, -pre:], y, y[:, :pre]], 1))
    subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-i', tmp, '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '96k', '-compression_level', '0', '-joint_stereo', '1', '-ar', '44100', f'{HERE}/song.mp3'], check=True); os.remove(tmp)
    chart = [' '.join(c).replace('C7alt2', 'C7#5b9').replace('C7alt', 'C7#5b9').replace('G7alt', 'G7#5b9').replace('B7alt', 'B7#5#9').replace('D7alt', 'D7#5b9').replace('m9b', 'm9').replace('maj9b', 'maj9') for c in CHART]
    json.dump({'bpm': BPM, 'pre': .5, 'loop': N / SR, 'key': 'C minor / Eb major, B section G major', 'chart': {'A': chart[:8], "A'": chart[8:16], 'B': chart[16:24], 'C': chart[24:]}}, open(f'{HERE}/meta.json', 'w'), indent=1)
    if '--stems' in sys.argv:
        os.makedirs(f'{HERE}/stems', exist_ok=True)
        for k in S: write(f'{HERE}/stems/{k}.wav', S[k])
    print(f'done {time.time()-t0:.1f}s')

if __name__ == '__main__': main()
