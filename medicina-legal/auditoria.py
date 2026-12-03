# -*- coding: utf-8 -*-
"""
AUDITORIA DEL CEREBRO DE MEDICINA LEGAL
=======================================
Corre esto ANTES de confiar en el sistema, y otra vez cada vez que agregues PDFs.

Uso:   python auditoria.py

Revisa: dependencias, que los 28 PDFs esten y abran, que el indice cuadre con
los PDFs, la salud del banco, la cobertura de OCR (las paginas CIEGAS), una
busqueda de prueba y un render de prueba.

Escribe AUDITORIA_REPORTE.txt -> pega ese archivo entero en Claude.
"""
import sys, os, io, json, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
LOG = []
FALLAS, AVISOS = [], []


def p(s=""):
    print(s, flush=True)
    LOG.append(s)


def titulo(s):
    p("")
    p("=" * 68)
    p(s)
    p("=" * 68)


def ok(s):
    p("  [OK]    " + s)


def fail(s):
    p("  [FALLA] " + s)
    FALLAS.append(s)


def warn(s):
    p("  [AVISO] " + s)
    AVISOS.append(s)


t0 = time.time()
p("AUDITORIA DEL CEREBRO DE MEDICINA LEGAL")
p("Carpeta: " + BASE)

# ---------------------------------------------------------------- 1) ENTORNO
titulo("1) ENTORNO Y DEPENDENCIAS")
v = sys.version_info
if v >= (3, 9):
    ok("Python {}.{}.{}".format(v.major, v.minor, v.micro))
else:
    fail("Python {}.{} es muy viejo. Necesitas 3.9+ (recomendado 3.11).".format(v.major, v.minor))

fitz = None
DEPS = [("pymupdf", "pymupdf", True), ("PIL", "pillow", False),
        ("numpy", "numpy", False), ("rapidocr_onnxruntime", "rapidocr-onnxruntime", False)]
for mod, pip_name, critico in DEPS:
    try:
        m = __import__(mod)
        if mod == "pymupdf":
            fitz = m
        ok(pip_name + " instalado")
    except Exception as e:
        if critico:
            fail("falta {} -> pip install {}   ({})".format(pip_name, pip_name, e))
        elif mod == "rapidocr_onnxruntime":
            warn("falta rapidocr-onnxruntime (solo hace falta si vas a AGREGAR PDFs y re-OCR-ear)")
        else:
            warn("falta {} -> pip install {}".format(pip_name, pip_name))

if fitz is None:
    p("")
    p("Sin pymupdf no se puede auditar nada mas. Instala y vuelve a correr.")
    io.open(os.path.join(BASE, "AUDITORIA_REPORTE.txt"), "w", encoding="utf-8").write("\n".join(LOG))
    sys.exit(1)

# ---------------------------------------------------------------- 2) ARCHIVOS
titulo("2) ARCHIVOS DEL CEREBRO")
SRC = []
try:
    from fuentes import sources
    SRC = sources()
    ok("fuentes.py carga bien: {} fuentes registradas".format(len(SRC)))
except Exception as e:
    fail("fuentes.py no carga: {}".format(e))

data = None
for f, desc in [("indice.json", "indice del curso"), ("ocr_cache.json", "cache de OCR")]:
    ruta = os.path.join(BASE, f)
    if not os.path.exists(ruta):
        fail("NO existe {} ({}). Sin el, esto no responde nada.".format(f, desc))
        continue
    mb = os.path.getsize(ruta) / 1e6
    ok("{} presente ({:.1f} MB)".format(f, mb))
    if f == "indice.json":
        try:
            data = json.load(io.open(ruta, encoding="utf-8"))
            ok("indice.json parsea. meta = {}".format(data.get("meta")))
        except Exception as e:
            fail("indice.json esta corrupto: {}".format(e))

# ---------------------------------------------------------------- 3) PDFs
titulo("3) LOS PDFs (estan todos? abren?)")
paginas_reales = {}
faltantes = []
for s in SRC:
    if not os.path.exists(s["path"]):
        fail("FALTA el PDF: {}  ({})".format(os.path.basename(s["path"]), s["label"]))
        faltantes.append(s["label"])
        continue
    try:
        d = fitz.open(s["path"])
        paginas_reales[s["key"]] = len(d)
        d.close()
    except Exception as e:
        fail("NO abre: {} -> {}".format(os.path.basename(s["path"]), e))
