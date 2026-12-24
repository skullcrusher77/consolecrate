"""Procedural, original motion backgrounds (no stock footage). 540x960, 30fps, 14 s."""
import numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS, DUR = 540, 960, 30, 14
N = FPS * DUR
rng = np.random.default_rng(7)

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def vgrad(c1, c2, h=H):
    t = np.linspace(0, 1, h)[:, None, None]
    g = (np.array(c1)[None, None] * (1 - t) + np.array(c2)[None, None] * t)
    return np.repeat(g, W, 1).astype(np.uint8)

def synthwave(i, p):
    t = i / FPS
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1]), H))
    d = ImageDraw.Draw(img)
    hy = int(H * 0.55)
    # sun with stripes
    cx, cy, r = W // 2, hy - 120, 150
    sun = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sun)
    ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    for k in range(6):
        y = cy + 20 + k * 22 + int((t * 12) % 22)
        ds.rectangle([0, y, W, y + 4 + k], fill=0)
    sun = sun.crop((0, 0, W, hy)); full = Image.new('L', (W, H), 0); full.paste(sun, (0, 0))
    img.paste(Image.new('RGB', (W, H), hexc(p[2])), (0, 0), full)
    glow = img.filter(ImageFilter.GaussianBlur(18)); img = Image.blend(img, glow, 0.35)
    d = ImageDraw.Draw(img)
    d.rectangle([0, hy, W, H], fill=(12, 4, 28))
    gc = hexc(p[3])
    for k in range(-14, 15):
        d.line([(W / 2 + k * 18, hy), (W / 2 + k * 160, H)], fill=gc, width=2)
    off = (t * 0.9) % 1
    for k in range(14):
        z = (k + off) / 14
        y = hy + (H - hy) * z ** 2.2
        d.line([(0, y), (W, y)], fill=gc, width=2)
    return img

def bokeh(i, p, state={}):
    if 'b' not in state:
        r = np.random.default_rng(11)
        state['b'] = [(r.uniform(0, W), r.uniform(0, H * 1.5), r.uniform(15, 70), r.uniform(20, 70), r.integers(0, 3)) for _ in range(45)]
    t = i / FPS
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1])))
    lay = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, v, c in state['b']:
        yy = (y - v * t) % (H * 1.3) - H * 0.15
        xx = x + 18 * math.sin(t * 0.7 + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=hexc(p[2 + c % 2]) if c < 2 else (255, 230, 180))
    lay = lay.filter(ImageFilter.GaussianBlur(9))
    return Image.fromarray(np.clip(np.asarray(img).astype(int) + (np.asarray(lay) * 0.75).astype(int), 0, 255).astype(np.uint8))

def tunnel(i, p):
    t = i / FPS
    img = Image.new('RGB', (W, H), hexc(p[0])); d = ImageDraw.Draw(img)
    cols = [hexc(c) for c in p[1:4]]
    for k in range(18, -1, -1):
        z = ((k + t * 1.6) % 18) / 18
        s = 0.04 + z ** 2.4 * 1.6
        w, h = W * s, H * s * 0.8
        cx, cy = W / 2 + 30 * math.sin(t * 0.8) * z, H / 2 + 40 * math.cos(t * 0.6) * z
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=int(40 * s + 4),
                            outline=cols[k % 3], width=max(2, int(10 * s)))
    return Image.blend(img, img.filter(ImageFilter.GaussianBlur(10)), 0.45)

