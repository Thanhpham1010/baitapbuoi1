"""21s 9:16 holiday ad for nail tech Jenie at The One Nails & Lash.

Usage: python3 make_video.py OUT_silent.mp4
Logo intro -> 3x slow-motion of the 4K/120fps clip -> two photo shots ->
end card with logo, Jenie's phone and the salon address. Black & gold to
match the salon logo, with falling snow. Dissolves land on the 80 BPM bars.
"""
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "love-video", "fonts")
W, H, FPS = 1080, 1920, 30
TOTAL = 21.0
XF = 0.6

TECH = "JENIE"
PHONE = "(516) 360-5402"
ADDR1 = "1444 Union Tpke"
ADDR2 = "New Hyde Park, NY 11040"

def ft(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        f.set_variation_by_name(var)
    return f

INTER = "/usr/share/fonts/opentype/inter/"
F_ITAL = ft(os.path.join(FONTS, "PlayfairDisplay-Italic.ttf"), 78, "Italic")
F_ITAL_L = ft(os.path.join(FONTS, "PlayfairDisplay-Italic.ttf"), 88, "Italic")
F_PHONE = ft(os.path.join(FONTS, "PlayfairDisplay.ttf"), 92, "Regular")
F_NAME = ft("/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf", 170)
F_TRACK = ft(INTER + "Inter-Medium.otf", 32)
F_ADDR = ft(INTER + "Inter-Regular.otf", 40)

CREAM = (248, 242, 232)
BG = (29, 28, 30)

# gold gradient fill
gy = np.linspace(0, 1, H)
stops = np.array([[250, 230, 170], [214, 168, 72], [248, 220, 140], [184, 138, 52]], np.float32)
pos = np.array([0.0, 0.45, 0.7, 1.0])
gcol = np.stack([np.interp(gy, pos, stops[:, c]) for c in range(3)], 1)
GOLD_FILL = Image.fromarray(np.repeat(gcol[:, None, :], W, 1).astype(np.uint8)).convert("RGBA")

def clamp01(x):
    return min(max(x, 0.0), 1.0)

def ease(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3

def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)

def view(img, cx, cy, vh, size=(W, H)):
    ow, oh = size
    vw = vh * ow / oh
    cx = min(max(cx, vw / 2), img.width - vw / 2)
    cy = min(max(cy, vh / 2), img.height - vh / 2)
    s = oh / vh
    return img.transform(size, Image.AFFINE, (1 / s, 0, cx - vw / 2, 0, 1 / s, cy - vh / 2),
                         resample=Image.BICUBIC)

def tracked(d, x, y, text, f, sp):
    ws = [d.textlength(c, font=f) for c in text]
    x0 = x - (sum(ws) + sp * (len(text) - 1)) / 2
    for c, w in zip(text, ws):
        d.text((x0, y), c, font=f, fill=255, anchor="lm")
        x0 += w + sp

def gold_layer(fn, alpha=1.0):
    m = Image.new("L", (W, H), 0)
    fn(ImageDraw.Draw(m))
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    layer = GOLD_FILL.copy()
    layer.putalpha(m)
    return layer

def cream_layer(fn, alpha=1.0, shadow=True):
    m = Image.new("L", (W, H), 0)
    fn(ImageDraw.Draw(m))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if shadow:
        s = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        s.putalpha(m.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.7 * alpha)))
        layer.alpha_composite(s, (0, 4))
    c = Image.new("RGBA", (W, H), CREAM + (255,))
    c.putalpha(m.point(lambda v: int(v * alpha)))
    layer.alpha_composite(c)
    return layer

# ---------- static overlays ----------
yy = np.arange(H, dtype=np.float32)
g = np.clip((yy - H * 0.6) / (H * 0.4), 0, 1) ** 1.2 * 230
g = np.maximum(g, np.clip(1 - yy / 240, 0, 1) * 90)
SHADE = Image.new("RGBA", (W, H), (10, 8, 8, 255))
SHADE.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8)))

def frame_lines(d):
    m = 40
    d.rectangle((m, m, W - m, H - m), outline=255, width=2)
    for cx, cy in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):
        d.polygon([(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)], fill=255)