if SRC and not faltantes and len(paginas_reales) == len(SRC):
    ok("los {} PDFs estan y abren ({} paginas en total)".format(len(SRC), sum(paginas_reales.values())))

# ------------------------------------------------------- 4) INDICE vs PDFs
titulo("4) EL INDICE CUADRA CON LOS PDFs?")
if data:
    idx = {}
    for m in data["material"]:
        idx[m["key"]] = max(idx.get(m["key"], 0), m["pagina"])
    desfase = 0
    for k, n in paginas_reales.items():
        if k not in idx:
            fail("la fuente '{}' NO esta indexada -> corre: python ocr_pass.py y luego python construir_indice.py".format(k))
            desfase += 1
        elif idx[k] != n:
            fail("'{}': el PDF tiene {} paginas pero el indice tiene {} -> el indice esta viejo, reconstruyelo".format(k, n, idx[k]))
            desfase += 1
    sobran = set(idx) - set(paginas_reales)
    for k in sobran:
        warn("el indice tiene la fuente '{}' pero el PDF ya no esta en ./pdfs".format(k))
    if not desfase and not sobran:
        ok("indice sincronizado: {} fuentes, {} paginas".format(len(idx), len(data["material"])))
else:
    fail("sin indice.json no se puede comparar")

# ---------------------------------------------------------------- 5) BANCO
titulo("5) SALUD DEL BANCO DE PREGUNTAS")
if data:
    banco = data["banco"]
    if len(banco) == 0:
        fail("el banco salio VACIO: el parser del resaltado amarillo no encontro nada")
    else:
        ok("{} preguntas parseadas del VIP PACK".format(len(banco)))
        sin_correcta = [b["n"] for b in banco if not b.get("correcta", "").strip()]
        if sin_correcta:
            warn("{} preguntas sin alternativa marcada en amarillo: {}".format(len(sin_correcta), sin_correcta[:15]))
        else:
            ok("todas las preguntas tienen su correcta marcada")
        pocas = [b["n"] for b in banco if len(b.get("alternativas", [])) < 2]
        if pocas:
            warn("preguntas con menos de 2 alternativas (parseo dudoso): {}".format(pocas[:15]))

# ----------------------------------------------------- 6) PAGINAS CIEGAS
titulo("6) PAGINAS CIEGAS  <-- ESTE ES EL PUNTO DEBIL, LEELO")
p("  Una pagina 'ciega' no tiene texto extraible NI OCR: para el buscador esa")
p("  pagina no existe. Suelen ser escaneos viejos, fotos de libro, o")
p("  diapositivas que son una sola imagen.")
p("")
ciegas_por_fuente, ciegas_detalle = {}, {}
con_vision = 0
if data:
    for m in data["material"]:
        if m.get("vision"):
            con_vision += 1
            continue
        if m["solo_imagen"] and len(m.get("ocr", "")) < 20:
            ciegas_por_fuente[m["label"]] = ciegas_por_fuente.get(m["label"], 0) + 1
            ciegas_detalle.setdefault(m["label"], []).append(m["pagina"])
    total_ciegas = sum(ciegas_por_fuente.values())
    total_pag = len(data["material"])
    pct = (100.0 * total_ciegas / total_pag) if total_pag else 0.0
    p("  Rescatadas con vision (vision_cache.json): {} paginas".format(con_vision))
    p("  CIEGAS: {} de {} paginas ({:.1f}%)".format(total_ciegas, total_pag, pct))
    p("")
    for label, n in sorted(ciegas_por_fuente.items(), key=lambda x: -x[1]):
        pags = sorted(ciegas_detalle[label])
        muestra = ", ".join(str(x) for x in pags[:25]) + (" ..." if len(pags) > 25 else "")
        p("    {:4d} pag  |  {}".format(n, label))
        p("              paginas: " + muestra)
    p("")
    if pct > 12:
        warn("{:.1f}% del curso esta ciego. Ver 'QUE HACER' al final.".format(pct))
    elif total_ciegas:
        ok("cobertura buena ({:.1f}% del curso es buscable)".format(100 - pct))
    else:
        ok("cero paginas ciegas")

