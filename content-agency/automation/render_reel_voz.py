"""Reel narrado (voz en off + subtítulos palabra por palabra), estética Alien Demon.

Uso:  python3 render_reel_voz.py config.json voz.wav salida.mp4
El config trae segmentos con tiempos (en segundos) alineados a la voz.
Las palabras entre *asteriscos* se resaltan en verde.
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from render_reel_mito import W, H, FPS, BLACK, GREEN, SILVER, WHITE, GRAPH, font, ease, seg, text_center, glow_layer, background

def words_of(text):
    out = []
    for w in text.split():
        hl = w.startswith("*") or w.rstrip(".,:;…").endswith("*")
        out.append((w.replace("*", ""), hl))
    return out

def draw_caption(d, g, words, prog, y0, size=78, maxw=W - 180):
    f = font("black", size); space = d.textlength(" ", font=f)
    lines, cur, curw = [], [], 0
    for w, hl in words:
        ww = d.textlength(w, font=f)
        if cur and curw + space + ww > maxw: lines.append((cur, curw)); cur, curw = [], 0
        cur.append((w, hl, ww)); curw += (space if len(cur) > 1 else 0) + ww
    if cur: lines.append((cur, curw))
    shown = prog * len(words); k = 0; y = y0
    for line, lw in lines:
        x = (W - lw) / 2
        for w, hl, ww in line:
            a = max(0.0, min(1.0, shown - k)); k += 1
            if a > 0:
                col = GREEN if hl else WHITE
                c = tuple(int(v * a) for v in col)
                dy = int((1 - ease(a)) * 18)
                d.text((x, y + dy), w, font=f, fill=c)
                if hl: g.text((x, y + dy), w, font=f, fill=c)
            x += ww + space
        y += int(size * 1.18)
    return y

def frame(t, C):
    img, d = background(t); glow = Image.new("RGB", (W, H), BLACK); g = ImageDraw.Draw(glow)
    d.text((90, 232), C["series"], font=font("bold", 34), fill=SILVER)
    # insignia de serie (gancho de seguimiento)
    badge = C["badge"]; fb = font("black", 34); bw = d.textlength(badge, font=fb)
    d.rectangle([W - 90 - bw - 36, 222, W - 90, 280], fill=GREEN); d.text((W - 90 - bw - 18, 230), badge, font=fb, fill=BLACK)
    segs = C["segments"]
    cur = next((s for s in segs if s["t0"] <= t < s["t1"]), None)
    last = max((s for s in segs if s["t0"] <= t), key=lambda s: s["t0"], default=None)
    sec = next((s for s in reversed(segs) if s["t0"] <= t and s.get("section")), None)
    # número de sección grande
    if sec and sec.get("section") not in (None, "cta"):
        a = ease(seg(t, sec["t0"], sec["t0"] + 0.3))
        fz = font("black", 260); txt = sec["section"]
        text_center(d, 360, txt, fz, GREEN, a); text_center(g, 360, txt, fz, GREEN, a)
    s = cur or last
    if s and s.get("section") != "cta":
        prog = min(1.0, (t - s["t0"]) / max(0.3, (s["t1"] - s["t0"]) * 0.85))
        y = draw_caption(d, g, words_of(s["text"]), prog, 760 if (sec and sec.get("section")) else 820, s.get("size", 78))
        if s.get("source"):
            text_center(d, 1540, "Fuente: " + s["source"], font("reg", 32), SILVER, ease(seg(t, s["t0"] + 0.4, s["t0"] + 0.9)))
    # bloque de estadística (barras comparativas)
    st = C.get("stat")
    if st and st["t0"] <= t < st["t1"]:
        a = ease(seg(t, st["t0"], st["t0"] + 1.2))
        for i, (lab, val, col) in enumerate(st["bars"]):
            col = tuple(col)
            by = 1180 + i * 130; bx = 140; bwid = W - 280
            d.text((bx, by - 50), lab, font=font("bold", 40), fill=WHITE)
            d.rectangle([bx, by, bx + bwid, by + 56], outline=GRAPH, width=3)
            fill = bwid * (val / 100) * a
            d.rectangle([bx + 4, by + 4, bx + 4 + max(0, fill - 8), by + 52], fill=col)
            if col == GREEN: g.rectangle([bx + 4, by + 4, bx + 4 + max(0, fill - 8), by + 52], fill=col)
            vt = f"{int(round(val * a))}%{'+' if val >= 80 else ''}"
            d.text((bx + bwid - d.textlength(vt, font=font('black', 44)), by - 54), vt, font=font("black", 44), fill=col)
    # cierre: sígueme
    cta = C["cta"]
    if t >= cta["t0"]:
        a = ease(seg(t, cta["t0"], cta["t0"] + 0.4))
        pulse = 1 + 0.04 * np.sin((t - cta["t0"]) * 7)
        fbtn = font("black", int(110 * pulse)); txt = "SÍGUEME"
        tw = d.textlength(txt, font=fbtn); x = (W - tw) / 2; y = 720
        d.rounded_rectangle([x - 50, y - 20, x + tw + 50, y + 140 * pulse], radius=30, fill=tuple(int(v * a) for v in GREEN))
        g.rounded_rectangle([x - 50, y - 20, x + tw + 50, y + 140 * pulse], radius=30, fill=tuple(int(v * a * 0.7) for v in GREEN))
        d.text((x, y), txt, font=fbtn, fill=BLACK)
        text_center(d, 960, cta["line"], font("black", 72), WHITE, ease(seg(t, cta["t0"] + 0.5, cta["t0"] + 1.0)))
        text_center(d, 1120, C["brand"], font("black", 84), WHITE, ease(seg(t, cta["t0"] + 0.8, cta["t0"] + 1.3)))
        text_center(d, 1220, C["brand_sub"], font("semi", 42), GREEN, ease(seg(t, cta["t0"] + 0.8, cta["t0"] + 1.3)))
        fdis = font("reg", 30); words = C["disclaimer"].split(); line, yy = "", 1480
        for w in words + [None]:
            if w is not None and d.textlength((line + " " + w).strip(), font=fdis) <= W - 220: line = (line + " " + w).strip(); continue
            text_center(d, yy, line, fdis, SILVER, ease(seg(t, cta["t0"] + 1.0, cta["t0"] + 1.5))); yy += 42; line = w or ""
    arr = np.clip(np.asarray(img, dtype=np.int16) + np.asarray(glow_layer(glow), dtype=np.int16) * 0.9, 0, 255)
    arr[::4] = arr[::4] * 0.9
    arr += np.random.randint(-4, 5, arr.shape[:2] + (1,), dtype=np.int16)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def render(C, voice, out):
    dur = C["duration"]
    beats = [s["t0"] for s in C["segments"] if s.get("section")]
    pings = "+".join(f"0.25*sin(2*PI*1320*t)*exp(-7*(t-{b:.2f}))*gte(t,{b:.2f})" for b in beats) or "0"
    bed = f"0.10*sin(2*PI*55*t)+0.05*sin(2*PI*82.4*t)+{pings}"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", voice, "-f", "lavfi", "-i", f"aevalsrc='{bed}':s=48000:d={dur}",
           "-filter_complex", "[1:a]aresample=48000,apad[v];[2:a]volume=0.6[b];[v][b]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5[a]",
           "-map", "0:v", "-map", "[a]", "-t", str(dur),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "26", "-tune", "grain",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); np.random.seed(5)
    for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS, C).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit("ffmpeg falló")

if __name__ == "__main__":
    render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2], sys.argv[3])