FRAME = gold_layer(frame_lines, 0.7)

ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
vg = np.clip(1 - 0.5 * (((xs - W / 2) / (W * 0.75)) ** 2 + ((ys - H * 0.45) / (H * 0.7)) ** 2), 0.55, 1)
BG_IMG = Image.fromarray((np.array(BG, np.float32) * vg[..., None]).astype(np.uint8)).convert("RGBA")

# logo: crop the square artwork, feather its edges into the background
logo_src = Image.open(os.path.join(HERE, "logo_src.png")).convert("RGB").crop((0, 318, 1398, 1716))
LOGO_MASK_FULL = Image.new("L", logo_src.size, 0)
ImageDraw.Draw(LOGO_MASK_FULL).rounded_rectangle((40, 40, logo_src.width - 40, logo_src.height - 40),
                                                 radius=120, fill=255)
LOGO_MASK_FULL = LOGO_MASK_FULL.filter(ImageFilter.GaussianBlur(40))

def logo_sprite(size):
    lg = logo_src.resize((size, size), Image.LANCZOS).convert("RGBA")
    lg.putalpha(LOGO_MASK_FULL.resize((size, size), Image.LANCZOS))
    return lg

LOGO_INTRO = logo_sprite(940)
LOGO_END = logo_sprite(760)

def place(fr, spr, cx, cy, scale=1.0, alpha=1.0):
    s = spr
    if abs(scale - 1) > 1e-3:
        s = spr.resize((int(spr.width * scale), int(spr.height * scale)), Image.BICUBIC)
    if alpha < 1:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    fr.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def shine(fr, box, u):
    """diagonal light sweep across box, u in [0,1]"""
    if not 0 < u < 1:
        return
    x0, y0, x1, y1 = box
    band = Image.new("L", (W, H), 0)
    cx = x0 - 300 + (x1 - x0 + 600) * u
    ImageDraw.Draw(band).polygon([(cx - 60, y0), (cx + 60, y0), (cx - 140, y1), (cx - 260, y1)], fill=120)
    band = band.filter(ImageFilter.GaussianBlur(30))
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rectangle(box, fill=255)
    band = Image.fromarray(np.minimum(np.asarray(band), np.asarray(clip)))
    lay = Image.new("RGBA", (W, H), (255, 240, 200, 255))
    lay.putalpha(band)
    fr.alpha_composite(lay)

# ---------- snow + sparkles ----------
rng = np.random.default_rng(9)
def flake(r):
    S = int(r * 6)
    im = Image.new("L", (S, S), 0)
    ImageDraw.Draw(im).ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(r * 0.6))
    out = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    out.putalpha(im)
    return out
FLAKES = []
for i in range(70):
    r = rng.uniform(2.5, 8)
    FLAKES.append(dict(spr=flake(r), x=rng.uniform(0, W), y0=rng.uniform(-H, H), v=40 + r * 14,
                       sw=rng.uniform(10, 40), ph=rng.uniform(0, 6.28), a=rng.uniform(0.35, 0.85)))

def snow(fr, t, amount=1.0):
    for f in FLAKES:
        y = (f["y0"] + f["v"] * t) % (H + 100) - 50
        x = f["x"] + f["sw"] * math.sin(t * 0.8 + f["ph"])
        a = f["a"] * amount
        s = f["spr"]
        if a < 0.98:
            s = s.copy()
            s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
        fr.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))

def star(sz):
    S = sz * 4
    im = Image.new("L", (S, S), 0)
    c, k = S / 2, S * 0.07
    ImageDraw.Draw(im).polygon([(c, 0), (c + k, c - k), (S, c), (c + k, c + k), (c, S), (c - k, c + k),
                                (0, c), (c - k, c - k)], fill=255)
    im = im.resize((sz, sz), Image.LANCZOS)
    a = np.maximum(np.asarray(im), (np.asarray(im.filter(ImageFilter.GaussianBlur(sz / 5))) * 0.8).astype(np.uint8))
    out = Image.new("RGBA", (sz, sz), (255, 232, 170, 0))
    out.putalpha(Image.fromarray(a))
    return out
