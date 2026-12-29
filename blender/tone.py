"""Linear light -> picture, the way a phone would expose it. python tone.py in.npy out.jpg [--ev X] [--width N] [--q N]"""
import numpy as np, argparse
from PIL import Image
def curve(x):                                              # straight up to .6, then a soft shoulder
    a = .58; y = np.where(x < a, x, a + (1 - a) * (1 - np.exp(-(np.maximum(x, a) - a) / (1 - a)))); return np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - .055)
def lum(x): return x @ np.array([.2126, .7152, .0722])
def auto_ev(x, key=.36, w=None):
    l = np.clip(lum(x), 1e-4, 4); w = np.ones_like(l) if w is None else w; return np.log2(key / np.exp((np.log(l) * w).sum() / w.sum()))
def tone(x, ev=None, key=.30, pano=False, wb=.6, bloom=.05):
    al = x[..., 3].astype(np.float32) if x.shape[-1] == 4 and x[..., 3].min() < .5 else None; x = np.nan_to_num(x[..., :3].astype(np.float32)); w = al if al is None else np.clip(al, 0, 1) + 1e-6
    if pano: h = x.shape[0]; w = np.cos((np.arange(h) + .5) / h * np.pi - np.pi / 2)[:, None] * np.ones(x.shape[:2])
    if ev is None: ev = auto_ev(x, key, w)
    if wb:                                                     # a phone's white balance: pull the average colour part of the way to neutral
        l = lum(x) * 2 ** ev; k = w * np.exp(-((l - .4) / .35) ** 2) if w is not None else np.exp(-((l - .4) / .35) ** 2); g = np.array([(x[..., c] * k).sum() / k.sum() for c in range(3)]); t = np.array([1.045, 1, .93]); f = (g[1] * t / g) ** wb; x = x * (f / lum(f)).astype(np.float32)
    x = x * 2 ** ev
    if bloom:
        import cv2
        H, W = x.shape[:2]; hot = np.clip(cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA) - 1, 0, 6).astype(np.float32)
        n = 96 if pano else 0; hot = np.pad(hot, ((0, 0), (n, n), (0, 0)), 'wrap')
        out = (sum(cv2.GaussianBlur(hot, (0, 0), max(.6, g * W / 4096 * 1.5), borderType=cv2.BORDER_REFLECT) for g in (2, 6, 18)) / 3)[:, n:n + W // 8]; x = x + bloom * cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip(curve(x) * 255 + .5, 0, 255).astype(np.uint8), ev
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('dst'); p.add_argument('--ev', type=float); p.add_argument('--key', type=float, default=.30); p.add_argument('--wb', type=float, default=.6); p.add_argument('--width', type=int); p.add_argument('--q', type=int, default=88); p.add_argument('--pano', action='store_true'); a = p.parse_args(); x = np.load(a.src); y, ev = tone(x, a.ev, a.key, a.pano, a.wb)
    if x.shape[-1] == 4 and a.dst.endswith('.png'): im = Image.fromarray(np.dstack([y, (np.clip(x[..., 3].astype(float), 0, 1) * 255).astype(np.uint8)]))
    else: im = Image.fromarray(y)
    if a.width: im = im.resize((a.width, round(a.width * im.height / im.width)), Image.LANCZOS)
    im.save(a.dst, quality=a.q); print(a.dst, im.size, 'ev %.2f' % ev)
