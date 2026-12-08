"""Reel 9:16 «Educar con miedo no educa».

Genera:
  reel_miedo_educacion.mp4  (1080x1920, 30 fps, ~68 s, fondo musical suave)
  subtitulos.srt            (para importar en CapCut sobre el clip original)
  portada.png               (portada del reel)

Uso: python3 render.py
"""
import math
import os
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
DUR = 68.0

def _find_fonts():
    """Carpeta con la fuente Inter (Linux o Mac)."""
    for d in ("/usr/share/fonts/opentype/inter/", os.path.expanduser("~/Library/Fonts/"),
              "/Library/Fonts/"):
        if os.path.exists(os.path.join(d, "InterDisplay-Black.otf")):
            return d
    raise SystemExit("No encuentro la fuente Inter. Instálala desde https://rsms.me/inter/")

FD = _find_fonts()
def F(name, size):
    return ImageFont.truetype(FD + name, size)

BG = (18, 17, 16)
WHITE = (245, 242, 235)
GREY = (150, 146, 138)
YELLOW = (255, 212, 0)
INK = (20, 18, 14)

KEYWORDS = ("conciencia", "amenaza", "criterio", "miedo")

# ---------------------------------------------------------------- guion
# (inicio, fin, texto)  -> subtítulos grandes (zona inferior)
SUBS = [
    (0.10, 1.55, "Educar con miedo no educa."),
    (1.55, 2.90, "Enseña a obedecer."),
    # 2.90 – 3.40: corte a negro y silencio
    (3.50, 6.00, "No es lo mismo educar"),
    (6.00, 9.30, "en la conciencia de las consecuencias"),
    (9.30, 10.80, "que educar"),
    (10.80, 14.80, "bajo la amenaza de las consecuencias."),
    (15.00, 17.60, "Cuando educas en la conciencia,"),
    (17.60, 20.60, "le estás formando un criterio."),
    (20.60, 23.20, "Cuando educas bajo la amenaza,"),
    (23.20, 26.80, "vas configurando un sujeto obediente,"),
    (26.80, 29.80, "un sujeto sometido."),
    (30.00, 32.00, "Kant lo explicaba así:"),
    (32.00, 34.80, "hay acciones conforme al deber"),
    (34.80, 37.00, "y acciones por deber."),
    (37.00, 39.80, "Un tendero pone el precio justo,"),
    (39.80, 42.40, "pero no porque crea que es justo,"),
    (42.40, 45.40, "sino por miedo a perder clientes."),
    (45.40, 48.40, "Actúa bien, pero por miedo,"),
    (48.40, 51.80, "no por convicción."),
    (52.00, 54.40, "Cuando inyectas miedo,"),
    (54.40, 57.60, "cercenas toda posibilidad a ese sujeto."),
    (57.60, 59.80, "La pregunta no es si obedece,"),
    (59.80, 62.40, "sino si entiende por qué."),
]

# ------------------------------------------------------------- utilidades
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def env(t, t0, t1, fin=0.25, fout=0.2):
    """Opacidad 0..1 de un elemento visible entre t0 y t1."""
    if t < t0 or t > t1:
        return 0.0
    return min(ease((t - t0) / fin), ease((t1 - t) / fout) if fout else 1.0)

def is_kw(word):
    w = word.lower().strip(".,:;¿?¡!«»\"")
    return w in KEYWORDS

def wrap(words, font, maxw, draw):
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and draw.textlength(test, font=font) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines

def draw_text_block(layer, text, font, cy, t_local, maxw=880, lh=1.22,
                    color=WHITE, center=True, marker=True):
    """Texto centrado con subrayado amarillo animado en las palabras clave."""
    d = ImageDraw.Draw(layer)
    words = text.split()
    lines = wrap(words, font, maxw, d)
    asc, desc = font.getmetrics()
    line_h = int((asc + desc) * lh)
    total = line_h * len(lines)
    y = cy - total // 2
    space = d.textlength(" ", font=font)
    sweep = ease((t_local - 0.15) / 0.4)
    for ln in lines:
        widths = [d.textlength(w, font=font) + (16 if (marker and is_kw(w)) else 0) for w in ln]
        lw = sum(widths) + space * (len(ln) - 1)
        x = (W - lw) / 2 if center else 100
        for w, ww in zip(ln, widths):
            kw = marker and is_kw(w)
            if kw and sweep > 0:
                pad = 8
                core = w.rstrip(".,:;?!»")
                lead = d.textlength(w[:len(w) - len(w.lstrip("¿¡«"))], font=font)
                cw = d.textlength(core, font=font) - lead
                x0, y0 = x + 8 + lead - pad, y + asc * 0.18
                x1 = x0 + (cw + 2 * pad) * sweep
                d.rounded_rectangle([x0, y0, x1, y + asc + desc * 0.55],
                                    radius=10, fill=YELLOW + (255,))
            fill = INK if (kw and sweep > 0.55) else color
            off = 8 if kw else 0
            if kw:
                core = w.rstrip(".,:;?!»")
                d.text((x + off, y), core, font=font, fill=fill + (255,))
                d.text((x + off + d.textlength(core, font=font), y), w[len(core):],
                       font=font, fill=color + (255,))
            else:
                d.text((x + off, y), w, font=font, fill=fill + (255,))
            x += ww + space
        y += line_h

