# -*- coding: utf-8 -*-
"""
TODO-EN-UNO: busca + auto-renderiza las paginas clave en una sola corrida.
Uso:  python responder.py "pregunta..."
Imprime el resumen y las rutas PNG listas para leer con vision.
"""
import sys, os, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
# Los PNG salen en ./_render dentro de esta misma carpeta (portatil).
# Para mandarlos a otro lado, exporta la variable de entorno CLAUDE_SCRATCH.
_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_render")
os.makedirs(_OUT, exist_ok=True)
os.environ.setdefault("CLAUDE_SCRATCH", _OUT)
from buscar import buscar, resumen
from render import render

q=" ".join(a for a in sys.argv[1:] if a!="--json")
r=buscar(q)
print(resumen(r))
print("\n=== PAGINAS RENDERIZADAS (leelas con vision) ===")
rendered=[]; seen=set()
def do(key, pg):
    if (key,pg) in seen: return
    seen.add((key,pg))
    try:
        for o in render(key, str(pg)): rendered.append(o); print(o)
    except Exception as e:
        print(f"  (no se pudo render {key} {pg}: {e})")

# 1) fuente de la respuesta del banco (captura con resaltado)
if r["banco_captura"]:
    do("vip", r["banco_captura"]["pagina"])
# 2) SIEMPRE la mejor pagina de material (ahi suele estar la respuesta/tabla)
if r["material"]:
    do(r["material"][0]["key"], r["material"][0]["pagina"])
# 3) una segunda pagina de material distinta si aporta (max 2 de material)
for m in r["material"][1:]:
    if len(seen) >= (3 if r["banco_captura"] else 2): break
    do(m["key"], m["pagina"])
if not rendered:
    print("  (ninguna requiere render; el texto del resumen basta)")