def aurora(i, p):
    t = i / FPS
    y, x = np.mgrid[0:H // 4, 0:W // 4] / 60.0
    f1 = np.sin(x * 1.3 + t * 0.6) + np.sin(y * 0.9 - t * 0.4) + np.sin((x + y) * 0.7 + t * 0.3)
    f2 = np.sin(x * 0.8 - t * 0.5) + np.cos(y * 1.2 + t * 0.35)
    a = (f1 - f1.min()) / (np.ptp(f1) + 1e-6); b = (f2 - f2.min()) / (np.ptp(f2) + 1e-6)
    c0, c1, c2 = [np.array(hexc(c), float) for c in p[:3]]
    img = c0 * (1 - a[..., None]) + c1 * a[..., None]
    img = img * (1 - 0.5 * b[..., None]) + c2 * 0.5 * b[..., None]
    return Image.fromarray(img.astype(np.uint8)).resize((W, H), Image.BICUBIC)

def stripes(i, p):
    t = i / FPS
    big = Image.new('RGB', (W * 2, H * 2), hexc(p[0])); d = ImageDraw.Draw(big)
    sw = 70; off = int(t * 90) % (sw * 2)
    for k in range(-40, 40):
        x = k * sw * 2 + off
        d.polygon([(x, 0), (x + sw, 0), (x + sw + H * 2, H * 2), (x + H * 2, H * 2)], fill=hexc(p[1]))
    img = big.crop((W // 2, H // 2, W // 2 + W, H // 2 + H))
    dark = Image.new('RGB', (W, H), (0, 0, 0))
    return Image.blend(img, dark, 0.35)

def warp(i, p, state={}):
    if 's' not in state:
        r = np.random.default_rng(3); state['s'] = r.uniform(-1, 1, (500, 2)), r.uniform(0.05, 1, 500)
    t = i / FPS
    xy, z0 = state['s']
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1]))); d = ImageDraw.Draw(img)
    for (x, y), z in zip(xy, z0):
        z = 1 - ((1 - z + t * 0.35) % 1)
        zz = max(z, 0.02); z2 = min(zz + 0.03, 1)
        sx, sy = W / 2 + x * W * 0.12 / zz, H / 2 + y * H * 0.12 / zz
        ex, ey = W / 2 + x * W * 0.12 / z2, H / 2 + y * H * 0.12 / z2
        d.line([(ex, ey), (sx, sy)], fill=hexc(p[2]) if x > 0 else hexc(p[3]), width=2 if zz > 0.3 else 3)
    return img

