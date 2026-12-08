"""Anima el reel «¿Obedece o entiende?» con Sofía, sincronizado con la voz.

Lee las frases de voz/*.wav (las genera generar_voz.py con VoiceStudio),
monta la línea de tiempo a partir de lo que dura cada una y genera:
    reel_sofia.mp4   1080x1920, 30 fps, voz + fondo musical suave

Uso:
    python animar.py             vídeo completo
    python animar.py --preview   hoja con fotogramas clave (rápido)
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

import dibujos as D
from dibujos import F, P, S, W, H

HERE = os.path.dirname(os.path.abspath(__file__))
VOZ_DIR = os.path.join(HERE, "voz")
FPS = 30

# Duraciones medidas con la «Voz para shorts» (se usan si no está la carpeta voz/)
DUR_ESTIMADA = {
    "01_gancho": 2.64, "02_mira": 1.67, "03_corre": 2.37, "04_amenaza": 1.81,
    "05_se_para": 3.44, "06_obedece": 2.08, "07_conciencia": 1.95, "08_explica": 5.12,
    "09_despacio": 2.30, "10_entiende": 3.49, "11_kant": 5.44, "12_cierre": 5.05,
}

def wav_dur(key):
    p = os.path.join(VOZ_DIR, key + ".wav")
    if os.path.exists(p):
        with wave.open(p) as w:
            return w.getnframes() / w.getframerate()
    return DUR_ESTIMADA[key]

# ------------------------------------------------------------ línea de tiempo
class Timeline:
    def __init__(self):
        self.t = 0.0
        self.v = {}       # clave -> (inicio, fin)
        self.mark = {}    # marcas de escena
    def say(self, key, pre=0.0, post=0.25):
        a = self.t + pre
        b = a + wav_dur(key)
        self.v[key] = (a, b)
        self.t = b + post
        return a, b
    def wait(self, s):
        self.t += s
    def scene(self, name):
        self.mark[name] = self.t

TL = Timeline()
TL.scene("s1"); TL.say("01_gancho", pre=0.9, post=0.35)
TL.scene("negro"); TL.wait(0.45)
TL.scene("s2"); TL.say("02_mira", pre=0.3); TL.say("03_corre", post=0.3)
TL.scene("s3"); TL.say("04_amenaza", post=0.1)
BUB1 = TL.t; TL.wait(2.0)                                 # bocadillo de la amenaza
TL.say("05_se_para", post=0.3); TL.say("06_obedece", post=0.7)
TL.scene("s4"); TL.say("07_conciencia", pre=0.3, post=0.1)
TL.say("08_explica", post=0.2); NOD = TL.t; TL.wait(0.6)  # Sofía asiente
TL.say("09_despacio", post=0.2); TL.say("10_entiende", post=0.8)
TL.scene("s5"); TL.say("11_kant", pre=0.4, post=0.8)
TL.scene("s6"); TL.say("12_cierre", pre=0.5, post=2.6)
DUR = TL.t
V = TL.v
M = TL.mark

# ------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3

def ease_io(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def back_out(x, c=1.7):
    x = clamp(x)
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def prog(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def lerp(a, b, k):
    return a + (b - a) * k

# ------------------------------------------------------------ sprites
_cache = {}

def sprite(key, draw_fn):
    """Dibuja algo una vez en un lienzo transparente y lo recorta."""
    if key not in _cache:
        c = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        draw_fn(c)
        bb = c.getbbox() or (0, 0, 1, 1)
        _cache[key] = (c.crop(bb), bb[0], bb[1])
    return _cache[key]

def paste(img, spr, dx=0.0, dy=0.0, scale=1.0, alpha=1.0, anchor=None):
    """Pega un sprite desplazado (dx, dy en px de 1080) y escalado sobre su ancla."""
    im, ox, oy = spr
    if alpha <= 0.01 or scale <= 0.01:
        return
    w, h = im.size
    ax, ay = anchor if anchor else (ox + w / 2, oy + h / 2)
    ax, ay = ax if anchor is None else ax * S, ay if anchor is None else ay * S
    if abs(scale - 1) > 0.003:
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        im = im.resize((nw, nh), Image.BILINEAR)
    else:
        nw, nh = w, h
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    x = ax + (ox - ax) * scale + dx * S
    y = ay + (oy - ay) * scale + dy * S
    img.alpha_composite(im, (int(round(x)), int(round(y))))

def base_room(door_open):
    key = ("room", door_open)
    if key not in _cache:
        c = D.new_canvas()
        D.room(c, door_open=door_open)
        D.card_outline(c)
        _cache[key] = c
    return _cache[key].copy()

def sofia(img, x, t=0.0, pose="stand", face="happy", look=1, glass="hand", s=1.0,
          moving=False, speed=7.0, dy=0.0, alpha=1.0):
    stride, bob = 1.0, 0.0
    if moving:
        ph = math.sin(t * speed)
        stride = round(ph * 4) / 4 or 0.25        # 9 posiciones de zancada
        bob = -abs(math.cos(t * speed)) * (12 if pose == "run" else 4)
    key = ("sofia", pose, face, look, glass, s, stride)
    spr = sprite(key, lambda c: D.lucia(c, 540, 1290, s=s, pose=pose, face=face,
                                         look=look, glass_kind=glass, stride=stride))
    paste(img, spr, dx=x - 540, dy=bob + dy, alpha=alpha)

def madre(img, x, pose="stand", face="calm", look=1, alpha=1.0, t=0.0, moving=False):
    bob = -abs(math.sin(t * 6)) * 6 if moving else 0
    spr = sprite(("madre", pose, face, look), lambda c: D.madre(c, 540, 1290, pose=pose, face=face, look=look))
    paste(img, spr, dx=x - 540, dy=bob, alpha=alpha)

def pill(img, t, t0, text, fill=D.YELLOW, ink=D.INK):
    k = back_out(prog(t, t0, t0 + 0.45))
    spr = sprite(("pill", text), lambda c: D.label_pill(c, 300, text, fill=fill, ink=ink))
    paste(img, spr, scale=max(0.01, k), alpha=clamp(k * 1.5), anchor=(W / 2, 300))

def subt(img, t, t0, t1, text, kw=(), cy=1585, size=68):
    if t < t0 or t > t1 + 0.25:
        return
    k_in = back_out(prog(t, t0, t0 + 0.35))
    a = min(clamp((t - t0) / 0.15), clamp((t1 + 0.25 - t) / 0.25))
    spr = sprite(("sub", text), lambda c: D.subtitle(c, cy, text, size=size, keywords=kw))
    paste(img, spr, scale=lerp(0.8, 1.0, k_in), alpha=a, anchor=(W / 2, cy))

def bubble(img, t, t0, t1, key, draw, tail, shake=0.0):
    if t < t0 or t > t1 + 0.2:
        return
    k = back_out(prog(t, t0, t0 + 0.4), 2.2)
    a = min(clamp((t - t0) / 0.1), clamp((t1 + 0.2 - t) / 0.2))
    dx = shake * math.sin(t * 90) * (1 - prog(t, t0, t0 + 0.7)) if shake else 0
    spr = sprite(("bubble", key), draw)
    paste(img, spr, dx=dx, scale=max(0.01, k), alpha=a, anchor=tail)

KW = ("miedo", "amenaza", "conciencia", "entiende", "obedece")

# ------------------------------------------------------------ escenas
def s1_gancho(t):
    img = D.new_canvas((14, 12, 11))
    d = ImageDraw.Draw(img)
    d.ellipse([P(300, 1250), P(780, 1330)], fill=(48, 42, 36))
    land = 0.85
    k = ease_out(prog(t, 0.05, land))
    tip = lerp(-150, 850, k) + (8 * math.sin((t - land) * 30) * math.exp(-(t - land) * 6) if t > land else 0)
    # sombra
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([P(470, 860), P(610, 860), P(800, 1300), P(280, 1300)],
                               fill=(0, 0, 0, int(95 * k)))
    img.alpha_composite(sh)
    face = "scared" if t > land - 0.1 else "happy"
    pose = "frozen" if t > land - 0.1 else "stand"
    jump = -22 * math.sin(prog(t, land - 0.1, land + 0.2) * math.pi)
    sofia(img, 540, pose=pose, face=face, glass="none", s=1.1, dy=jump)
    hand = sprite(("hand",), lambda c: D.giant_hand(c, 540, 850, s=0.9))
    paste(img, hand, dy=tip - 850)
    a, b = V["01_gancho"]
    subt(img, t, a, b + 0.3, "Educar con miedo no educa.", kw=KW, size=80)
    return img

def s2_corre(t):
    img = base_room(False)
    t0, t1 = M["s2"], M["s3"]
    x = lerp(300, 780, ease_io(prog(t, t0 + 0.1, t1)))
    sofia(img, x, t, pose="run", face="happy", look=1, moving=True, speed=14)
    d = ImageDraw.Draw(img)
    D.motion_lines(d, x - 130, 1020)
    a, b = V["02_mira"]
    k = ease_out(prog(t, a - 0.1, a + 0.3))
    spr = sprite(("mira",), lambda c: D.text_c(ImageDraw.Draw(c), W / 2, 250, "Mira esta escena dos veces.",
                                               F("InterDisplay-Bold.otf", 50), D.WHITE))
    paste(img, spr, dy=(1 - k) * 20, alpha=k)
    return img

def s3_amenaza(t):
    a4, b4 = V["04_amenaza"]
    a5, b5 = V["05_se_para"]
    a6, b6 = V["06_obedece"]
    p5 = prog(t, a5, b5)
    leaving = p5 > 0.28
    img = base_room(door_open=(t < a4 + 1.0) or leaving)
    # madre: entra por la puerta, señala y se va
    if not leaving:
        mx = lerp(190, 330, ease_out(prog(t, a4, a4 + 1.0)))
        pose = "point" if t >= BUB1 - 0.1 else "stand"
        face = "angry" if t >= BUB1 - 0.1 else "calm"
        madre(img, mx, pose=pose, face=face, look=1, t=t, moving=t < a4 + 1.0,
              alpha=ease_out(prog(t, a4, a4 + 0.3)))
    else:
        kx = prog(p5, 0.28, 0.6)
        madre(img, lerp(330, 190, ease_io(kx)), pose="stand", face="calm", look=-1, t=t,
              moving=True, alpha=1 - ease_io(prog(kx, 0.6, 1)))
    # Sofía: corre, se congela y vuelve a correr cuando la madre se va
    if t < BUB1 + 0.15:
        x = lerp(560, 760, ease_out(prog(t, M["s3"], BUB1)))
        sofia(img, x, t, pose="run", face="happy", look=1, moving=True, speed=14)
    elif p5 < 0.6:
        jump = -26 * math.sin(prog(t, BUB1 + 0.15, BUB1 + 0.45) * math.pi)
        sofia(img, 760, pose="frozen", face="scared", look=-1, dy=jump)
    else:
        x = lerp(760, 420, ease_io(prog(t, a5 + 0.6 * (b5 - a5), b6 + 0.6)))
        sofia(img, x, t, pose="run", face="happy", look=-1, moving=True, speed=14)
    bubble(img, t, BUB1, a5 + 0.25 * (b5 - a5), "amenaza",
           lambda c: D.speech_bubble(c, 140, 440, 560, "¡Como lo rompas, te castigo!",
                                     tail_to=(380, 690), font_size=46, accent=(205, 70, 60)),
           tail=(380, 690), shake=10)
    pill(img, t, a4, "1 · AMENAZA", fill=(205, 70, 60), ink=(255, 255, 255))
    subt(img, t, a6, b6 + 0.5, "Obedece solo mientras la miras.", kw=KW)
    return img

def s4_conciencia(t):
    a7, b7 = V["07_conciencia"]
    a8, b8 = V["08_explica"]
    a9, b9 = V["09_despacio"]
    a10, b10 = V["10_entiende"]
    p9 = prog(t, a9, b9)
    leaving = t >= a9
    img = base_room(door_open=(t < a7 + 1.0) or (leaving and p9 > 0.1))
    if not leaving:
        if t < b7:
            mx = lerp(190, 380, ease_out(prog(t, a7, b7)))
            madre(img, mx, pose="stand", face="calm", look=1, t=t, moving=True,
                  alpha=ease_out(prog(t, a7, a7 + 0.3)))
        else:
            madre(img, 380, pose="crouch", face="calm", look=1)
    else:
        kx = prog(p9, 0.0, 0.5)
        madre(img, lerp(380, 190, ease_io(kx)), pose="stand", face="calm", look=-1, t=t,
              moving=True, alpha=1 - ease_io(prog(kx, 0.6, 1)))
    # Sofía
    if t < b7:
        x = lerp(820, 700, ease_out(prog(t, M["s4"], b7)))
        sofia(img, x, t, pose="run", face="happy", look=-1, moving=True, speed=14)
    elif t < a9 + 0.5 * (b9 - a9):
        nod = 10 * math.sin(prog(t, NOD, NOD + 0.6) * math.pi * 2) if NOD <= t <= NOD + 0.6 else 0
        face = "happy" if t >= NOD else "think"
        sofia(img, 700, pose="stand", face=face, look=-1, dy=nod)
    else:
        x = lerp(700, 860, prog(t, a9 + 0.5 * (b9 - a9), b10 + 0.8))
        sofia(img, x, t, pose="careful", face="focus", look=1, moving=True, speed=6)
    bubble(img, t, a8, b8 + 0.4, "conciencia",
           lambda c: D.speech_bubble(c, 300, 440, 680, "Si vas corriendo, el vaso se puede romper y te puedes cortar.",
                                     tail_to=(470, 860), font_size=42),
           tail=(470, 860))
    pill(img, t, a7, "2 · CONCIENCIA")
    subt(img, t, a10, b10 + 0.6, "Entiende… aunque nadie la mire.", kw=KW)
    return img

def draw_kant(c):
    d = ImageDraw.Draw(c)
    cx, cy = 540, 760
    # abrigo
    d.rounded_rectangle([P(cx - 170, cy + 120), P(cx + 170, cy + 420)], radius=120 * S, fill=(52, 60, 82))
    d.polygon([P(cx - 50, cy + 125), P(cx + 50, cy + 125), P(cx, cy + 250)], fill=(245, 242, 235))
    # peluca blanca con rizos
    D.circle(d, cx, cy - 10, 118, (226, 222, 214))
    for sx in (-1, 1):
        for i in range(3):
            D.circle(d, cx + sx * 112, cy - 20 + i * 52, 34, (214, 210, 200))
    # cara
    D.circle(d, cx, cy + 10, 92, D.SKIN)
    d.chord([P(cx - 104, cy - 120), P(cx + 104, cy - 10)], 180, 360, fill=(226, 222, 214))
    for sx in (-1, 1):
        D.circle(d, cx + sx * 32, cy + 10, 8, D.INK)
        D.limb(d, (cx + sx * 46, cy - 22), (cx + sx * 18, cy - 18), 6, (170, 160, 150))
    d.arc([P(cx - 24, cy + 30), P(cx + 24, cy + 60)], 20, 160, fill=D.INK, width=6 * S)
    D.limb(d, (cx, cy + 12), (cx + 10, cy + 34), 6, D.SKIN_SHADE)
    D.text_c(d, cx, cy + 450, "Immanuel Kant", F("InterDisplay-Bold.otf", 52), D.WHITE)
    D.text_c(d, cx, cy + 520, "filósofo, 1724-1804", F("Inter-Medium.otf", 34), D.GREY)

def card(c, cx, cy, text, fill, ink, size=50):
    d = ImageDraw.Draw(c)
    f = F("InterDisplay-Black.otf", size)
    tw = d.textlength(text, font=f) / S
    d.rounded_rectangle([P(cx - tw / 2 - 40, cy - 60), P(cx + tw / 2 + 40, cy + 60)],
                        radius=30 * S, fill=fill)
    D.text_c(d, cx, cy - size * 0.62, text, f, ink)

def s5_kant(t):
    img = D.new_canvas()
    a, b = V["11_kant"]
    k = back_out(prog(t, M["s5"], M["s5"] + 0.6))
    paste(img, sprite(("kant",), draw_kant), scale=max(0.01, lerp(0.85, 1, k)), alpha=clamp(k),
          anchor=(540, 760), dy=-120)
    # «por miedo» ≠ «porque lo entiende»
    k1 = back_out(prog(t, a + 0.45 * (b - a), a + 0.45 * (b - a) + 0.4))
    k2 = back_out(prog(t, a + 0.75 * (b - a), a + 0.75 * (b - a) + 0.4))
    paste(img, sprite(("c1",), lambda c: card(c, 540, 1360, "por miedo", (70, 62, 56), D.WHITE)),
          scale=max(0.01, k1), alpha=clamp(k1), anchor=(540, 1360))
    if k2 > 0:
        d = ImageDraw.Draw(img)
        D.text_c(d, 540, 1430, "≠", F("InterDisplay-Black.otf", 70), D.GREY + (int(255 * clamp(k2)),))
    paste(img, sprite(("c2",), lambda c: card(c, 540, 1590, "porque lo entiende", D.YELLOW, D.INK)),
          scale=max(0.01, k2), alpha=clamp(k2), anchor=(540, 1590))
    return img

def s6_cierre(t):
    img = D.new_canvas()
    d = ImageDraw.Draw(img)
    a, b = V["12_cierre"]
    d.ellipse([P(300, 1250), P(780, 1330)], fill=(44, 38, 33))
    breathe = 4 * math.sin(t * 2.2)
    sofia(img, 540, pose="stand", face="think", glass="none", s=1.25, dy=breathe)
    fq = F("InterDisplay-Black.otf", 112)
    k1 = back_out(prog(t, a + 0.3 * (b - a), a + 0.3 * (b - a) + 0.45))
    k2 = back_out(prog(t, a + 0.68 * (b - a), a + 0.68 * (b - a) + 0.45))
    paste(img, sprite(("q1",), lambda c: D.text_c(ImageDraw.Draw(c), W / 2, 330, "¿Obedece", fq, D.WHITE)),
          scale=max(0.01, k1), alpha=clamp(k1), anchor=(540, 390))
    paste(img, sprite(("q2",), lambda c: D.text_c(ImageDraw.Draw(c), W / 2, 470, "o entiende?", fq, D.YELLOW)),
          scale=max(0.01, k2), alpha=clamp(k2), anchor=(540, 530))
    return img

SCENES = [("s1", s1_gancho), ("negro", None), ("s2", s2_corre), ("s3", s3_amenaza),
          ("s4", s4_conciencia), ("s5", s5_kant), ("s6", s6_cierre)]

# ------------------------------------------------------------ cámara
PUNCH = [0.85, BUB1, V["06_obedece"][0], V["10_entiende"][0],
         V["12_cierre"][0] + 0.68 * (V["12_cierre"][1] - V["12_cierre"][0])]

def camera(img, t, scene_t0, scene_t1):
    z = 1.0 + 0.03 * prog(t, scene_t0, scene_t1)
    for tp in PUNCH:
        if tp <= t < tp + 0.6:
            z += 0.035 * math.exp(-(t - tp) * 9)
    if z <= 1.0005:
        return img
    cw, ch = W / z, H / z
    box = ((W - cw) / 2, (H - ch) / 2 - 20 * (z - 1), (W + cw) / 2, (H + ch) / 2 - 20 * (z - 1))
    return img.resize((W, H), Image.BICUBIC, box=box)

def render_frame(fi):
    t = fi / FPS
    names = [n for n, _ in SCENES]
    cur = None
    for i, (name, fn) in enumerate(SCENES):
        t0 = M[name]
        t1 = M[names[i + 1]] if i + 1 < len(names) else DUR
        if t0 <= t < t1 or (i == len(SCENES) - 1 and t >= t0):
            cur = (name, fn, t0, t1)
            break
    name, fn, t0, t1 = cur
    if fn is None:
        return Image.new("RGB", (W, H), (6, 6, 6))
    img = D.finish(fn(t))
    img = camera(img, t, t0, t1)
    # fundido de entrada de cada escena y salida final
    k = min(clamp((t - t0) / 0.22) if name != "s1" else 1.0, clamp((DUR - t) / 0.6))
    if k < 1:
        img = Image.blend(Image.new("RGB", (W, H), (6, 6, 6)), img, k)
    return img

# ------------------------------------------------------------ audio
def make_audio(path):
    sr = 48000
    n = int(DUR * sr) + sr
    t = np.arange(n) / sr
    voice = np.zeros(n, np.float32)
    for key, (a, b) in V.items():
        p = os.path.join(VOZ_DIR, key + ".wav")
        if not os.path.exists(p):
            continue
        with wave.open(p) as w:
            vsr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(w.getnframes())
        x = np.frombuffer(raw, {2: np.int16, 4: np.int32}[sw]).astype(np.float32)
        x /= float(2 ** (8 * sw - 1))
        if ch > 1:
            x = x.reshape(-1, ch).mean(axis=1)
        x = np.interp(np.arange(int(len(x) * sr / vsr)) * vsr / sr, np.arange(len(x)), x)
        i0 = int(a * sr)
        voice[i0:i0 + len(x)] += x[:n - i0]
    pk = np.max(np.abs(voice))
    if pk > 0:
        voice *= 0.85 / pk
    # fondo: acordes suaves (Am – F – C – G)
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63),
              (196.0, 261.63, 329.63), (196.0, 246.94, 293.66)]
    music = np.zeros(n, np.float32)
    seg = 6.0
    for i in range(int(DUR / seg) + 2):
        c = chords[i % 4]
        s0 = i * seg - 1.5
        idx = (t >= max(s0, 0)) & (t < s0 + seg + 3)
        envl = np.sin(np.clip((t[idx] - s0) / (seg + 3), 0, 1) * np.pi) ** 1.5
        for j, f in enumerate(c):
            music[idx] += (np.sin(2 * np.pi * f * (1 + 0.0015 * (j - 1)) * t[idx]) * 0.6 +
                           np.sin(np.pi * f * t[idx]) * 0.25) * envl
    music /= np.max(np.abs(music))
    # baja la música mientras hay voz
    act = (np.abs(voice) > 0.02).astype(np.float32)
    k = int(0.25 * sr)
    act = np.convolve(act, np.ones(k, np.float32) / k, mode="same")
    duck = 0.16 - 0.10 * np.clip(act * 3, 0, 1)
    g = np.ones(n, np.float32)
    fo = int(2.0 * sr)
    end = int(DUR * sr)
    g[end - fo:end] = np.linspace(1, 0, fo)
    g[end:] = 0
    g[:int(0.8 * sr)] = np.linspace(0, 1, int(0.8 * sr))
    # silencio de medio segundo tras el gancho
    s, e = int(M["negro"] * sr), int(M["s2"] * sr)
    g[s:e] *= 0.15
    mix = voice + music * duck * g
    mix = np.clip(mix, -1, 1)
    st = np.stack([mix, mix], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------ main
def preview():
    keys = [0.6, 1.6, M["s2"] + 1.2, BUB1 + 0.3, V["05_se_para"][1] + 0.4, V["06_obedece"][0] + 0.6,
            V["08_explica"][0] + 1.0, V["10_entiende"][0] + 0.6, V["11_kant"][1] - 0.2, DUR - 1.0]
    th = [render_frame(int(k * FPS)).resize((270, 480), Image.LANCZOS) for k in keys]
    sheet = Image.new("RGB", (270 * 5 + 60, 480 * 2 + 30), (10, 10, 10))
    for i, im in enumerate(th):
        sheet.paste(im, (10 + (i % 5) * 280, 10 + (i // 5) * 490))
    out = os.path.join(HERE, "prueba", "preview_animacion.png")
    sheet.save(out)
    print("preview:", out)

if __name__ == "__main__":
    print(f"Duración total: {DUR:.1f} s")
    for k, (a, b) in V.items():
        print(f"  {a:5.2f}-{b:5.2f}  {k}")
    if "--preview" in sys.argv:
        preview()
        sys.exit()
    wav = os.path.join(HERE, "_mezcla.wav")
    make_audio(wav)
    mp4 = os.path.join(HERE, "reel_sofia.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DUR * FPS)
    workers = max(1, (os.cpu_count() or 2) - 2)
    with Pool(workers) as pool:
        for i, im in enumerate(pool.imap(render_frame, range(total), chunksize=6)):
            p.stdin.write(im.tobytes())
            if i % 150 == 0:
                print(f"  fotograma {i}/{total}", flush=True)
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print("OK:", mp4)
