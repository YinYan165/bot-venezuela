"""Genera la narración del reel con la «Voz para shorts» de VoiceStudio.

Requiere VoiceStudio abierto (servicio local en http://127.0.0.1:3900).
Crea un .wav por frase en la carpeta voz/ y muestra lo que dura cada una.
Uso: .venv/bin/python generar_voz.py            (todas las frases)
     .venv/bin/python generar_voz.py 01 05      (solo esas)
"""
import json
import os
import sys
import urllib.request
import wave

API = "http://127.0.0.1:3900/v1/audio/speech"
VOZ = "448fcc6e"  # «Voz para shorts»
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voz")

FRASES = {
    "01_gancho": "Educar con miedo no educa. Enseña a obedecer.",
    "02_mira": "Mira esta escena dos veces.",
    "03_corre": "Sofía corre por casa con un vaso de zumo.",
    "04_amenaza": "Primera vez: la amenaza.",
    "05_se_para": "Sofía se para. Pero en cuanto su madre se va… vuelve a correr.",
    "06_obedece": "Con miedo, obedece mientras la miras.",
    "07_conciencia": "Segunda vez: la conciencia.",
    "08_explica": "Su madre se agacha y le explica: si vas corriendo, el vaso se puede romper y te puedes cortar.",
    "09_despacio": "Su madre se va… y Sofía camina despacio.",
    "10_entiende": "Con conciencia, entiende por qué. Y lo hace aunque no la mires.",
    "11_kant": "Kant ya lo decía: no es lo mismo hacer lo correcto por miedo, que hacerlo porque lo entiendes.",
    "12_cierre": "Entonces… ¿quieres que obedezca cuando la miras? ¿O que entienda cuando no la miras?",
}

def generar(clave, texto):
    body = json.dumps({"input": texto, "voice": VOZ, "response_format": "wav",
                       "language": "es", "speed": 1.0}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = r.read()
    path = os.path.join(OUT, clave + ".wav")
    with open(path, "wb") as f:
        f.write(data)
    with wave.open(path) as w:
        dur = w.getnframes() / w.getframerate()
    print(f"{clave}: {dur:5.2f} s  «{texto}»", flush=True)
    return dur

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    pedir = sys.argv[1:]
    total = 0.0
    for clave, texto in FRASES.items():
        if pedir and not any(clave.startswith(p) for p in pedir):
            continue
        total += generar(clave, texto)
    print(f"TOTAL voz: {total:.1f} s")
