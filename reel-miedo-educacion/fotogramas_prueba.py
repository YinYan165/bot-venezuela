"""Fotogramas de prueba del reel «¿Obedece o entiende?» con Sofía."""
import os

from PIL import Image, ImageDraw

from dibujos import (BG, GREY, W, H, F, P, card_outline, finish, giant_hand, label_pill, lucia,
                     madre, motion_lines, new_canvas, room, speech_bubble, subtitle, text_c)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prueba")
os.makedirs(OUT, exist_ok=True)
KW = ("miedo", "amenaza", "conciencia", "entiende", "obedece")

def f1_gancho():
    img = new_canvas((14, 12, 11))
    d = ImageDraw.Draw(img)
    # foco de luz sobre Sofía
    d.ellipse([P(300, 1250), P(780, 1330)], fill=(48, 42, 36))
    lucia(img, 540, 1290, s=1.1, pose="frozen", face="scared", look=1, glass_kind="none")
    # sombra del dedo sobre Sofía
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([P(470, 860), P(610, 860), P(800, 1300), P(280, 1300)], fill=(0, 0, 0, 90))
    img.alpha_composite(sh)
    giant_hand(img, 540, 850, s=0.9)
    subtitle(img, 1580, "Educar con miedo no educa.", size=78, keywords=KW)
    return img

def f2_corre():
    img = new_canvas()
    room(img)
    lucia(img, 560, 1290, s=1.0, pose="run", face="happy", look=1)
    d = ImageDraw.Draw(img)
    motion_lines(d, 430, 1020)
    card_outline(img)
    text_c(d, W / 2, 250, "Mira esta escena dos veces.", F("InterDisplay-SemiBold.otf", 44), GREY)
    subtitle(img, 1580, "Sofía corre por casa con un vaso.", size=62)
    return img

def f3_amenaza():
    img = new_canvas()
    room(img)
    madre(img, 330, 1290, s=1.0, pose="point", face="angry", look=1)
    lucia(img, 760, 1290, s=1.0, pose="frozen", face="scared", look=-1)
    card_outline(img)
    speech_bubble(img, 140, 440, 560, "¡Como lo rompas, te castigo!", tail_to=(380, 690),
                  font_size=44, accent=(205, 70, 60))
    label_pill(img, 300, "1 · AMENAZA", fill=(205, 70, 60), ink=(255, 255, 255))
    subtitle(img, 1580, "Se para… por miedo.", size=70, keywords=KW)
    return img

def f4_vuelve():
    img = new_canvas()
    room(img, door_open=True)
    lucia(img, 600, 1290, s=1.0, pose="run", face="happy", look=1)
    d = ImageDraw.Draw(img)
    motion_lines(d, 470, 1020)
    card_outline(img)
    label_pill(img, 300, "1 · AMENAZA", fill=(205, 70, 60), ink=(255, 255, 255))
    subtitle(img, 1580, "Obedece solo mientras la miras.", size=66, keywords=KW)
    return img

def f5_conciencia():
    img = new_canvas()
    room(img)
    madre(img, 380, 1290, s=1.0, pose="crouch", face="calm", look=1)
    lucia(img, 700, 1290, s=1.0, pose="stand", face="think", look=-1)
    card_outline(img)
    speech_bubble(img, 300, 440, 680, "Si vas corriendo, el vaso se puede romper y te puedes cortar.",
                  tail_to=(470, 860), font_size=40)
    label_pill(img, 300, "2 · CONCIENCIA")
    subtitle(img, 1580, "Le explica el porqué.", size=70)
    return img

def f6_entiende():
    img = new_canvas()
    room(img, door_open=True)
    lucia(img, 600, 1290, s=1.0, pose="careful", face="focus", look=1)
    card_outline(img)
    label_pill(img, 300, "2 · CONCIENCIA")
    subtitle(img, 1580, "Entiende… aunque nadie la mire.", size=66, keywords=KW)
    return img

def f7_cierre():
    img = new_canvas()
    d = ImageDraw.Draw(img)
    d.ellipse([P(300, 1250), P(780, 1330)], fill=(44, 38, 33))
    lucia(img, 540, 1290, s=1.25, pose="stand", face="think", look=1, glass_kind="none")
    fq = F("InterDisplay-Black.otf", 110)
    text_c(d, W / 2, 330, "¿Obedece", fq, (250, 247, 240))
    text_c(d, W / 2, 470, "o entiende?", fq, (255, 204, 0))
    return img

FRAMES = [("1_gancho", f1_gancho), ("2_corre", f2_corre), ("3_amenaza", f3_amenaza),
          ("4_vuelve_a_correr", f4_vuelve), ("5_conciencia", f5_conciencia),
          ("6_entiende", f6_entiende), ("7_cierre", f7_cierre)]

if __name__ == "__main__":
    thumbs = []
    for name, fn in FRAMES:
        im = finish(fn())
        im.save(os.path.join(OUT, f"{name}.png"))
        thumbs.append(im.resize((360, 640), Image.LANCZOS))
    sheet = Image.new("RGB", (360 * 4 + 50, 640 * 2 + 30), (10, 10, 10))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (10 + (i % 4) * 370, 10 + (i // 4) * 650))
    sheet.save(os.path.join(OUT, "hoja_fotogramas.png"))
    print("OK")
