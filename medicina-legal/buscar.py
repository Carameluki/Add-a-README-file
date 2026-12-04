# -*- coding: utf-8 -*-
"""
Buscador del curso completo Medicina Legal.
Uso:  python buscar.py "texto de la pregunta..."   [--json]

Ranking: BM25 (las palabras raras como "Tardieu" pesan mas que "lesion"),
con stemming liviano (asfixia/asfixias, cadaverico/cadaverica) y bonus por
frases de dos palabras seguidas. El banco se encuentra aunque pegues la
pregunta junto con sus alternativas.
"""
import sys, json, os, re, unicodedata, io, math
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
data = json.load(io.open(os.path.join(BASE, "indice.json"), encoding="utf-8"))
STOP = set("""de la el en los las un una unos unas y o a que se es del al por con para su sus
como mas no lo le les este esta estos estas ese esa eso son ser fue han hay muy sin sobre
entre cual cuales cuando donde porque pero tambien todo toda todos todas otro otra cada
segun desde hasta marque correcto correcta incorrecto incorrecta verdadero falso respecto
relacion siguiente siguientes afirmacion alternativa ninguna anteriores""".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def stem(t):
    if len(t) > 5 and t.endswith("es") and t[-3] in "nlrdzj":
        t = t[:-2]                      # lesiones -> lesion, paredes -> pared
    elif len(t) > 4 and t.endswith("s"):
        t = t[:-1]                      # asfixias -> asfixia
    if len(t) > 5 and t[-1] in "aoe":
        t = t[:-1]                      # cadaverica/cadaverico -> cadaveric
    return t


def toks(s):
    """tokens normalizados (sin stem) - se mantiene por compatibilidad"""
    return [t for t in norm(s).split() if len(t) > 2 and t not in STOP]


def stoks(s):
    return [stem(t) for t in toks(s)]


# ---------------------------------------------------------- indice BM25
_DOCS = []          # (Counter de stems, set de bigramas, largo)
_DF = Counter()
for p in data["material"]:
    st = stoks(p["norm"] + " " + norm(p.get("vision", "")))
    c = Counter(st)
    _DOCS.append((c, set(zip(st, st[1:])), len(st)))
    _DF.update(c.keys())
# paginas de "contenido"/indice de los manuales (muchos "......"): calzan con
# todo pero no traen la respuesta -> pesan menos
_TOC = [len(re.findall(r"\.{6,}", p["texto"])) >= 4 for p in data["material"]]
_N = len(_DOCS)
_AVG = (sum(d[2] for d in _DOCS) / _N) if _N else 1.0


def _idf(t):
    df = _DF.get(t, 0)
    return math.log(1 + (_N - df + 0.5) / (df + 0.5))


def _bm25(qset, qbig, doc, k1=1.4, b=0.6):
    c, bigs, ln = doc
    s, hit = 0.0, 0
    for t in qset:
        f = c.get(t, 0)
        if f:
            hit += 1
            s += _idf(t) * f * (k1 + 1) / (f + k1 * (1 - b + b * ln / _AVG))
    for bg in qbig:
        if bg in bigs:
            s += 0.5 * (_idf(bg[0]) + _idf(bg[1]))
    return s, hit


# ---------------------------------------------------------- banco
_BANCO = []
for b in data["banco"]:
    enun = set(stoks(b["enunciado"]))
    full = enun | set(stoks(" ".join(b["alternativas"])))
    _BANCO.append((enun, full, b))


def _wcov(part, whole):
    """cobertura ponderada por IDF: cuanto de 'whole' esta en 'part'"""
    den = sum(_idf(t) for t in whole)
    return (sum(_idf(t) for t in whole & part) / den) if den else 0.0


def _match_banco(qset):
    best = None
    for enun, full, b in _BANCO:
        if not enun:
            continue
        # a) la pregunta del usuario contiene el enunciado del banco
        #    (sirve aunque haya pegado tambien las alternativas)
        c1 = _wcov(qset, enun)
        # b) lo que escribio el usuario esta dentro del enunciado del banco
        #    (pregunta parafraseada/recortada). Solo con 4+ terminos, para que
        #    una consulta corta tipo "signo de X" no se pegue a una alternativa.
        c2 = _wcov(enun, qset) if len(qset) >= 4 else 0.0
        cov = max(c1, min(c2, 0.84))   # (b) sola nunca cuenta como EXACTA
        if best is None or cov > best[0]:
            best = (cov, b)
    return best


def buscar(q, topn=4):
    qtok = stoks(q)
    qset = set(qtok)
    qbig = set(zip(qtok, qtok[1:]))

    # 1) BANCO estructurado
    banco = None
    best = _match_banco(qset) if qset else None
    if best and best[0] >= 0.55:
        cov, b = best
        banco = {"cobertura": round(cov, 2), "pagina": b["pagina"], "n": b["n"],
                 "enunciado": b["enunciado"], "correcta": b["correcta"],
                 "alternativas": b["alternativas"], "exacta": cov >= 0.85}

    # 2) MATERIAL (todo el curso + bancos), BM25
    mm = []
    if qset:
        for i, p in enumerate(data["material"]):
            s, hit = _bm25(qset, qbig, _DOCS[i])
            if p.get("vision"):
                s *= 0.75      # descripcion por vision: que el texto del profe pese mas
            if p["tipo"] == "apuntes":
                s *= 0.85      # apuntes de companeros: que el material del profe vaya primero
            if _TOC[i]:
                s *= 0.4       # indice del manual: solo orienta
            if hit:
                mm.append((s, hit, p))
    mm.sort(key=lambda x: (-x[0], -x[1]))
    mat, vistos = [], set()
    # Las paginas del banco contienen TODAS las palabras de su pregunta y
    # tapan al material del profe; y al reves, como son largas, a veces quedan
    # debajo. Por eso van en cupos separados: hasta `topn` paginas del curso y
    # hasta 2 del banco (ninguna si ya hubo match EXACTO estructurado).
    cupo_curso = topn
    cupo_banco = 0 if (banco and banco["exacta"]) else 2
    for s, hit, p in mm:
        if cupo_curso <= 0 and cupo_banco <= 0:
            break
        es_banco = p["tipo"] == "banco"
        if (es_banco and cupo_banco <= 0) or (not es_banco and cupo_curso <= 0):
            continue
        firma = p["norm"][:400]
        if firma and firma in vistos:      # paginas duplicadas (VIP PACK repite)
            continue
        vistos.add(firma)
        if es_banco:
            cupo_banco -= 1
        else:
            cupo_curso -= 1
        if p.get("vision"):
            base = "[VISION] " + p["vision"]
        else:
            base = p["texto"] if len(p["texto"]) > 30 else p["ocr"]
        mat.append({"label": p["label"], "semana": p["semana"], "pagina": p["pagina"],
                    "key": p["key"], "tokens": hit, "cobertura": round(hit / len(qset), 2),
                    "score": round(s, 2),
                    "es_captura": p["es_captura"], "solo_imagen": p["solo_imagen"],
                    "necesita_render": p["solo_imagen"] or p["es_captura"],
                    "snippet": base[:260].replace("\n", " ")})

    # captura de banco como fuente de respuesta si no hubo match exacto
    banco_captura = None
    if not (banco and banco["exacta"]):
        for m in mat:
            if m["es_captura"] and m["cobertura"] >= 0.5:
                banco_captura = {"pagina": m["pagina"], "cobertura": m["cobertura"]}
                break
    return {"query": q, "banco": banco, "banco_captura": banco_captura, "material": mat}


def resumen(r):
    L = []
    if r["banco"]:
        b = r["banco"]; et = "EXACTA" if b["exacta"] else f"parcial({b['cobertura']}) - VERIFICA que sea la misma pregunta"
        L.append(f"[BANCO {et}] VIP PACK pag {b['pagina']} (P{b['n']})")
        L.append(f"  Enunciado: {b['enunciado']}")
        L.append(f"  >> CORRECTA: {b['correcta']}")
        L.append(f"  Alts: {' | '.join(b['alternativas'])}")
    if r["banco_captura"]:
        c = r["banco_captura"]
        L.append(f"[BANCO captura] VIP PACK pag {c['pagina']} (cob {c['cobertura']}) -> render 'vip {c['pagina']}' para leer resaltado")
    if not r["banco"] and not r["banco_captura"]:
        L.append("[BANCO] sin match")
    L.append("[MATERIAL DEL CURSO] top:")
    for m in r["material"]:
        flag = " (IMG->render)" if m["necesita_render"] else ""
        L.append(f"  · {m['label']}  pag {m['pagina']}  (key={m['key']}, tok {m['tokens']}, score {m['score']}){flag}")
        L.append(f"      {m['snippet'][:180]}")
    if not r["material"]:
        L.append("  (nada) -> reformula con sinonimos o terminos tecnicos")
    return "\n".join(L)


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "--json"]; q = " ".join(args); r = buscar(q)
    print(json.dumps(r, ensure_ascii=False, indent=2) if "--json" in sys.argv else resumen(r))
