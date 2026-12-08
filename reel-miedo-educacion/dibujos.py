"""Personajes y escenarios del reel didáctico «¿Obedece o entiende?».

Todo se dibuja a doble resolución (S=2) y se reduce al final para que los
bordes salgan suaves. Las coordenadas se escriben en el espacio 1080x1920.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
S = 2  # supermuestreo

def _find_fonts():
    """Carpeta con la fuente Inter (Linux o Mac)."""
    for d in ("/usr/share/fonts/opentype/inter/", os.path.expanduser("~/Library/Fonts/"),
              "/Library/Fonts/"):
        if os.path.exists(os.path.join(d, "InterDisplay-Black.otf")):
            return d
    raise SystemExit("No encuentro la fuente Inter. Instálala desde https://rsms.me/inter/")

FD = _find_fonts()
_fonts = {}
def F(name, size):
    key = (name, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FD + name, int(size * S))
    return _fonts[key]

# ------------------------------------------------------------- paleta
BG = (24, 21, 19)
WALL = (244, 234, 216)
WALL_SHADE = (232, 219, 197)
FLOOR = (201, 160, 122)
FLOOR_LINE = (184, 141, 104)
INK = (38, 32, 28)
WHITE = (250, 247, 240)
GREY = (150, 144, 134)
YELLOW = (255, 204, 0)
SKIN = (241, 194, 160)
SKIN_SHADE = (226, 172, 136)
HAIR_L = (92, 58, 38)      # pelo de Sofía
HAIR_M = (52, 36, 30)      # pelo de la madre
DRESS = (255, 196, 36)     # vestido de Sofía (amarillo = protagonista)
MOM_TOP = (205, 104, 78)
MOM_PANTS = (58, 74, 104)
GLASS = (210, 236, 245)
JUICE = (247, 147, 30)
BLUSH = (240, 150, 130)

# ------------------------------------------------------------ utilidades
def P(x, y):
    return (x * S, y * S)

def new_canvas(color=BG):
    return Image.new("RGBA", (W * S, H * S), color + (255,))

def finish(img):
    return img.resize((W, H), Image.LANCZOS).convert("RGB")

def limb(d, a, b, width, color):
    """Trazo grueso con extremos redondeados."""
    d.line([P(*a), P(*b)], fill=color, width=int(width * S))
    r = width / 2
    for (x, y) in (a, b):
        d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=color)

def poly_limb(d, pts, width, color):
    for a, b in zip(pts, pts[1:]):
        limb(d, a, b, width, color)

def circle(d, cx, cy, r, fill, outline=None, w=0):
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)], fill=fill,
              outline=outline, width=int(w * S) if w else 0)

def rot(px, py, cx, cy, ang):
    a = math.radians(ang)
    dx, dy = px - cx, py - cy
    return (cx + dx * math.cos(a) - dy * math.sin(a),
            cy + dx * math.sin(a) + dy * math.cos(a))

def text_c(d, cx, y, txt, font, fill):
    tw = d.textlength(txt, font=font) / S
    d.text(P(cx - tw / 2, y), txt, font=font, fill=fill)

# ------------------------------------------------------------ escenario
CARD = (60, 400, 1020, 1450)   # «ventana» del cuento
FLOOR_Y = 1290

def room(img, door_open=False):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = CARD
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([P(x0, y0), P(x1, y1)], radius=44 * S, fill=255)
    layer = Image.new("RGBA", img.size, WALL + (255,))
    ld = ImageDraw.Draw(layer)
    # zócalo y suelo
    ld.rectangle([P(x0, FLOOR_Y - 40), P(x1, FLOOR_Y)], fill=WALL_SHADE)
    ld.rectangle([P(x0, FLOOR_Y), P(x1, y1)], fill=FLOOR)
    for i in range(6):
        xx = x0 + 40 + i * 170
        ld.line([P(xx, FLOOR_Y + 30), P(xx + 120, FLOOR_Y + 30)], fill=FLOOR_LINE, width=4 * S)
        ld.line([P(xx + 80, FLOOR_Y + 95), P(xx + 200, FLOOR_Y + 95)], fill=FLOOR_LINE, width=4 * S)
    # ventana
    ld.rounded_rectangle([P(640, 560), P(900, 820)], radius=14 * S, fill=(190, 220, 232),
                         outline=(255, 255, 255), width=12 * S)
    ld.line([P(770, 560), P(770, 820)], fill=(255, 255, 255), width=10 * S)
    ld.line([P(640, 690), P(900, 690)], fill=(255, 255, 255), width=10 * S)
    # puerta (izquierda)
    ld.rectangle([P(110, 700), P(300, FLOOR_Y)], fill=(176, 128, 92))
    if door_open:
        ld.rectangle([P(122, 712), P(288, FLOOR_Y)], fill=(70, 52, 40))
        ld.polygon([P(122, 712), P(70, 690), P(70, FLOOR_Y + 20), P(122, FLOOR_Y)], fill=(196, 146, 106))
    else:
        ld.rectangle([P(122, 712), P(288, FLOOR_Y)], fill=(196, 146, 106))
        circle(ld, 268, 1010, 9, (240, 200, 90))
    # mesita con planta
    ld.rounded_rectangle([P(800, 1130), P(960, 1150)], radius=6 * S, fill=(150, 104, 70))
    ld.rectangle([P(815, 1150), P(830, FLOOR_Y)], fill=(150, 104, 70))
    ld.rectangle([P(930, 1150), P(945, FLOOR_Y)], fill=(150, 104, 70))
    ld.polygon([P(850, 1130), P(910, 1130), P(900, 1070), P(860, 1070)], fill=(205, 110, 80))
    for ang in (-40, -10, 20, 50):
        ex, ey = rot(880, 980, 880, 1070, ang)
        ld.ellipse([P(ex - 22, ey - 40), P(ex + 22, ey + 40)], fill=(110, 160, 100))
    img.paste(layer, (0, 0), mask)

def card_outline(img):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = CARD
    d.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=44 * S, outline=(60, 52, 46), width=4 * S)

# ------------------------------------------------------------- objetos
def glass(d, cx, cy, s=1.0, tilt=0, spill=False):
    w, h = 34 * s, 50 * s
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
           (cx + w * 0.38, cy + h / 2), (cx - w * 0.38, cy + h / 2)]
    pts = [rot(x, y, cx, cy, tilt) for x, y in pts]
    d.polygon([P(*p) for p in pts], fill=GLASS, outline=(150, 190, 205), width=3 * S)
    jpts = [(cx - w * 0.44, cy - h * 0.05), (cx + w * 0.44, cy - h * 0.05),
            (cx + w * 0.36, cy + h / 2 - 3), (cx - w * 0.36, cy + h / 2 - 3)]
    jpts = [rot(x, y, cx, cy, tilt) for x, y in jpts]
    d.polygon([P(*p) for p in jpts], fill=JUICE)
    if spill:
        for i, (dx, dy, r) in enumerate(((26, -40, 8), (40, -58, 6), (52, -34, 5))):
            circle(d, cx + dx * s, cy + dy * s, r * s, JUICE)

def motion_lines(d, x, y, n=3, length=70, color=(200, 180, 150)):
    for i in range(n):
        yy = y + i * 34
        limb(d, (x - length - i * 12, yy), (x - 14 - i * 12, yy), 7, color)

def speech_bubble(img, x, y, w, text, tail_to, font_size=40, color=WHITE, ink=INK, accent=None):
    d = ImageDraw.Draw(img)
    font = F("InterDisplay-Bold.otf", font_size)
    words, lines, cur = text.split(), [], []
    for wd in words:
        test = " ".join(cur + [wd])
        if cur and d.textlength(test, font=font) / S > w - 60:
            lines.append(" ".join(cur)); cur = [wd]
        else:
            cur.append(wd)
    lines.append(" ".join(cur))
    lh = font_size * 1.22
    h = lh * len(lines) + 50
    tx, ty = tail_to
    bx = x + w / 2
    d.polygon([P(bx - 30, y + h - 6), P(bx + 30, y + h - 6), P(tx, ty)], fill=color,
              outline=accent or color)
    d.rounded_rectangle([P(x, y), P(x + w, y + h)], radius=34 * S, fill=color,
                        outline=accent, width=(6 * S) if accent else 0)
    d.polygon([P(bx - 26, y + h - 10), P(bx + 26, y + h - 10), P(tx, ty - 8)], fill=color)
    for i, ln in enumerate(lines):
        text_c(d, x + w / 2, y + 25 + i * lh, ln, font, ink)

# ----------------------------------------------------------- personajes
def lucia(img, x, y, s=1.0, pose="stand", face="happy", look=1, glass_kind="hand", stride=1.0):
    """Sofía: x,y = punto entre los pies. look=1 mira a la derecha, -1 izquierda."""
    d = ImageDraw.Draw(img)
    k = s
    lean = {"run": 12, "stand": 0, "careful": 0, "frozen": -3}[pose] * look
    hip = (x, y - 120 * k)
    sh = rot(x, y - 245 * k, hip[0], hip[1], lean)
    head = rot(x, y - 318 * k, hip[0], hip[1], lean)
    # piernas
    SHOE = (120, 70, 60)
    if pose == "run":
        # stride: -1..1, alterna qué pierna va delante (ciclo de carrera)
        for sg in (stride, -stride):
            fx = x + 80 * k * look * sg
            fy = y - 8 * k - (36 * k if sg < 0 else 0) * abs(sg)
            kx = x + (40 * sg + 12) * k * look
            poly_limb(d, [hip, (kx, y - 62 * k), (fx, fy)], 22 * k, SKIN)
            limb(d, (fx, fy), (fx + 24 * k * look, fy + (0 if sg >= 0 else -10 * k)), 22 * k, SHOE)
    elif pose == "careful":
        for sg in (stride, -stride):
            fx = x + (4 + 26 * sg) * k * look
            fy = y - 6 * k - (10 * k if sg < 0 else 0) * abs(sg)
            poly_limb(d, [hip, (fx, fy)], 22 * k, SKIN)
            limb(d, (fx, fy), (fx + 20 * k * look, fy + 2 * k), 22 * k, SHOE)
    else:
        for dx in (-24, 24):
            limb(d, (x + dx * k * 0.6, hip[1]), (x + dx * k, y - 6 * k), 22 * k, SKIN)
            limb(d, (x + dx * k, y - 6 * k), (x + dx * k + 20 * k * look, y - 4 * k), 22 * k, (120, 70, 60))
    # vestido
    dress = [(-36, -250), (36, -250), (80, -105), (-80, -105)]
    dress = [rot(x + dx * k, y + dy * k, hip[0], hip[1], lean) for dx, dy in dress]
    d.polygon([P(*p) for p in dress], fill=DRESS)
    # brazos
    lsh = (sh[0] - 30 * k, sh[1] + 12 * k)
    rsh = (sh[0] + 30 * k, sh[1] + 12 * k)
    front, back = (rsh, lsh) if look > 0 else (lsh, rsh)
    hand_pos = None
    if pose == "run":
        poly_limb(d, [back, (back[0] - 45 * k * look * stride, back[1] + 45 * k),
                      (back[0] - 62 * k * look * stride, back[1] + 10 * k)], 18 * k, SKIN)
        hand_pos = (front[0] + 95 * k * look, front[1] - 20 * k)
        poly_limb(d, [front, (front[0] + 50 * k * look, front[1] + 30 * k), hand_pos], 18 * k, SKIN)
    elif pose == "frozen":
        poly_limb(d, [lsh, (lsh[0] - 18 * k, lsh[1] + 70 * k), (lsh[0] - 14 * k, lsh[1] + 118 * k)], 18 * k, SKIN)
        hand_pos = (rsh[0] + 30 * k * look + 18 * k, rsh[1] + 70 * k)
        poly_limb(d, [rsh, (rsh[0] + 28 * k, rsh[1] + 52 * k), hand_pos], 18 * k, SKIN)
    elif pose == "careful":
        hand_pos = (sh[0] + 46 * k * look, sh[1] + 70 * k)
        poly_limb(d, [lsh, (lsh[0] + 10 * k * look, lsh[1] + 75 * k), hand_pos], 18 * k, SKIN)
        poly_limb(d, [rsh, (rsh[0] + 30 * k * look, rsh[1] + 70 * k), hand_pos], 18 * k, SKIN)
    else:
        for side in (lsh, rsh):
            dx = -1 if side is lsh else 1
            poly_limb(d, [side, (side[0] + 22 * k * dx, side[1] + 60 * k), (side[0] + 18 * k * dx, side[1] + 112 * k)], 18 * k, SKIN)
    if glass_kind == "hand" and hand_pos:
        tilt = {"run": 18 * look, "frozen": 0, "careful": 0}.get(pose, 0)
        glass(d, hand_pos[0] + 6 * k * look, hand_pos[1] - 28 * k, s=1.15 * k, tilt=tilt,
              spill=(pose == "run"))
    # cabeza
    hx, hy = head
    circle(d, hx, hy, 66 * k, HAIR_L)                         # pelo detrás
    circle(d, hx - 70 * k, hy + 10 * k, 26 * k, HAIR_L)      # coletas
    circle(d, hx + 70 * k, hy + 10 * k, 26 * k, HAIR_L)
    circle(d, hx - 70 * k, hy - 18 * k, 12 * k, YELLOW)
    circle(d, hx + 70 * k, hy - 18 * k, 12 * k, YELLOW)
    circle(d, hx + 4 * k * look, hy + 8 * k, 58 * k, SKIN)   # cara
    # flequillo
    d.chord([P(hx - 64 * k, hy - 70 * k), P(hx + 64 * k, hy + 30 * k)], 180, 360, fill=HAIR_L)
    face_x = hx + 12 * k * look
    draw_face(d, face_x, hy + 14 * k, k, face, look)

def draw_face(d, fx, fy, k, face, look):
    ex = 21 * k
    if face == "scared":
        for sx in (-1, 1):
            circle(d, fx + sx * ex, fy, 11 * k, WHITE, outline=INK, w=3 * k)
            circle(d, fx + sx * ex, fy + 2 * k, 4.5 * k, INK)
            limb(d, (fx + sx * ex - 10 * k, fy - 26 * k), (fx + sx * ex + 8 * k, fy - 30 * k + sx * 3 * k), 4 * k, INK)
        d.ellipse([P(fx - 9 * k, fy + 24 * k), P(fx + 9 * k, fy + 42 * k)], fill=INK)
        # gota de sudor
        dx, dy = fx + 62 * k * look, fy - 40 * k
        d.polygon([P(dx, dy - 18 * k), P(dx - 9 * k, dy + 2 * k), P(dx + 9 * k, dy + 2 * k)], fill=(120, 190, 230))
        circle(d, dx, dy + 3 * k, 9 * k, (120, 190, 230))
    else:
        for sx in (-1, 1):
            circle(d, fx + sx * ex, fy, 6.5 * k, INK)
        if face == "happy":
            d.arc([P(fx - 18 * k, fy + 8 * k), P(fx + 18 * k, fy + 36 * k)], 15, 165, fill=INK, width=int(5 * k * S))
        elif face == "focus":
            d.arc([P(fx - 11 * k, fy + 16 * k), P(fx + 11 * k, fy + 32 * k)], 20, 160, fill=INK, width=int(5 * k * S))
            for sx in (-1, 1):
                limb(d, (fx + sx * ex - 10 * k, fy - 18 * k), (fx + sx * ex + 10 * k, fy - 20 * k), 4 * k, INK)
        elif face == "think":
            limb(d, (fx - 7 * k, fy + 30 * k), (fx + 9 * k, fy + 28 * k), 5 * k, INK)
            limb(d, (fx + ex - 9 * k, fy - 19 * k), (fx + ex + 9 * k, fy - 23 * k), 4 * k, INK)
        elif face == "sad":
            d.arc([P(fx - 16 * k, fy + 26 * k), P(fx + 16 * k, fy + 46 * k)], 200, 340, fill=INK, width=int(5 * k * S))
    circle(d, fx - 36 * k, fy + 22 * k, 9 * k, BLUSH)
    circle(d, fx + 36 * k, fy + 22 * k, 9 * k, BLUSH)

def madre(img, x, y, s=1.0, pose="stand", face="calm", look=-1):
    d = ImageDraw.Draw(img)
    k = s
    if pose == "crouch":
        # de rodillas: torso más bajo
        hip = (x, y - 150 * k)
        knee_f = (x + 70 * k * look, y - 110 * k)
        poly_limb(d, [hip, knee_f, (x + 80 * k * look, y - 8 * k)], 40 * k, MOM_PANTS)
        poly_limb(d, [hip, (x - 20 * k * look, y - 10 * k), (x - 110 * k * look, y - 10 * k)], 40 * k, MOM_PANTS)
        top_y = hip[1]
        sh_y = top_y - 190 * k
    else:
        hip = (x, y - 300 * k)
        for dx in (-26, 26):
            limb(d, (x + dx * k, hip[1]), (x + dx * k * 1.2, y - 10 * k), 40 * k, MOM_PANTS)
            limb(d, (x + dx * k * 1.2, y - 10 * k), (x + dx * k * 1.2 + 26 * k * look, y - 8 * k), 30 * k, INK)
        top_y = hip[1]
        sh_y = top_y - 210 * k
    # torso
    d.rounded_rectangle([P(x - 62 * k, sh_y), P(x + 62 * k, top_y + 16 * k)], radius=40 * k * S, fill=MOM_TOP)
    # brazos
    fsh = (x + 48 * k * look, sh_y + 30 * k)
    bsh = (x - 48 * k * look, sh_y + 30 * k)
    if pose == "point":
        poly_limb(d, [bsh, (bsh[0] - 30 * k * look, sh_y + 110 * k), (bsh[0] - 10 * k * look, sh_y + 190 * k)], 30 * k, MOM_TOP)
        hand = (fsh[0] + 190 * k * look, fsh[1] - 30 * k)
        poly_limb(d, [fsh, (fsh[0] + 95 * k * look, fsh[1] - 10 * k)], 30 * k, MOM_TOP)
        limb(d, (fsh[0] + 95 * k * look, fsh[1] - 10 * k), hand, 26 * k, SKIN)
        limb(d, hand, (hand[0] + 50 * k * look, hand[1] - 6 * k), 12 * k, SKIN)   # índice
    elif pose == "crouch":
        poly_limb(d, [bsh, (bsh[0] - 20 * k * look, sh_y + 110 * k), (bsh[0] + 20 * k * look, sh_y + 170 * k)], 30 * k, MOM_TOP)
        poly_limb(d, [fsh, (fsh[0] + 70 * k * look, sh_y + 100 * k)], 30 * k, MOM_TOP)
        limb(d, (fsh[0] + 70 * k * look, sh_y + 100 * k), (fsh[0] + 130 * k * look, sh_y + 60 * k), 26 * k, SKIN)
    else:
        for side in (fsh, bsh):
            limb(d, side, (side[0], sh_y + 200 * k), 30 * k, MOM_TOP)
    # cuello y cabeza
    hx, hy = x + 6 * k * look, sh_y - 62 * k
    limb(d, (x, sh_y + 4 * k), (hx, hy + 30 * k), 26 * k, SKIN_SHADE)
    circle(d, hx - 30 * k * look, hy - 44 * k, 34 * k, HAIR_M)   # moño
    circle(d, hx, hy - 4 * k, 64 * k, HAIR_M)
    circle(d, hx + 8 * k * look, hy + 6 * k, 56 * k, SKIN)
    d.chord([P(hx - 62 * k, hy - 66 * k), P(hx + 66 * k, hy + 16 * k)], 180, 360, fill=HAIR_M)
    fx, fy = hx + 18 * k * look, hy + 10 * k
    ex = 20 * k
    if face == "angry":
        for sx in (-1, 1):
            circle(d, fx + sx * ex, fy, 6 * k, INK)
            limb(d, (fx + sx * ex - 12 * k * sx, fy - 26 * k), (fx + sx * ex + 10 * k * sx, fy - 14 * k), 5 * k, INK)
        d.ellipse([P(fx - 16 * k, fy + 18 * k), P(fx + 16 * k, fy + 44 * k)], fill=(120, 40, 40))
    else:
        for sx in (-1, 1):
            circle(d, fx + sx * ex, fy, 6 * k, INK)
        d.arc([P(fx - 16 * k, fy + 10 * k), P(fx + 16 * k, fy + 34 * k)], 20, 160, fill=INK, width=int(5 * k * S))

def giant_hand(img, cx, tip_y, s=1.0, color=(78, 66, 58, 255), cuff=(150, 50, 44, 255)):
    """Mano enorme que señala hacia abajo (la amenaza)."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    k = s
    shade = tuple(int(c * 0.8) for c in color[:3]) + (255,)
    # manga y puño de la camisa
    d.rectangle([P(cx - 40 * k, tip_y - 1100 * k), P(cx + 250 * k, tip_y - 640 * k)], fill=cuff)
    # palma / puño
    d.rounded_rectangle([P(cx - 60 * k, tip_y - 680 * k), P(cx + 260 * k, tip_y - 300 * k)],
                        radius=110 * k * S, fill=color)
    # dedos doblados (nudillos)
    for i in range(3):
        x0 = cx + 60 * k + i * 66 * k
        d.rounded_rectangle([P(x0, tip_y - 420 * k), P(x0 + 62 * k, tip_y - 250 * k)],
                            radius=31 * k * S, fill=shade)
    # pulgar
    d.rounded_rectangle([P(cx - 90 * k, tip_y - 600 * k), P(cx - 10 * k, tip_y - 380 * k)],
                        radius=40 * k * S, fill=shade)
    # índice que señala
    d.rounded_rectangle([P(cx - 48 * k, tip_y - 420 * k), P(cx + 48 * k, tip_y)],
                        radius=48 * k * S, fill=color)
    d.rounded_rectangle([P(cx - 30 * k, tip_y - 70 * k), P(cx + 30 * k, tip_y - 14 * k)],
                        radius=22 * k * S, fill=tuple(min(255, c + 30) for c in color[:3]) + (255,))
    img.alpha_composite(lay)