STARS = [dict(spr=star(int(rng.uniform(24, 56))), x=rng.uniform(90, W - 90), y=rng.uniform(120, H - 200),
              ph=rng.uniform(0, 6.28), sp=rng.uniform(2, 3.5)) for _ in range(12)]

def sparkles(fr, t, amount=1.0):
    for s in STARS:
        a = max(0.0, math.sin(t * s["sp"] + s["ph"])) ** 3 * amount
        if a < 0.03:
            continue
        sp = s["spr"].copy()
        sp.putalpha(sp.getchannel("A").point(lambda v: int(v * a)))
        fr.alpha_composite(sp, (int(s["x"] - sp.width / 2), int(s["y"] - sp.height / 2)))

# ---------- media ----------
class Clip:
    """Streams the 120fps clip sampled at 90fps -> plays 3x slow at 30fps."""
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf",
                                   f"fps=90,scale={W}:{H}:flags=lanczos", "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx, self.cur, self.done = -1, None, False
    def get(self, i):
        while self.idx < i and not self.done:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                self.done = True
                break
            self.cur = Image.frombuffer("RGB", (W, H), b, "raw", "RGB", 0, 1)
            self.idx += 1
        return self.cur

CLIP = Clip(os.path.join(HERE, "clip.mov"))

def grade(img):
    a = np.asarray(img, dtype=np.float32) / 255
    a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1) * np.array([1.02, 1.0, 0.98])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

P1 = grade(Image.open(os.path.join(HERE, "photo1.jpg")).convert("RGB"))
P2 = grade(Image.open(os.path.join(HERE, "photo2.jpg")).convert("RGB"))

def caption(fr, u, t0, small, lines):
    k = ease((u - t0) / 0.7)
    if k <= 0:
        return
    fr.alpha_composite(gold_layer(lambda d: tracked(d, W / 2, 1560 + (1 - k) * 18, small, F_TRACK, 10), k))
    for i, line in enumerate(lines):
        kk = ease((u - t0 - 0.2 - 0.18 * i) / 0.7)
        if kk > 0:
            fr.alpha_composite(cream_layer(lambda d, line=line, i=i, kk=kk: d.text(
                (W / 2, 1655 + i * 94 + (1 - kk) * 22), line, font=F_ITAL, fill=255, anchor="mm"), kk))

# ---------- shots: fn(u) with u = local time incl. dissolve lead-in ----------
def shot_intro(u):
    fr = BG_IMG.copy()
    k = ease(u / 1.0)
    place(fr, LOGO_INTRO, W / 2, 820, 0.92 + 0.08 * k, k)
    shine(fr, (W / 2 - 470, 350, W / 2 + 470, 1290), (u - 1.0) / 0.9)
    k2 = ease((u - 1.2) / 0.7)
    if k2 > 0:
        fr.alpha_composite(gold_layer(lambda d: tracked(d, W / 2, 1400, "HOLIDAY COLLECTION", F_TRACK, 12), k2))
    k3 = ease((u - 1.5) / 0.7)
    if k3 > 0:
        fr.alpha_composite(cream_layer(lambda d: d.text((W / 2, 1500 + (1 - k3) * 20), "by Jenie",
                                                        font=F_ITAL_L, fill=255, anchor="mm"), k3))
    sparkles(fr, u, 0.8)
    snow(fr, u, 0.9)
    return fr

def photo(img, a, b, vh0, vh1):
    def fn(u):
        e = smooth(u / 3.6)
        fr = view(img, a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, vh0 + (vh1 - vh0) * e)
        fr = fr.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3)).convert("RGBA")
        fr.alpha_composite(SHADE)
        return fr
    return fn

p1 = photo(P1, (760, 1350), (820, 1420), 2576, 2150)
p2 = photo(P2, (820, 1450), (740, 1400), 2300, 2000)

