"""Arma props/dia-del-mate-v1.json a partir de la transcripción whisper (palabras con tiempos)."""
import json, sys
tr = json.load(open(sys.argv[1])); out = sys.argv[2]
FIX = {"¿Sabes": "¿Sabés", "Maté?": "Mate?", "Borani,": "guaraní,", "Huacurari,": "Guacurarí,",
       "Andrésito.": "Andresito.", "misiones": "Misiones", "optó": "adoptó", "perreo.": "apellido.",
       "Defende": "Defendió", "se": "cebés", "desmate,": "mate,", "acuérdate": "acordate", "Andreacito.": "Andresito."}
CLAVE = {"30", "noviembre", "Mate?", "1778,", "Misiones", "Andresito.", "Artigas", "hijo", "increíble.", "último",
         "gobernador", "indígena", "yerba,", "yerba.", "2015,", "Mate.", "mate,", "Mate,"}
def palabras(n, extra_fix=None):
    ws = []
    for a, b, w in tr[n]["words"]:
        w = w.strip(); w = (extra_fix or {}).get(w, FIX.get(w, w))
        ws.append({"w": w, "a": a, "b": max(b, a + 0.12)})
    return ws
def frases(ws, cortes):
    """cortes: índices donde empieza cada frase nueva."""
    res, ini = [], 0
    for c in cortes + [len(ws)]:
        ph = ws[ini:c]
        for p in ph:
            if p["w"] in CLAVE: p["clave"] = True
        res.append(ph); ini = c
    return res
def sfx(a, t, v): return {"a": f"sfx/mate/{a}.wav", "t": t, "v": v}

T = []
# 1. Gancho
w = palabras("IMG_5214"); T.append(dict(archivo="clips/mate-natural/IMG_5214.mp4", inicio=0.0, fin=4.5, cx=0.49, cy=0.42, base=1.08, zoom=1.02,
    punch=[{"t": 3.38, "z": 1.06}], frases=frases(w, [4, 8, 12]), salida="corte",
    rotulos=[{"texto": "30 de noviembre", "sobre": "RAÍCES", "desde": 0.0, "hasta": 3.3, "estilo": "gancho"}],
    sfx=[sfx("whoosh-suave", 0.0, 0.22), sfx("whoosh-suave", 4.2, 0.22)]))
# 2. Nacimiento (cortada en dos: se saca la pausa/trabada entre "guaraní" y "Andrés")
w = palabras("IMG_5218")
T.append(dict(archivo="clips/mate-natural/IMG_5218.mp4", inicio=0.0, fin=4.56, cx=0.48, cy=0.4, base=1.0, zoom=1.03,
    frases=frases(w[:10], [4, 7]), salida="corte",
    rotulos=[{"texto": "1778 · Misiones", "desde": 1.35, "hasta": 4.56, "estilo": "dato"}],
    sfx=[sfx("golpe-grave", 1.38, 0.55), sfx("tick", 1.35, 0.5)]))
T.append(dict(archivo="clips/mate-natural/IMG_5218.mp4", inicio=5.57, fin=8.48, cx=0.48, cy=0.4, base=1.08, zoom=1.1,
    punch=[{"t": 7.6, "z": 1.05}], frases=frases(w[10:], [2]), salida="corte"))
# 3. Artigas
w = palabras("IMG_5220_2"); T.append(dict(archivo="clips/mate-natural/IMG_5220_2.mp4", inicio=0.35, fin=3.0, cx=0.53, cy=0.41, base=1.03, zoom=1.06,
    frases=frases(w, [3, 6]), salida="corte",
    rotulos=[{"texto": "Andrés Guacurarí y Artigas", "desde": 0.45, "hasta": 3.0, "estilo": "dato"}],
    sfx=[sfx("tick", 0.45, 0.45)]))
# 4. Giro
w = palabras("IMG_5215"); T.append(dict(archivo="clips/mate-natural/IMG_5215.mp4", inicio=0.0, fin=2.25, cx=0.49, cy=0.45, base=1.0, zoom=1.02,
    punch=[{"t": 0.45, "z": 1.15}], frases=frases(w, []), salida="corte"))
# 5. Gobernador
w = palabras("IMG_5219"); T.append(dict(archivo="clips/mate-natural/IMG_5219.mp4", inicio=0.8, fin=5.95, cx=0.44, cy=0.42, base=1.12, zoom=1.0,
    frases=frases(w, [4, 7, 10]), salida="corte",
    sfx=[sfx("golpe-grave", 3.5, 0.5), sfx("whoosh-suave-2", 5.6, 0.22)]))
# 6. Prisión
# La grabación se corta en "lo tomaron pre-": la toma termina en "la tierra de la yerba".
w = palabras("IMG_5220")[:8]
w[-1]["w"] = "yerba."
T.append(dict(archivo="clips/mate-natural/IMG_5220.mp4", inicio=0.4, fin=3.18, cx=0.61, cy=0.42, base=1.0, zoom=1.05,
    frases=frases(w, [3]), salida="fundido",
    sfx=[sfx("whoosh-grave", 2.85, 0.22)]))
# 7. La ley y el mate en alto
w = palabras("IMG_5221"); T.append(dict(archivo="clips/mate-natural/IMG_5221.mp4", inicio=0.95, fin=7.2, cx=0.52, cy=0.44, base=1.0, zoom=1.04,
    foco=[{"t": 5.15, "x": 0.52, "y": 0.44, "z": 1.0}, {"t": 5.65, "x": 0.69, "y": 0.56, "z": 1.45},
          {"t": 6.35, "x": 0.69, "y": 0.56, "z": 1.45}, {"t": 7.2, "x": 0.55, "y": 0.5, "z": 1.15}],
    frases=frases(w, [4, 8, 13]), salida="fundido",
    rotulos=[{"texto": "Ley nacional · 2015", "desde": 1.9, "hasta": 4.6, "estilo": "dato"}],
    sfx=[sfx("tick", 1.95, 0.45), sfx("swish-mate", 5.2, 0.5), sfx("whoosh-suave-2", 6.95, 0.22)]))
# 8. Cierre hablado
w = palabras("IMG_5216"); T.append(dict(archivo="clips/mate-natural/IMG_5216.mp4", inicio=0.0, fin=3.34, cx=0.5, cy=0.45, base=1.0, zoom=1.05,
    frases=frases(w, [3, 6]), salida="fundido"))
P = {"tomas": T, "cierreTitulo": "¡Feliz Día del Mate!", "cierreBajada": "RAÍCES · Boina Orejeada",
     "cierreSfx": "sfx/mate/cola-cierre.wav", "duracionCierre": 2.4}
json.dump(P, open(out, "w"), ensure_ascii=False, indent=1)
for t in T: print(t["archivo"].split("/")[-1], [" ".join(p["w"] for p in ph) for ph in t["frases"]])