def paste_alpha(base, layer, a):
    if a <= 0:
        return
    if a < 1:
        r, g, b, al = layer.split()
        al = al.point(lambda v: int(v * a))
        layer = Image.merge("RGBA", (r, g, b, al))
    base.alpha_composite(layer)

def text_center(d, xy, text, font, fill):
    x, y = xy
    w = d.textlength(text, font=font)
    d.text((x - w / 2, y), text, font=font, fill=fill)

# ---------------------------------------------------------------- fondo
def make_background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H * 0.42
    r = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / H) ** 2)
    glow = np.clip(1 - r * 1.6, 0, 1) ** 2
    base = np.array(BG, np.float32)[None, None, :]
    warm = np.array([42, 36, 26], np.float32)[None, None, :]
    img = base + warm * glow[..., None]
    vign = np.clip(1 - (r - 0.35) * 0.9, 0.55, 1)
    img *= vign[..., None]
    return img

BG_ARR = make_background()
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 5, (H, W, 1)).astype(np.float32) for _ in range(6)]

def background(fi):
    arr = np.clip(BG_ARR + GRAIN[(fi // 2) % len(GRAIN)], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")

# --------------------------------------------------------------- fuentes
F_SUB = F("InterDisplay-Bold.otf", 74)
F_HOOK = F("InterDisplay-Black.otf", 104)
F_BIG = F("InterDisplay-Black.otf", 92)
F_COL = F("InterDisplay-Black.otf", 70)
F_SMALL = F("Inter-Medium.otf", 36)
F_LABEL = F("Inter-SemiBold.otf", 34)
F_TAG = F("InterDisplay-Bold.otf", 58)
F_Q = F("InterDisplay-Black.otf", 120)
F_CREDIT = F("Inter-Regular.otf", 28)

SUB_Y = 1330   # centro del bloque de subtítulos (dentro de la zona segura)
VIS_Y = 700    # centro de la zona gráfica superior

# ----------------------------------------------------------- escenas
def scene_hook(base, t):
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    a = env(t, 0.0, 2.9, 0.15, 0.05)
    s = 0.92 + 0.08 * ease(t / 0.4)
    f = F("InterDisplay-Black.otf", int(118 * s))
    y = VIS_Y - 60
    # MIEDO ≠ EDUCACIÓN
    parts = [("MIEDO", True), ("  ≠  ", False), ("EDUCACIÓN", False)]
    total = sum(d.textlength(p, font=f) for p, _ in parts)
    # dos líneas si no cabe
    if total > 960:
        lines = [[("MIEDO", True)], [("≠", False)], [("EDUCACIÓN", False)]]
    else:
        lines = [parts]
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.0)
    y0 = y - lh * len(lines) // 2
    for ln in lines:
        lw = sum(d.textlength(p, font=f) for p, _ in ln)
        x = (W - lw) / 2
        for p, hl in ln:
            pw = d.textlength(p, font=f)
            if hl:
                sw = ease((t - 0.3) / 0.35)
                if sw > 0:
                    d.rounded_rectangle([x - 14, y0 + asc * 0.2, x - 14 + (pw + 28) * sw,
                                         y0 + asc + desc * 0.4], radius=12, fill=YELLOW + (255,))
                d.text((x, y0), p, font=f, fill=(INK if sw > 0.5 else WHITE) + (255,))
            else:
                d.text((x, y0), p, font=f, fill=WHITE + (255,))
            x += pw
        y0 += lh
    paste_alpha(base, lay, a)

def scene_columns(base, t):
    """3–15 s: CONCIENCIA / AMENAZA."""
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    a = env(t, 3.5, 14.95, 0.3, 0.25)
    # divisor
    grow = ease((t - 3.6) / 0.8)
    d.line([(W / 2, VIS_Y - 230), (W / 2, VIS_Y - 230 + 460 * grow)], fill=GREY + (160,), width=3)
    for (label, t_in, cx) in (("CONCIENCIA", 6.0, W * 0.27), ("AMENAZA", 10.8, W * 0.73)):
        k = ease((t - t_in) / 0.45)
        if k <= 0:
            continue
        col = Image.new("RGBA", (W, H))
        cd = ImageDraw.Draw(col)
        f = F_COL if label == "AMENAZA" else F("InterDisplay-Black.otf", 60)
        tw = cd.textlength(label, font=f)
        yy = VIS_Y - 70 + (1 - k) * 40
        sw = ease((t - t_in - 0.25) / 0.4)
        if sw > 0:
            cd.rounded_rectangle([cx - tw / 2 - 14, yy + 10, cx - tw / 2 - 14 + (tw + 28) * sw, yy + 86],
                                 radius=10, fill=YELLOW + (255,))
        cd.text((cx - tw / 2, yy), label, font=f, fill=(INK if sw > 0.5 else WHITE) + (255,))
        sub = "en la conciencia" if label == "CONCIENCIA" else "bajo la amenaza"
        text_center(cd, (cx, yy + 120), sub, F_SMALL, GREY + (255,))
        text_center(cd, (cx, yy + 165), "de las consecuencias", F_SMALL, GREY + (255,))
        paste_alpha(lay, col, k)
    # ≠ en el centro
    k = ease((t - 11.4) / 0.4)
    if k > 0:
        d.ellipse([W / 2 - 46, VIS_Y - 46, W / 2 + 46, VIS_Y + 46], fill=BG + (int(255 * k),))
        text_center(d, (W / 2, VIS_Y - 40), "≠", F("InterDisplay-Bold.otf", 64), YELLOW + (int(255 * k),))
    paste_alpha(base, lay, a)

def arrow_row(d, y, left, right, k, sw):
    fl = F("InterDisplay-Black.otf", 56)
    fr = F("InterDisplay-Black.otf", 64)
    lw = d.textlength(left, font=fl)
    lx = (W - (lw + 158 + d.textlength(right, font=fr))) / 2
    d.text((lx, y), left, font=fl, fill=GREY + (255,))
    ax0 = lx + lw + 28
    ax1 = ax0 + 90 * k
    d.line([(ax0, y + 36), (ax1, y + 36)], fill=WHITE + (255,), width=5)
    if k > 0.9:
        d.polygon([(ax1 + 4, y + 36), (ax1 - 16, y + 24), (ax1 - 16, y + 48)], fill=WHITE + (255,))
    rx = ax0 + 130
    rw = d.textlength(right, font=fr)
    if sw > 0 and right in ("CRITERIO",):
        d.rounded_rectangle([rx - 12, y + 6, rx - 12 + (rw + 24) * sw, y + 82], radius=10, fill=YELLOW + (255,))
    fill = INK if (sw > 0.5 and right == "CRITERIO") else WHITE
    d.text((rx, y - 4), right, font=fr, fill=fill + (int(255 * k),))

def scene_criterio(base, t):
    """15–30 s: CRITERIO frente a OBEDIENCIA."""
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    a = env(t, 15.0, 29.95, 0.3, 0.25)
    k1 = ease((t - 17.6) / 0.6)
    k2 = ease((t - 23.2) / 0.6)
    arrow_row(d, VIS_Y - 170, "CONCIENCIA", "CRITERIO", k1, ease((t - 18.0) / 0.4))
    if k2 > 0:
        arrow_row(d, VIS_Y + 40, "AMENAZA", "OBEDIENCIA", k2, 0)
    k3 = ease((t - 26.8) / 0.5)
    if k3 > 0:
        fs = F("InterDisplay-SemiBoldItalic.otf", 44)
        text_center(d, (W / 2 + 120, VIS_Y + 140), "(sometimiento)", fs, GREY + (int(255 * k3),))
    paste_alpha(base, lay, a)

def price_tag(d, cx, cy, price, alpha, angle_drop):
    # etiqueta con cordel
    tw, th = 360, 200
    x0, y0 = cx - tw / 2, cy - th / 2 + angle_drop
    d.line([(cx - 140, VIS_Y - 330), (x0 + 30, y0 + th / 2)], fill=GREY + (alpha,), width=3)
    pts = [(x0, y0 + th / 2), (x0 + 60, y0), (x0 + tw, y0), (x0 + tw, y0 + th), (x0 + 60, y0 + th)]
    d.polygon(pts, fill=(236, 228, 210, alpha))
    d.ellipse([x0 + 22, y0 + th / 2 - 10, x0 + 42, y0 + th / 2 + 10], fill=BG + (alpha,))
    f = F("InterDisplay-Black.otf", 96)
    text_center(d, (cx + 30, y0 + 40), price, f, INK + (alpha,))

def scene_kant(base, t):
    """30–52 s: Kant y el tendero."""
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    a = env(t, 30.0, 51.95, 0.3, 0.3)
    # Parte A: Kant + dos tipos de acción (30–37)
    ka = env(t, 30.0, 37.0, 0.4, 0.3)
    if ka > 0:
        al = int(255 * ka)
        text_center(d, (W / 2, VIS_Y - 280), "KANT", F("InterDisplay-Black.otf", 120), WHITE + (al,))
        text_center(d, (W / 2, VIS_Y - 140), "Fundamentación de la metafísica", F_SMALL, GREY + (al,))
        text_center(d, (W / 2, VIS_Y - 95), "de las costumbres (1785)", F_SMALL, GREY + (al,))
        for txt, t_in, y in (("conforme al deber", 32.0, VIS_Y + 20), ("por deber", 34.8, VIS_Y + 150)):
            k = ease((t - t_in) / 0.45) * ka
            if k <= 0:
                continue
            f = F_TAG
            tw = d.textlength(txt, font=f)
            d.rounded_rectangle([W / 2 - tw / 2 - 34, y, W / 2 + tw / 2 + 34, y + 96], radius=48,
                                outline=(WHITE if txt == "por deber" else GREY) + (int(255 * k),), width=4)
            d.text((W / 2 - tw / 2, y + 12), txt, font=f,
                   fill=(WHITE if txt == "por deber" else GREY) + (int(255 * k),))
    # Parte B: el tendero (37–45.4)
    kb = env(t, 37.0, 45.4, 0.4, 0.3)
    if kb > 0:
        al = int(255 * kb)
        text_center(d, (W / 2, VIS_Y - 330), "EL TENDERO", F_LABEL, GREY + (al,))
        drop = 26 * math.sin(clamp((t - 37.6) / 0.9) * math.pi / 2)  # la mano baja la etiqueta
        # precio: 12,90 → 9,90 (el precio "justo")
        if t < 38.6:
            price = "12,90 €"
        else:
            price = "9,90 €"
        price_tag(d, W / 2, VIS_Y - 40, price, al, drop)
        if t >= 38.6:
            k = ease((t - 38.6) / 0.3)
            text_center(d, (W / 2 + 30, VIS_Y + 120), "precio justo", F_SMALL, GREY + (int(al * k),))
        k = ease((t - 42.4) / 0.5) * kb
        if k > 0:
            f = F("InterDisplay-Bold.otf", 48)
            txt = "…por miedo a perder clientes"
            tw = d.textlength(txt, font=f)
            d.text((W / 2 - tw / 2, VIS_Y + 210), txt, font=f, fill=WHITE + (int(255 * k),))
    # Parte C: la pregunta (45.4–52)
    kc = env(t, 45.4, 51.95, 0.45, 0.3)
    if kc > 0:
        q = Image.new("RGBA", (W, H))
        draw_text_block(q, "¿Lo hace porque es justo o por miedo?", F("InterDisplay-Black.otf", 86),
                        VIS_Y - 40, t - 45.6, maxw=860)
        paste_alpha(lay, q, kc)
    paste_alpha(base, lay, a)

def scene_cierre(base, t):
    """52–68 s: ¿Obedece o entiende?"""
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    # bloque superior 52–62.4: "MIEDO" que se apaga
    k = env(t, 52.0, 62.4, 0.4, 0.4)
    if k > 0:
        m = Image.new("RGBA", (W, H))
        draw_text_block(m, "miedo", F("InterDisplay-Black.otf", 150), VIS_Y - 40, t - 52.2)
        fade = 1 - 0.75 * ease((t - 54.4) / 3.0)  # "cercenas": se va apagando
        paste_alpha(lay, m, k * fade)
    # pregunta final 62.4–68
    kq = ease((t - 62.6) / 0.7)
    if kq > 0:
        fq = F_Q
        y = H / 2 - 210
        for line, yy in (("¿Obedece", y), ("o entiende?", y + 150)):
            text_center(d, (W / 2, yy + (1 - kq) * 30), line, fq, WHITE + (int(255 * kq),))
    paste_alpha(base, lay, 1.0)

# ---------------------------------------------------------------- frame
def render_frame(fi):
    t = fi / FPS
    if 2.9 <= t < 3.45:            # corte a negro + silencio
        return Image.new("RGB", (W, H), (6, 6, 6))
    base = background(fi)
    if t < 2.9:
        scene_hook(base, t)
    elif t < 15:
        scene_columns(base, t)
    elif t < 30:
        scene_criterio(base, t)
    elif t < 52:
        scene_kant(base, t)
    else:
        scene_cierre(base, t)
    # subtítulos
    for (t0, t1, txt) in SUBS:
        a = env(t, t0, t1, 0.18, 0.12)
        if a > 0:
            lay = Image.new("RGBA", (W, H))
            font = F_HOOK if t1 <= 2.95 else F_SUB
            # sombra suave para legibilidad sobre vídeo
            draw_text_block(lay, txt, font, SUB_Y + (1 - ease((t - t0) / 0.25)) * 18, t - t0,
                            maxw=900)
            shadow = lay.copy().filter(ImageFilter.GaussianBlur(8))
            r, g, b, al = shadow.split()
            shadow = Image.merge("RGBA", (r.point(lambda v: 0), g.point(lambda v: 0),
                                          b.point(lambda v: 0), al.point(lambda v: int(v * 0.6))))
            paste_alpha(base, shadow, a)
            paste_alpha(base, lay, a)
    # crédito de la fuente
    d = ImageDraw.Draw(base)
    text_center(d, (W / 2, 1640), "Fragmento: Radio Córdoba · Cadena SER  ·  vía @donjosekarlos",
                F_CREDIT, (120, 116, 108, 255))
    return base.convert("RGB")

# ---------------------------------------------------------------- audio
def make_audio(path):
    sr = 48000
    n = int(DUR * sr)
    t = np.arange(n) / sr
    # acordes lentos, muy suaves (Am – F – C – G), cada 8 s
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
              (196.0, 261.63, 329.63), (196.0, 246.94, 293.66)]
    out = np.zeros(n, np.float32)
    seg = 8.0
    for i in range(int(math.ceil(DUR / seg)) + 1):
        c = chords[i % len(chords)]
        s0 = i * seg - 1.5
        e0 = s0 + seg + 3.0
        idx = (t >= max(s0, 0)) & (t < min(e0, DUR))
        tt = t[idx] - s0
        L = e0 - s0
        envl = np.sin(np.clip(tt / L, 0, 1) * np.pi) ** 1.5
        for j, f in enumerate(c):
            det = 1 + 0.0015 * (j - 1)
            out[idx] += (np.sin(2 * np.pi * f * det * t[idx]) * 0.6 +
                         np.sin(2 * np.pi * f * 0.5 * t[idx]) * 0.25) * envl
    # pulso lento de respiración
    out *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.1 * t)
    # silencio de medio segundo tras el gancho
    g = np.ones(n, np.float32)
    s, e = int(2.85 * sr), int(3.5 * sr)
    g[s:e] = 0.0
    ramp = int(0.08 * sr)
    g[s - ramp:s] = np.linspace(1, 0, ramp)
    g[e:e + ramp * 4] = np.linspace(0, 1, ramp * 4)
    # fade in / out
    fi_ = int(1.2 * sr)
    g[:fi_] *= np.linspace(0, 1, fi_)
    fo = int(3.0 * sr)
    g[-fo:] *= np.linspace(1, 0, fo)
    out *= g
    out = out / np.max(np.abs(out)) * 0.12   # ≈ -18 dBFS de pico: fondo, no protagonista
    st = np.stack([out, np.roll(out, 240)], axis=1)
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())

# ---------------------------------------------------------------- srt
def srt_time(x):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def make_srt(path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(SUBS, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")

# --------------------------------------------------------------- portada
def make_cover(path):
    base = background(0)
    lay = Image.new("RGBA", (W, H))
    draw_text_block(lay, "Educar con miedo no educa", F("InterDisplay-Black.otf", 150),
                    H / 2 - 120, 5.0, maxw=900, lh=1.12)
    base.alpha_composite(lay)
    d = ImageDraw.Draw(base)
    text_center(d, (W / 2, H / 2 + 330), "Enseña a obedecer.", F("InterDisplay-SemiBold.otf", 60), GREY + (255,))
    base.convert("RGB").save(path)

# ------------------------------------------------------------------ main
if __name__ == "__main__":
    wav = os.path.join(OUT, "_fondo.wav")
    make_audio(wav)
    make_srt(os.path.join(OUT, "subtitulos.srt"))
    make_cover(os.path.join(OUT, "portada.png"))
    mp4 = os.path.join(OUT, "reel_miedo_educacion.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DUR * FPS)
    for fi in range(total):
        p.stdin.write(render_frame(fi).tobytes())
        if fi % 300 == 0:
            print(f"{fi}/{total}", flush=True)
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print("OK", mp4)
