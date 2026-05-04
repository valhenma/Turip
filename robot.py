import speech_recognition as sr
import requests
import webbrowser
import subprocess
import unicodedata
import asyncio
import edge_tts
import pygame
from datetime import datetime
import json
import os
import time

# -------------------------------
# AUDIO
pygame.mixer.init()

# -------------------------------
# MEMORIA
archivo_memoria = "memoria.json"

if os.path.exists(archivo_memoria):
    try:
        with open(archivo_memoria, "r") as f:
            memoria = json.load(f)
    except:
        memoria = {}
else:
    memoria = {}

# asegurar estructura
memoria.setdefault("identidad", [])
memoria.setdefault("gustos", [])
memoria.setdefault("metas", [])
memoria.setdefault("preferencias", [])

def guardar_memoria():
    with open(archivo_memoria, "w") as f:
        json.dump(memoria, f)

# -------------------------------
# SALUDO
def saludo():
    hora = datetime.now().hour
    if 6 <= hora < 12:
        return "Buenos días"
    elif 12 <= hora < 19:
        return "Buenas tardes"
    else:
        return "Buenas noches"

# -------------------------------
# VOZ (CORREGIDA)
async def hablar_real(texto):
    archivo = f"voz_{int(time.time()*1000)}.mp3"

    communicate = edge_tts.Communicate(texto, "es-MX-DaliaNeural")
    await communicate.save(archivo)

    pygame.mixer.music.load(archivo)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()

    try:
        os.remove(archivo)
    except:
        pass

def hablar(texto):
    print("Robot:", texto)
    try:
        asyncio.run(hablar_real(texto))
    except:
        print("⚠️ Error de voz")

# -------------------------------
# LIMPIAR TEXTO
def limpiar(texto):
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    ).lower()

# -------------------------------
# APRENDER
def aprender(texto):

    if "soy" in texto:
        if texto not in memoria["identidad"]:
            memoria["identidad"].append(texto)
            hablar("Guardaré eso sobre ti")

    elif "me gusta" in texto or "me encanta" in texto:
        if texto not in memoria["gustos"]:
            memoria["gustos"].append(texto)
            hablar("Lo recordaré")

    elif "quiero" in texto:
        if texto not in memoria["metas"]:
            memoria["metas"].append(texto)
            hablar("Lo tendré en cuenta")

    elif "prefiero" in texto or "favorita" in texto:
        if texto not in memoria["preferencias"]:
            memoria["preferencias"].append(texto)
            hablar("Perfecto, lo guardaré")

    guardar_memoria()

# -------------------------------
# CONTEXTO
def contexto_memoria():
    partes = []

    if memoria["gustos"]:
        partes.append(memoria["gustos"][-1])
    if memoria["metas"]:
        partes.append(memoria["metas"][-1])
    if memoria["preferencias"]:
        partes.append(memoria["preferencias"][-1])

    return " | ".join(partes)

# -------------------------------
# IA
def hablar_con_ia(mensaje):
    try:
        contexto = contexto_memoria()

        prompt = f"""
Eres Jarvis, asistente inteligente.
Responde claro, útil y natural.
Usa esta info si sirve: {contexto}

Usuario: {mensaje}
Jarvis:
"""
        respuesta = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=30
        )

        data = respuesta.json()
        return data.get("response", "No tengo respuesta ahora")

    except:
        return "No pude responder en este momento"

# -------------------------------
# VOZ INPUT
recon = sr.Recognizer()
mic = sr.Microphone()

def escuchar():
    with mic as source:
        recon.adjust_for_ambient_noise(source)
        print("🎤 Escuchando...")
        audio = recon.listen(source)

    try:
        texto = recon.recognize_google(audio, language="es-MX")
        print("Tú (voz):", texto)
        return limpiar(texto)
    except:
        hablar("No entendí")
        return ""

# -------------------------------
# APPS
def abrir_app(comando):
    try:
        if "chrome" in comando:
            subprocess.Popen("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
            hablar("Abriendo Chrome")

        elif "spotify" in comando:
            subprocess.Popen("C:\\Users\\marti\\AppData\\Roaming\\Spotify\\Spotify.exe")
            hablar("Abriendo Spotify")

        elif "youtube" in comando:
            webbrowser.open("https://youtube.com")
            hablar("Abriendo YouTube")
    except:
        hablar("No pude abrir esa aplicación")

# -------------------------------
# CONTROL PC
def controlar_pc(comando):
    if "apagar" in comando:
        hablar("Apagando computadora")
        os.system("shutdown /s /t 1")

    elif "reiniciar" in comando:
        hablar("Reiniciando computadora")
        os.system("shutdown /r /t 1")

# -------------------------------
# INICIO
modo_voz = False

hablar(f"{saludo()} Valentin")
hablar("Soy Jarvis, tu asistente inteligente")

# -------------------------------
# LOOP
while True:

    if modo_voz:
        texto = escuchar()
    else:
        texto = input("Tú: ")

    texto = limpiar(texto)

    if not texto:
        continue

    print("Tú:", texto)

    # ACTIVAR VOZ
    if "jarvis" in texto:
        modo_voz = True
        hablar("Modo voz activado")
        continue

    # MODO TEXTO
    if "modo texto" in texto:
        modo_voz = False
        hablar("Modo texto activado")
        continue

    # SALIR
    if "adios" in texto:
        hablar("Hasta luego Valentin")
        break

    # APRENDER
    aprender(texto)

    # CONTROL PC
    if "apagar" in texto or "reiniciar" in texto:
        controlar_pc(texto)

    # APPS
    elif "abre" in texto:
        abrir_app(texto)

    # BUSCAR
    elif "busca" in texto:
        query = texto.replace("busca", "").strip()
        webbrowser.open("https://www.google.com/search?q=" + query.replace(" ", "+"))
        hablar("Buscando en Google")

    # IA
    else:
        respuesta = hablar_con_ia(texto)
        hablar(respuesta)