"""Reel 'hipnótico': fondos fotorrealistas con movimiento lento, fundidos, viñeta y subtítulos limpios + voz.

Uso:  python3 render_reel_hipnotico.py config.json voz.(wav|mp3) salida.mp4
config: scenes[{image, t0, t1, zoom:[a,b], pan:[dx,dy], rotate}], captions[{t0,t1,text}], cta{t0,...}
Palabras entre *asteriscos* = verde.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
GREEN = (57, 255, 20); WHITE = (245, 247, 248); SILVER = (200, 205, 212)
FD = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(FD + {"black": "Inter-Black.otf", "bold": "Inter-Bold.otf", "semi": "Inter-SemiBold.otf", "reg": "Inter-Regular.otf", "light": "Inter-Light.otf"}[w], s)
def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

_cache = {}
def load(path):
    if path not in _cache:
        im = Image.open(path).convert("RGB")
        s = max(W * 1.35 / im.width, H * 1.35 / im.height)   # margen para zoom/pan
        _cache[path] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return _cache[path]

def scene_img(sc, t):
    im = load(sc["image"]); p = (t - sc["t0"]) / (sc["t1"] - sc["t0"] + 1.2)
    z0, z1 = sc.get("zoom", [1.0, 1.12]); breathe = 0.012 * math.sin(t * 2 * math.pi / 5.5)
    z = z0 + (z1 - z0) * smooth(p) + breathe
    cw, ch = W / z * (im.width / (W * 1.35)), H / z * (im.height / (H * 1.35))
    dx, dy = sc.get("pan", [0, 0])
    cx = im.width / 2 + dx * (p - 0.5) * im.width * 0.08
    cy = im.height / 2 + dy * (p - 0.5) * im.height * 0.08
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    out = im.transform((W, H), Image.EXTENT, box, Image.BILINEAR)
    if sc.get("rotate"):
        out = out.rotate(sc["rotate"] * t, resample=Image.BILINEAR, expand=False)
    return out

VIG = None
def vignette():
    global VIG
    if VIG is None:
        y, x = np.ogrid[:H, :W]; r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        VIG = np.clip(1.15 - 0.55 * r ** 1.6, 0.25, 1.0)[..., None]
    return VIG

BAND = None
def caption_band():
    global BAND
    if BAND is None:
        y = np.arange(H, dtype=np.float32); g = np.exp(-((y - 1200) / 300.0) ** 2)
        BAND = (1 - 0.5 * g)[:, None, None]
    return BAND

def caption(img, text, a, y=1180, size=70):
    if a <= 0: return
    f = font("semi", size); layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    words = [(w.replace("*", ""), "*" in w) for w in text.split()]
    sp = d.textlength(" ", font=f); lines, cur, cw = [], [], 0
    for w, hl in words:
        ww = d.textlength(w, font=f)
        if cur and cw + sp + ww > W - 200: lines.append((cur, cw)); cur, cw = [], 0
        cur.append((w, hl, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append((cur, cw))
    yy = y - (len(lines) - 1) * size * 0.6
    for line, lw in lines:
        x = (W - lw) / 2
        for w, hl, ww in line:
            col = GREEN if hl else WHITE
            d.text((x, yy), w, font=f, fill=col + (int(255 * a),)); x += ww + sp
        yy += size * 1.22
    shadow = layer.filter(ImageFilter.GaussianBlur(14)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(shadow.getchannel("A").point(lambda v: int(v * 0.85)))
    img.paste(sh, (0, 6), sh); img.paste(layer, (0, 0), layer)

def frame(t, C):
    scenes = C["scenes"]; XF = 0.9
    cur = max((s for s in scenes if s["t0"] <= t), key=lambda s: s["t0"])
    img = scene_img(cur, t)
    nxt = next((s for s in scenes if s["t0"] > cur["t0"] and s["t0"] - t < XF), None)
    if nxt is not None:
        img = Image.blend(img, scene_img(nxt, t), smooth(1 - (nxt["t0"] - t) / XF))
    arr = np.asarray(img, dtype=np.float32)
    arr = arr * (0.92 + 0.05 * math.sin(t * 2 * math.pi / 5.5))  # pulso de luz lento
    arr = arr * vignette()
    arr = arr * caption_band()  # franja oscura suave detrás de los subtítulos
    if t < 0.8: arr *= smooth(t / 0.8)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    for c in C["captions"]:
        if c["t0"] - 0.25 <= t <= c["t1"] + 0.35:
            a = smooth((t - c["t0"] + 0.25) / 0.35) * smooth((c["t1"] + 0.35 - t) / 0.35)
            caption(img, c["text"], a, c.get("y", 1180), c.get("size", 70))
    cta = C.get("cta")
    if cta and t >= cta["t0"]:
        a = smooth((t - cta["t0"]) / 0.8); d = ImageDraw.Draw(img)
        for (txt, f, col, y) in [(cta["line1"], font("light", 46), SILVER, 620), (cta["line2"], font("black", 96), WHITE, 690),
                                 (C["brand"], font("bold", 40), GREEN, 1640)]:
            w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=col + (int(255 * a),))
    d = ImageDraw.Draw(img); fs = font("reg", 26)
    if C.get("footer") and t > C["duration"] - 3.2:
        w = d.textlength(C["footer"], font=fs); d.text(((W - w) / 2, 1760), C["footer"], font=fs, fill=SILVER + (200,))
    for c in C["captions"]:
        if c.get("source") and c["t0"] <= t <= c["t1"] + 0.3:
            w = d.textlength(c["source"], font=fs); d.text(((W - w) / 2, 1720), c["source"], font=fs, fill=SILVER + (190,))
    out = np.asarray(img.convert("RGB"), dtype=np.int16)
    out += np.random.randint(-5, 6, out.shape[:2] + (1,), dtype=np.int16)  # grano fílmico
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def render(C, voice, out):
    dur = C["duration"]
    # lecho hipnótico: drone grave con batido lento (binaural suave) + pad
    bed = ("0.07*sin(2*PI*55*t)*(0.7+0.3*sin(2*PI*0.09*t))+0.05*sin(2*PI*110.3*t)*(0.6+0.4*sin(2*PI*0.13*t))"
           "+0.03*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.07*t))")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", voice, "-f", "lavfi", "-i", f"aevalsrc='{bed}':s=48000:d={dur}",
           "-filter_complex", f"[1:a]aresample=48000,adelay={int(C.get('voice_offset', 0) * 1000)}|{int(C.get('voice_offset', 0) * 1000)},aecho=0.8:0.5:60:0.12,apad[v];"
                              "[2:a]afade=t=in:d=1.5,afade=t=out:st=" + str(dur - 1.5) + ":d=1.5[b];"
                              "[v][b]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5[a]",
           "-map", "0:v", "-map", "[a]", "-t", str(dur),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "22",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); np.random.seed(3)
    for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS, C).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit("ffmpeg falló")

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1], encoding="utf-8")); base = os.path.dirname(os.path.abspath(sys.argv[1]))
    for s in cfg["scenes"]: s["image"] = os.path.join(base, s["image"]) if not os.path.isabs(s["image"]) else s["image"]
    render(cfg, sys.argv[2], sys.argv[3])