# ------------------------------------------------------------- textos
def label_pill(img, cy, text, fill=YELLOW, ink=INK, size=44):
    d = ImageDraw.Draw(img)
    f = F("InterDisplay-Black.otf", size)
    tw = d.textlength(text, font=f) / S
    d.rounded_rectangle([P(W / 2 - tw / 2 - 34, cy - size * 0.85), P(W / 2 + tw / 2 + 34, cy + size * 0.85)],
                        radius=size * S, fill=fill)
    text_c(d, W / 2, cy - size * 0.62, text, f, ink)

def subtitle(img, cy, text, size=66, keywords=()):
    """Subtítulo blanco centrado; las palabras clave llevan marcador amarillo."""
    d = ImageDraw.Draw(img)
    f = F("InterDisplay-Bold.otf", size)
    words = text.split()
    lines, cur = [], []
    for wd in words:
        test = " ".join(cur + [wd])
        if cur and d.textlength(test, font=f) / S > 900:
            lines.append(cur); cur = [wd]
        else:
            cur.append(wd)
    lines.append(cur)
    lh = size * 1.25
    y = cy - lh * len(lines) / 2
    sp = d.textlength(" ", font=f) / S
    for ln in lines:
        ws = [d.textlength(w, font=f) / S for w in ln]
        x = W / 2 - (sum(ws) + sp * (len(ln) - 1)) / 2
        for w, ww in zip(ln, ws):
            core = w.strip(".,:;¿?¡!…")
            if core.lower() in keywords:
                lead = w[:w.find(core)]
                lx = x + d.textlength(lead, font=f) / S
                cw = d.textlength(core, font=f) / S
                d.rounded_rectangle([P(lx - 8, y + size * 0.12), P(lx + cw + 8, y + size * 1.08)],
                                    radius=10 * S, fill=YELLOW)
                d.text(P(x, y), lead, font=f, fill=WHITE)
                d.text(P(lx, y), core, font=f, fill=INK)
                d.text(P(lx + cw, y), w[len(lead) + len(core):], font=f, fill=WHITE)
            else:
                d.text(P(x, y), w, font=f, fill=WHITE)
            x += ww + sp
        y += lh