def city(i, p, state={}):
    if 'c' not in state:
        r = np.random.default_rng(5); layers = []
        for L in range(3):
            bs = []; x = -50
            while x < W * 3:
                w = r.integers(40, 110); h = r.integers(150, 520) * (0.6 + 0.25 * L)
                wins = [(r.integers(0, w // 12), r.integers(0, int(h) // 18), r.random()) for _ in range(int(w * h / 900))]
                bs.append((x, w, h, wins)); x += w + r.integers(2, 12)
            layers.append(bs)
        state['c'] = layers
    t = i / FPS
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1]))); d = ImageDraw.Draw(img)
    d.ellipse([W * 0.62, H * 0.12, W * 0.62 + 90, H * 0.12 + 90], fill=(255, 240, 220))
    for L, bs in enumerate(state['c']):
        shade = 18 + L * 10; sp = 12 + L * 18
        for x, w, h, wins in bs:
            xx = (x - t * sp) % (W * 3) - 100
            if xx > W or xx + w < 0: continue
            top = H - h
            d.rectangle([xx, top, xx + w, H], fill=(shade, shade // 2, shade + 14))
            if L == 2:
                for wx, wy, ph in wins:
                    if (math.sin(t * 1.5 + ph * 40) > -0.3):
                        d.rectangle([xx + wx * 12 + 4, top + wy * 18 + 6, xx + wx * 12 + 10, top + wy * 18 + 14],
                                    fill=hexc(p[2]) if ph > 0.4 else hexc(p[3]))
    return Image.blend(img, img.filter(ImageFilter.GaussianBlur(6)), 0.3)

def pad(i, p):
    """Original generic gamepad silhouette floating on gradient."""
    t = i / FPS
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1])))
    lay = Image.new('RGBA', (440, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    body = hexc(p[2]); acc = hexc(p[3])
    d.rounded_rectangle([40, 40, 400, 190], radius=70, fill=body)
    d.ellipse([10, 100, 170, 290], fill=body); d.ellipse([270, 100, 430, 290], fill=body)
    d.rectangle([95, 105, 115, 165], fill=(30, 30, 40)); d.rectangle([75, 125, 135, 145], fill=(30, 30, 40))
    for k, (dx, dy) in enumerate([(330, 95), (360, 125), (330, 155), (300, 125)]):
        d.ellipse([dx - 13, dy - 13, dx + 13, dy + 13], fill=acc if k % 2 else (40, 40, 55))
    d.ellipse([150, 160, 205, 215], fill=(40, 40, 55)); d.ellipse([235, 160, 290, 215], fill=(40, 40, 55))
    d.rounded_rectangle([190, 70, 250, 110], radius=10, fill=acc)
    ang = 8 * math.sin(t * 0.9); sc = 1.0 + 0.06 * math.sin(t * 0.7)
    l2 = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    l2 = l2.resize((int(l2.width * sc), int(l2.height * sc)), Image.BICUBIC)
    glow = Image.new('RGBA', l2.size, acc + (0,)); glow.putalpha(l2.split()[3].filter(ImageFilter.GaussianBlur(25)))
    x = (W - l2.width) // 2; y = int(H * 0.62 + 25 * math.sin(t * 1.1))
    img = img.convert('RGBA'); img.alpha_composite(glow, (x, y)); img.alpha_composite(l2, (x, y))
    return img.convert('RGB')

def bars(i, p, state={}):
    if 'ph' not in state: state['ph'] = np.random.default_rng(9).uniform(0, 6.28, (24, 3))
    t = i / FPS
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1]))); d = ImageDraw.Draw(img)
    n = 12; bw = W / n
    for k in range(n):
        a, b, c = state['ph'][k]
        h = (0.35 + 0.3 * abs(math.sin(t * 2.3 + a)) + 0.2 * abs(math.sin(t * 3.7 + b))) * H * 0.45
        col = hexc(p[2]) if k % 2 else hexc(p[3])
        d.rounded_rectangle([k * bw + 6, H - h, (k + 1) * bw - 6, H + 20], radius=14, fill=col)
        d.rounded_rectangle([k * bw + 6, -20, (k + 1) * bw - 6, h * 0.35], radius=14, fill=col)
    return Image.blend(img, img.filter(ImageFilter.GaussianBlur(12)), 0.4)

def rain(i, p, state={}):
    if 'r' not in state:
        r = np.random.default_rng(21)
        state['r'] = (r.uniform(0, W, 160), r.uniform(0, H, 160), r.uniform(300, 700, 160),
                      [(r.uniform(0, W), r.uniform(0, H), r.uniform(20, 60), r.integers(0, 3)) for _ in range(30)])
    t = i / FPS
    xs, ys, vs, bk = state['r']
    img = Image.fromarray(vgrad(hexc(p[0]), hexc(p[1])))
    lay = Image.new('RGB', (W, H)); d = ImageDraw.Draw(lay)
    for x, y, r, c in bk:
        rr = r * (1 + 0.15 * math.sin(t + x))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=[hexc(p[2]), hexc(p[3]), (255, 200, 120)][c])
    lay = lay.filter(ImageFilter.GaussianBlur(14))
    img = Image.fromarray(np.clip(np.asarray(img).astype(int) + np.asarray(lay), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for x, y, v in zip(xs, ys, vs):
        yy = (y + v * t) % (H + 60) - 30
        d.line([(x, yy), (x - 4, yy + 26)], fill=(200, 210, 255), width=1)
    return img

STYLES = {'synthwave': synthwave, 'bokeh': bokeh, 'tunnel': tunnel, 'aurora': aurora, 'stripes': stripes,
          'warp': warp, 'city': city, 'pad': pad, 'bars': bars, 'rain': rain}

if __name__ == '__main__':
    style, out, *pal = sys.argv[1:]
    f = STYLES[style]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(np.asarray(f(i, pal).convert('RGB'), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print('ok', out)
