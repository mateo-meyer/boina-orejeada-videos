"""Arma props/dia-del-mate-v1.json a partir de la transcripción whisper (palabras con tiempos)."""
import json, sys
tr = json.load(open(sys.argv[1])); out = sys.argv[2]
FIX = {"¿Sabes": "¿Sabés", "Maté?": "Mate?", "Borani,": "guaraní,", "Huacurari,": "Guacurarí,",
       "Andrésito.": "Andresito.", "misiones": "Misiones", "optó": "adoptó", "perreo.": "apellido.",
       "Defende": "Defendió", "se": "cebés", "desmate,": "mate,", "acuérdate": "acordate", "Andreacito.": "Andresito."}
CLAVE = {"30", "noviembre", "Mate?", "1778,", "Misiones", "Andresito.", "Artigas", "hijo", "increíble.", "último",
         "gobernador", "indígena", "yerba,", "yerba.", "preso.", "2015,", "Mate.", "mate,", "Mate,"}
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
w = palabras("IMG_5214"); T.append(dict(archivo="clips/mate-natural/IMG_5214.mp4", inicio=0.0, fin=4.4, cx=0.49, cy=0.42, base=1.08, zoom=1.02,
    punch=[{"t": 3.38, "z": 1.06}], frases=frases(w, [4, 8, 12]), salida="corte",
    rotulos=[{"texto": "30 de noviembre", "sobre": "RAÍCES", "desde": 0.0, "hasta": 3.3, "estilo": "gancho"}],
    sfx=[sfx("whoosh-suave", 4.25, 0.22)]))
# 2. Nacimiento (cortada en dos: se saca la pausa/trabada entre "guaraní" y "Andrés")
w = palabras("IMG_5218")
T.append(dict(archivo="clips/mate-natural/IMG_5218.mp4", inicio=0.0, fin=4.62, cx=0.52, cy=0.49, base=1.0, zoom=1.03,
    frases=frases(w[:10], [4, 7]), salida="corte",
    rotulos=[{"texto": "1778 · Misiones", "desde": 1.35, "hasta": 4.62, "estilo": "dato"}],
    sfx=[sfx("golpe-grave", 1.38, 0.55), sfx("tick", 1.35, 0.5)]))
T.append(dict(archivo="clips/mate-natural/IMG_5218.mp4", inicio=5.45, fin=8.38, cx=0.52, cy=0.49, base=1.08, zoom=1.1,
    punch=[{"t": 7.6, "z": 1.05}], frases=frases(w[10:], [2]), salida="corte"))
# 3. Artigas
w = palabras("IMG_5220_2"); T.append(dict(archivo="clips/mate-natural/IMG_5220_2.mp4", inicio=0.2, fin=3.0, cx=0.53, cy=0.41, base=1.03, zoom=1.06,
    frases=frases(w, [3, 6]), salida="corte",
    rotulos=[{"texto": "Andrés Guacurarí y Artigas", "desde": 0.45, "hasta": 3.0, "estilo": "dato"}],
    sfx=[sfx("tick", 0.45, 0.45)]))
# 4. Giro
w = palabras("IMG_5215"); T.append(dict(archivo="clips/mate-natural/IMG_5215.mp4", inicio=0.0, fin=2.2, cx=0.49, cy=0.45, base=1.0, zoom=1.02,
    punch=[{"t": 0.45, "z": 1.15}], frases=frases(w, []), salida="corte"))
# 5. Gobernador
w = palabras("IMG_5219"); T.append(dict(archivo="clips/mate-natural/IMG_5219.mp4", inicio=0.65, fin=5.9, cx=0.44, cy=0.42, base=1.12, zoom=1.0,
    frases=frases(w, [4, 7, 10]), salida="corte",
    sfx=[sfx("golpe-grave", 3.5, 0.5), sfx("whoosh-suave-2", 5.65, 0.22)]))
# 6. Prisión
# La grabación termina justo en "lo tomaron pre-": se usa hasta el último cuadro.
w = palabras("IMG_5220", {"toman": "tomaron", "en": "", "prisión.": "preso."})
w = [x for x in w if x["w"]]
w[-1]["a"], w[-1]["b"] = 3.68, 3.87
T.append(dict(archivo="clips/mate-natural/IMG_5220.mp4", inicio=0.25, fin=3.87, cx=0.61, cy=0.42, base=1.0, zoom=1.05,
    frases=frases(w, [3, 8]), salida="corte", sfx=[]))
# 7. La ley y el mate en alto
w = palabras("IMG_5221"); T.append(dict(archivo="clips/mate-natural/IMG_5221.mp4", inicio=0.85, fin=7.05, cx=0.52, cy=0.44, base=1.0, zoom=1.04,
    foco=[{"t": 5.15, "x": 0.52, "y": 0.44, "z": 1.0}, {"t": 5.65, "x": 0.69, "y": 0.56, "z": 1.45},
          {"t": 6.35, "x": 0.69, "y": 0.56, "z": 1.45}, {"t": 7.05, "x": 0.55, "y": 0.5, "z": 1.15}],
    frases=frases(w, [4, 8, 13]), salida="corte",
    rotulos=[{"texto": "Ley nacional · 2015", "desde": 1.9, "hasta": 4.6, "estilo": "dato"}],
    sfx=[sfx("tick", 1.95, 0.45), sfx("swish-mate", 5.2, 0.5)]))
# 8. Cierre hablado
w = palabras("IMG_5216"); T.append(dict(archivo="clips/mate-natural/IMG_5216.mp4", inicio=0.0, fin=3.15, cx=0.5, cy=0.45, base=1.0, zoom=1.05,
    frases=frases(w, [3, 6]), salida="fundido"))
P = {"tomas": T, "cierreTitulo": "¡Feliz Día del Mate!", "cierreBajada": "RAÍCES · Boina Orejeada",
     "cierreSfx": "sfx/mate/cola-cierre.wav", "duracionCierre": 2.4}
json.dump(P, open(out, "w"), ensure_ascii=False, indent=1)
for t in T: print(t["archivo"].split("/")[-1], [" ".join(p["w"] for p in ph) for ph in t["frases"]])