# ------------------------------------------------------- 7) BUSQUEDA REAL
titulo("7) PRUEBA DE BUSQUEDA (3 consultas reales + todo el banco)")
PRUEBAS = [
    "signos de asfixia mecanica por ahorcamiento surco",
    "data de la muerte livideces rigidez cadaverica",
    "lesiones por proyectil de arma de fuego tatuaje ahumamiento",
]
try:
    from buscar import buscar
    for q in PRUEBAS:
        r = buscar(q)
        n = len(r["material"])
        if n == 0:
            fail('"{}..." -> el buscador no devolvio NADA'.format(q[:45]))
        else:
            top = r["material"][0]
            ok('"{}..." -> {} hits | top: {} pag {}'.format(q[:45], n, top["label"], top["pagina"]))
    # el caso real de examen: pegan la pregunta CON sus alternativas
    if data and data["banco"]:
        malos = []
        for b in data["banco"]:
            q = "Pregunta {} (1 punto). {} a) {}".format(b["n"], b["enunciado"], " b) ".join(b["alternativas"]))
            rb = buscar(q)["banco"]
            if not (rb and rb["n"] == b["n"] and rb["exacta"]):
                malos.append(b["n"])
        if malos:
            fail("banco: {} preguntas pegadas con alternativas NO se encuentran: {}".format(len(malos), malos[:15]))
        else:
            ok("banco: las {} preguntas se encuentran EXACTAS aunque se peguen con sus alternativas".format(len(data["banco"])))
except Exception as e:
    fail("buscar.py revento: {}".format(e))

# --------------------------------------------------------- 8) RENDER REAL
titulo("8) PRUEBA DE RENDER (Claude tiene que poder VER la pagina)")
try:
    from render import render
    key = SRC[0]["key"] if SRC else "vip"
    outs = render(key, "1")
    if outs and os.path.exists(outs[0]) and os.path.getsize(outs[0]) > 5000:
        ok("render funciona -> {} ({:.0f} KB)".format(outs[0], os.path.getsize(outs[0]) / 1000.0))
    else:
        fail("el render no genero un PNG usable")
except Exception as e:
    fail("render.py revento: {}".format(e))

# ------------------------------------------------------------ VEREDICTO
titulo("VEREDICTO")
p("  Fallas: {}   |   Avisos: {}   |   {:.1f}s".format(len(FALLAS), len(AVISOS), time.time() - t0))
p("")
if FALLAS:
    p("  >>> NO CONFIES EN EL SISTEMA TODAVIA. Arregla esto:")
    for f in FALLAS:
        p("      - " + f)
else:
    p("  >>> EL CEREBRO ESTA SANO. Ya puedes usar la skill.")
if AVISOS:
    p("")
    p("  Avisos (no bloquean, pero afectan la calidad de las respuestas):")
    for a in AVISOS:
        p("      - " + a)

titulo("QUE HACER CON LAS PAGINAS CIEGAS")
p("  El buscador NO ve esas paginas. Si tu pregunta cae justo ahi, el sistema")
p("  te va a decir 'no encontre' o te va a mandar a una pagina vecina. Claude")
p("  tampoco las adivina: son escaneos viejos del profe.")
p("")
p("  La solucion es simple y es la recomendada:")
p("")
p("    1) Abre una conversacion de Claude.")
p("    2) SUBE TU MISMO el PDF de la fuente que salio con mas paginas ciegas")
p("       (arrastralo al chat; esta en la carpeta ./pdfs de este repo).")
p("    3) Dile: 'usa este PDF como fuente ademas de lo que te da la skill'.")
p("")
p("  Claude SI lee la imagen cuando le subes el PDF directo. La skill te ubica")
p("  la pagina; el PDF subido le deja LEERLA. Los dos juntos no fallan.")
p("")
p("  Si prefieres arreglarlo de raiz (tarda, pero queda para siempre):")
p("       pip install rapidocr-onnxruntime")
p("       python ocr_pass.py")
p("       python construir_indice.py")
p("       python auditoria.py        (para confirmar que bajaron las ciegas)")

ruta_rep = os.path.join(BASE, "AUDITORIA_REPORTE.txt")
io.open(ruta_rep, "w", encoding="utf-8").write("\n".join(LOG))
p("")
p("Reporte guardado en: " + ruta_rep)
p("Pega ese archivo completo en Claude y dile: audita esto y dime si puedo confiar.")

sys.exit(1 if FALLAS else 0)