def shot_end(u):
    fr = BG_IMG.copy()
    k = ease(u / 0.8)
    place(fr, LOGO_END, W / 2, 540, 0.94 + 0.06 * k, k)
    shine(fr, (W / 2 - 380, 160, W / 2 + 380, 920), (u - 0.9) / 0.9)
    def t_in(t0, layer_fn):
        kk = ease((u - t0) / 0.7)
        if kk > 0:
            fr.alpha_composite(layer_fn(kk))
    t_in(0.5, lambda kk: cream_layer(lambda d: d.text((W / 2, 1000 + (1 - kk) * 18), "Book with",
                                                      font=F_ITAL, fill=255, anchor="mm"), kk))
    t_in(0.7, lambda kk: gold_layer(lambda d: tracked(d, W / 2, 1110 + (1 - kk) * 18, TECH, F_NAME, 26), kk))
    t_in(1.0, lambda kk: gold_layer(lambda d: tracked(d, W / 2, 1235, "CALL TO BOOK", F_TRACK, 12), kk))
    t_in(1.1, lambda kk: cream_layer(lambda d: d.text((W / 2, 1320), PHONE, font=F_PHONE, fill=255,
                                                      anchor="mm"), kk))
    t_in(1.4, lambda kk: gold_layer(lambda d: (d.rectangle((W / 2 - 70, 1405, W / 2 + 70, 1406), fill=255),
                                               d.text((W / 2, 1460), ADDR1, font=F_ADDR, fill=255, anchor="mm"),
                                               d.text((W / 2, 1515), ADDR2, font=F_ADDR, fill=255, anchor="mm")), kk))
    sparkles(fr, 15 + u, 0.7)
    snow(fr, 15 + u, 0.9)
    return fr

def render_shot(k, t):
    s0, s1, fn, cap = SHOTS[k]
    u = t - s0 + XF / 2
    fr = fn(u)
    if cap:
        caption(fr, u, 0.7, cap[0], cap[1])
    return fr

# the clip shows two captions, swapped at its midpoint
def shot_clip(u):
    src = CLIP.get(int(max(0, u - XF / 2) * FPS))
    z = 1.0 + 0.10 * smooth(u / 6.6)
    fr = grade(view(src, 590, 1000, H / z)).convert("RGBA")
    fr.alpha_composite(SHADE)
    snow(fr, 3 + u, 0.55)
    mid = 3.0 + XF / 2
    if u < mid:
        out = 1 - clamp01((u - (mid - 0.45)) / 0.4)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        caption(lay, u, 0.7, "HOLIDAY COLLECTION", ["Holiday nails", "are here."])
        if out < 1:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * out)))
        fr.alpha_composite(lay)
    else:
        caption(fr, u - mid, 0.1, "CAT-EYE SHIMMER", ["Catches every", "single light."])
    return fr

SHOTS = [  # (start, end, fn, caption-or-None)
    (0.0, 3.0, shot_intro, None),
    (3.0, 9.0, shot_clip, None),
    (9.0, 12.0, p1, ("THE DETAILS", ["Snowmen, gift bows", "& peppermint swirls."])),
    (12.0, 15.0, p2, ("BY JENIE", ["Your holiday set", "is waiting."])),
    (15.0, 21.0, shot_end, None),
]

enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
     "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

for i in range(int(TOTAL * FPS)):
    t = i / FPS
    k = max(j for j, s in enumerate(SHOTS) if s[0] <= t)
    if k + 1 < len(SHOTS) and t > SHOTS[k][1] - XF / 2:
        a, b = render_shot(k, t), render_shot(k + 1, t)
        fr = Image.blend(a, b, smooth((t - (SHOTS[k][1] - XF / 2)) / XF))
    elif k > 0 and t < SHOTS[k][0] + XF / 2:
        a, b = render_shot(k - 1, t), render_shot(k, t)
        fr = Image.blend(a, b, smooth((t - (SHOTS[k][0] - XF / 2)) / XF))
    else:
        fr = render_shot(k, t).copy()
    fr.alpha_composite(FRAME)
    if t > TOTAL - 0.9:
        fr = Image.alpha_composite(fr, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * smooth((t - TOTAL + 0.9) / 0.9)))))
    enc.stdin.write(fr.convert("RGB").tobytes())

enc.stdin.close()
enc.wait()
print("wrote", OUT)
