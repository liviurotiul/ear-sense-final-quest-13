"""Bloom, tone and straight-alpha export for the raw linear frames (numpy + scipy)."""
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

HERE = os.path.dirname(os.path.abspath(__file__))


def blur(img, s):
    """Gaussian of a float image; large radii run on a reduced copy."""
    d = max(1, int(s // 3))
    H, W = img.shape[:2]
    if d > 1:
        h, w = -(-H // d), -(-W // d)
        pad = np.pad(img, ((0, h * d - H), (0, w * d - W), (0, 0)))
        small = pad.reshape(h, d, w, d, -1).mean((1, 3))
        small = np.pad(small, ((2, 2), (2, 2), (0, 0)))
        small = gaussian_filter(small, (s / d, s / d, 0), mode='constant')
        out = zoom(small, (d, d, 1), order=1, mode='nearest', grid_mode=True)
        return out[2 * d:2 * d + H, 2 * d:2 * d + W]
    return gaussian_filter(img, (s, s, 0), mode='constant')


def glow_of(rgb, k=1.0):
    H = rgb.shape[0]
    u = max(rgb.shape[0], rgb.shape[1]) / 1024
    lum = rgb.max(-1, keepdims=True)
    hot = rgb * np.clip((lum - .45) / .6, 0, 1)
    hot = hot / (1 + hot.max(-1, keepdims=True) / 9)
    g = .42 * blur(hot, 1.6 * u) + .30 * blur(hot, 5 * u) + .20 * blur(hot, 14 * u) + .13 * blur(hot, 38 * u)
    g = g * np.array([1.0, .25, .35])        # halo falls off to deep red
    return g * k


def tone(x):
    """Soft shoulder per channel with a little bleed of red into pink-white when very hot."""
    m = x.max(-1, keepdims=True)
    x = x * (m / (m + .075))                 # toe: keeps the lacquer black
    over = np.clip(x[..., :1] - 2.0, 0, 6)
    x = x + (over * .012 + over**2 * .012) * np.array([0, .92, 1.0])
    y = 1 - np.exp(-1.25 * x)
    return np.clip(y, 0, 1) ** (1 / 2.05)


def finish(raw, k=1.0, vis=1.0, veil=0.0):
    """raw: premultiplied linear RGBA -> straight sRGB RGBA float. vis fades everything in from nothing;
    veil is the darkness the dragon brings along: strongest round its body, total at 1."""
    rgb, a = np.clip(raw[..., :3], 0, None) * vis, np.clip(raw[..., 3:4], 0, 1) * vis
    g = glow_of(rgb, k)
    if raw.shape[-1] > 4:                    # light swept since the last frame: streams out behind the body
        u = max(raw.shape[:2]) / 1024
        t = np.clip(raw[..., 4:], 0, 1.7) * vis
        t = t * np.clip((t.max(-1, keepdims=True) - .12) / .5, 0, 1)
        t = t * np.clip(1.25 - 2.2 * t[..., 1:2] / (t[..., :1] + 1e-4), 0, 1)       # neon only, no smears of pale fang
        g = g + (.70 * blur(t, 3.6 * u) + .45 * blur(t, 9 * u)) * np.array([1.0, .3, .4]) * (1 - .88 * a)
    P = tone(rgb + g)
    if veil > 0:
        u = max(raw.shape[:2]) / 1024
        aura = np.clip(blur(a, 46 * u) * 1.7, 0, 1)
        dark = veil * (veil + (1 - veil) * (.35 + .65 * aura))
        a = a + (1 - a) * np.clip(dark, 0, 1)
    al = np.clip(np.maximum(a, P.max(-1, keepdims=True)), 0, 1)
    return np.concatenate([np.where(al > 1e-4, P / np.maximum(al, 1e-4), 0), al], -1).clip(0, 1)


def over(s, bg):
    bg = np.asarray(bg, float)
    return s[..., :3] * s[..., 3:] + bg * (1 - s[..., 3:])


def u8(x):
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    ims = []
    for n in sys.argv[2].split(','):
        s = finish(np.load(f'{HERE}/work/still_{n}.npy'))
        ims.append(u8(over(s, (.10, .02, .03))))
    Image.fromarray(np.hstack(ims)).save(sys.argv[1])
