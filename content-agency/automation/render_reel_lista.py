"""Reel 'Mitos y verdades' en formato lista (varios mitos por video), estética Alien Demon.

Uso:  python3 render_reel_lista.py salida.mp4 [config.json] [voz.mp3]
Con voz, el config puede traer "timing" {hook_end, item_starts, reveals, close_start, duration} y "voice_offset".
Reutiliza estilos y helpers de render_reel_mito.py.
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from render_reel_mito import (W, H, FPS, BLACK, GREEN, SILVER, WHITE, GRAPH, font, ease, seg,
                              text_center, glow_layer, background, draw_tunnel)

CONFIG_WAX = {
    "series": "MITOS Y VERDADES",
    "hook": ["4 mitos del", "WAX"], "hook_sub": "que casi todos creen",
    "items": [
        {"mito": "“Es solo marihuana más pura.”",
         "verdad": "Es un concentrado: en promedio 54–69% de THC, y hay muestras de más de 80%. La flor ronda 15%.",
         "fuente": "NIDA, Marijuana Concentrates (2020)"},
        {"mito": "“Más potente = más seguro porque usas menos.”",
         "verdad": "La dosis entra de golpe. El uso diario de cannabis de alta potencia se asoció con 4.8 veces más probabilidad de psicosis.",
         "fuente": "Di Forti et al., The Lancet Psychiatry (2019)"},
        {"mito": "“Hacerlo en casa no tiene riesgo.”",
         "verdad": "La extracción casera con butano ha causado incendios, explosiones y quemaduras graves.",
         "fuente": "NIDA (2020)"},
        {"mito": "“En vape es más sano.”",
         "verdad": "En EE. UU., productos de vapeo con THC de fuentes informales se ligaron a 2,807 hospitalizados y 68 muertes (2019–2020).",
         "fuente": "CDC, brote EVALI (2020)"},
    ],
    "close_title": "Infórmate con datos,", "close_title2": "no con rumores.",
    "cta": "Envíaselo a quien cree que es “más puro”",
    "legal": "En México los vapeadores están prohibidos por la Constitución (2025).",
    "disclaimer": "Contenido informativo para adultos. No es consejo médico ni invitación al consumo.",
    "brand": "ALIEN DEMON",
}

HOOK_END, ITEM_LEN, CLOSE_LEN = 3.0, 6.2, 4.0

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= maxw: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def item_frame(d, g, t0, t, i, n, it, juego=False, L=None, REVEAL=1.9):
    lt = t - t0
    L = L or ITEM_LEN
    tipo = it.get("tipo", "mito")
    d.text((90, 300), (f"{i + 1}/{n}" if juego else f"MITO {i + 1}/{n}"), font=font("bold", 40), fill=GREEN)
    fm = font("bold", 66)
    lines = wrap(d, it["mito"], fm, W - 200)
    y = 420
    a = ease(seg(lt, 0.0, 0.35))
    dim = 0.55 * ease(seg(lt, REVEAL - 0.3, REVEAL + 0.1)) if tipo == "mito" else 0.0
    for ln in lines:
        x, w = text_center(d, y, ln, fm, WHITE, a * (1 - dim))
        s_ = ease(seg(lt, REVEAL - 0.6, REVEAL)) if not juego else ease(seg(lt, REVEAL, REVEAL + 0.4))
        if s_ > 0:
            yy = y + 44 if tipo == "mito" else y + 84
            d.line([(x - 10, yy), (x - 10 + (w + 20) * s_, yy)], fill=GREEN, width=8)
        y += 84
    if juego and 0.4 < lt < REVEAL:  # pregunta + cuenta regresiva
        text_center(d, max(y + 80, 760), "¿MITO O VERDAD?", font("black", 76), GREEN)
        text_center(g, max(y + 80, 760), "¿MITO O VERDAD?", font("black", 76), GREEN)
        k = 3 - int((lt - 0.4) / ((REVEAL - 0.4) / 3))
        text_center(d, max(y + 220, 900), str(max(1, k)), font("black", 160), WHITE)
    if lt > REVEAL:
        vy = max(y + 70, 760)
        ap = ease(seg(lt, REVEAL, REVEAL + 0.4))
        label = ("MITO" if tipo == "mito" else "VERDAD") if juego else "VERDAD"
        fv = font("black", 72); tw = d.textlength(label, font=fv); vx = (W - tw) / 2
        d.rectangle([vx - 30, vy - 8, vx + tw + 30, vy + 92], outline=GREEN, width=6)
        g.rectangle([vx - 30, vy - 8, vx + tw + 30, vy + 92], outline=GREEN, width=12)
        d.text((vx, vy), label, font=fv, fill=tuple(int(c * ap) for c in GREEN))
        ft = font("semi", 52); yy = vy + 150
        for k2, ln in enumerate(wrap(d, it["verdad"], ft, W - 200)):
            text_center(d, yy, ln, ft, WHITE, ease(seg(lt, REVEAL + 0.3 + k2 * 0.12, REVEAL + 0.9 + k2 * 0.12))); yy += 68
        text_center(d, max(yy + 40, 1500), "Fuente: " + it["fuente"], font("reg", 32), SILVER, ease(seg(lt, REVEAL + 0.9, REVEAL + 1.4)))
    d.rectangle([90, 1640, 90 + (W - 180) * min(1, lt / L), 1646], fill=GREEN)

def schedule(C):
    n = len(C["items"]); T = C.get("timing")
    if not T:
        starts = [HOOK_END + i * ITEM_LEN for i in range(n)]
        return HOOK_END, starts, HOOK_END + n * ITEM_LEN, HOOK_END + n * ITEM_LEN + CLOSE_LEN, [1.9] * n
    return T["hook_end"], T["item_starts"], T["close_start"], T["duration"], T.get("reveals", [1.9] * n)

def fit_font(d, s, weight, size, maxw):
    while size > 40 and d.textlength(s, font=font(weight, size)) > maxw: size -= 6
    return font(weight, size)

def frame(t, C):
    img, d = background(t); glow = Image.new("RGB", (W, H), BLACK); g = ImageDraw.Draw(glow)
    d.text((90, 232), C["series"], font=font("bold", 34), fill=SILVER)
    n = len(C["items"]); hook_end, starts, close_start, dur, reveals = schedule(C)
    if t < hook_end:
        draw_tunnel(g, t)
        a = ease(seg(t, 0.0, 0.3))
        fh = fit_font(d, C["hook"][0], "black", 130, W - 160); f2 = fit_font(d, C["hook"][1], "black", 220, W - 160)
        text_center(d, 650, C["hook"][0], fh, WHITE, a)
        text_center(d, 820, C["hook"][1], f2, GREEN, a); text_center(g, 820, C["hook"][1], f2, GREEN, a)
        text_center(d, 1090, C["hook_sub"], fit_font(d, C["hook_sub"], "semi", 56, W - 180), WHITE, ease(seg(t, 0.5, 1.0)))
    elif t < close_start:
        i = max(k for k in range(n) if starts[k] <= t)
        L = (starts[i + 1] if i + 1 < n else close_start) - starts[i]
        item_frame(d, g, starts[i], t, i, n, C["items"][i], C.get("juego", False), L, reveals[i])
    else:
        t0 = close_start; a = ease(seg(t, t0, t0 + 0.6))
        f1 = fit_font(d, C["close_title"], "black", 84, W - 160); f2 = fit_font(d, C["close_title2"], "black", 84, W - 160)
        text_center(d, 520, C["close_title"], f1, WHITE, a)
        text_center(d, 620, C["close_title2"], f2, GREEN, a); text_center(g, 620, C["close_title2"], f2, GREEN, a)
        text_center(d, 860, C["cta"], fit_font(d, C["cta"], "bold", 50, W - 180), WHITE, ease(seg(t, t0 + 0.4, t0 + 1.0)))
        text_center(d, 1120, C["brand"], font("black", 96), WHITE, ease(seg(t, t0 + 0.6, t0 + 1.2)))
        text_center(g, 1120, C["brand"], font("black", 96), GREEN, 0.5 * ease(seg(t, t0 + 0.6, t0 + 1.2)))
        ff = font("reg", 30); yy = 1380
        for s in (C["legal"], C["disclaimer"]):
            for ln in wrap(d, s, ff, W - 220):
                text_center(d, yy, ln, ff, SILVER, ease(seg(t, t0 + 0.8, t0 + 1.4))); yy += 42
    arr = np.clip(np.asarray(img, dtype=np.int16) + np.asarray(glow_layer(glow), dtype=np.int16) * 0.9, 0, 255)
    arr[::4] = (arr[::4] * 0.88)
    arr += np.random.randint(-4, 5, arr.shape[:2] + (1,), dtype=np.int16)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def render(C, out, voice=None):
    n = len(C["items"]); hook_end, starts, close_start, dur, reveals = schedule(C)
    beats = [0.0, hook_end] + [starts[i] + reveals[i] for i in range(n)] + starts[1:] + [close_start]
    vol = 0.12 if voice else 0.3
    pings = "+".join(f"{vol}*sin(2*PI*1320*t)*exp(-6*(t-{b:.2f}))*gte(t,{b:.2f})" for b in beats)
    bedv = (0.08, 0.04) if voice else (0.18, 0.08)
    aexpr = f"{bedv[0]}*sin(2*PI*55*t)+{bedv[1]}*sin(2*PI*110.5*t)+{pings}"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", f"aevalsrc='{aexpr}':s=48000:d={dur}"]
    if voice:
        off = int(C.get("voice_offset", 0) * 1000)
        cmd += ["-i", voice, "-filter_complex",
                f"[2:a]aresample=48000,adelay={off}|{off},apad[v];[v][1:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5[a]",
                "-map", "0:v", "-map", "[a]", "-t", str(dur)]
    else:
        cmd += ["-af", "loudnorm=I=-16:TP=-1.5", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "26", "-tune", "grain",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); np.random.seed(11)
    for i in range(int(dur * FPS)): p.stdin.write(frame(i / FPS, C).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise SystemExit("ffmpeg falló")

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else CONFIG_WAX
    render(cfg, sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
