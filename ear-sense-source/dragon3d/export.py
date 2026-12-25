"""Raw linear frames -> straight RGBA PNG frames, contact sheets and meta.json.

  python export.py frames bite p [first last]     grade and write PNGs
  python export.py sheets                          contact sheets, checks and meta.json
"""
import sys, os, json, glob, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from post import HERE, finish, over, u8, blur

N = {'bite': 34, 'play': 42}
COVER = {'bite': (23, 25), 'play': (32, 34)}


def tracks(name):
    """Fade and darkness tracks shared with the choreography (written to work/tracks.json by dragon.py)."""
    return json.load(open(f'{HERE}/work/tracks.json'))[name]


def frame(job):
    name, fmt, i, out = job
    raw = np.load(f'{HERE}/work/{name}_{fmt}/{i:03d}.npy').astype(np.float32)
    T = tracks(name)
    vis, veil = T['vis'][i], T['veil'][i]
    s = finish(raw, 1.0, vis, veil)
    lo, hi = COVER[name]
    if lo <= i <= hi:
        s[..., :3] = s[..., :3] * s[..., 3:]; s[..., 3] = 1
    Image.fromarray(u8(s), 'RGBA').save(f'{out}/{i:03d}.png', compress_level=6)


def sheet(name, fmt, path, w, cols, bg=(26 / 255, 5 / 255, 8 / 255), frames=None):
    fs = [f'{HERE}/{name}_{fmt}/{i:03d}.png' for i in (frames or range(N[name]))]
    fs = [f for f in fs if os.path.exists(f)]
    ims = []
    for f in fs:
        a = np.asarray(Image.open(f), np.float32) / 255
        im = Image.fromarray(u8(over(a, bg)))
        ims.append(np.asarray(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)))
    h = ims[0].shape[0]
    rows = -(-len(ims) // cols)
    S = np.zeros((rows * (h + 4), cols * (w + 4), 3), np.uint8)
    for k, im in enumerate(ims):
        r, c = divmod(k, cols)
        S[r * (h + 4):r * (h + 4) + h, c * (w + 4):c * (w + 4) + w] = im
    if path:
        Image.fromarray(S).save(path, quality=88)
    return S


if __name__ == '__main__':
    if sys.argv[1] == 'frames':
        name, fmt = sys.argv[2:4]
        a, b = (int(x) for x in sys.argv[4:6]) if len(sys.argv) > 5 else (0, N[name])
        out = f'{HERE}/{name}_{fmt}'; os.makedirs(out, exist_ok=True)
        jobs = [(name, fmt, i, out) for i in range(a, b) if os.path.exists(f'{HERE}/work/{name}_{fmt}/{i:03d}.npy')]
        with ProcessPoolExecutor(6) as ex:
            list(ex.map(frame, jobs))
    else:
        sheet('bite', 'p', f'{HERE}/contact_bite.jpg', 200, 8)
        sheet('play', 'p', f'{HERE}/contact_play.jpg', 200, 8)
        L = [sheet(n, 'l', None, 240, 8) for n in N]
        Image.fromarray(np.vstack(L)).save(f'{HERE}/contact_l.jpg', quality=88)
        meta = {}
        for n in N:
            for fmt in 'pl':
                full = [i for i in range(N[n]) if (np.asarray(Image.open(f'{HERE}/{n}_{fmt}/{i:03d}.png'))[..., 3] == 255).all()]
                am = [int(np.asarray(Image.open(f'{HERE}/{n}_{fmt}/{i:03d}.png'))[..., 3].max()) for i in (0, N[n] - 1)]
                print(n, fmt, 'fully opaque frames', full, 'max alpha first/last', am)
                assert all(i in full for i in range(COVER[n][0], COVER[n][1] + 1))
            meta[n] = {'n': N[n], 'cover': list(COVER[n]), 'fps': 24}
        json.dump(meta, open(f'{HERE}/meta.json', 'w'))
        print(meta)
