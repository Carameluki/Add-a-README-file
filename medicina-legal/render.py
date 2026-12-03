# -*- coding: utf-8 -*-
"""
Renderiza una pagina de cualquier fuente a PNG para leerla con vision.
Uso:  python render.py <key> <pagina>      ej: python render.py vip 2
      python render.py <key> 12-14         (rango)
Las keys salen de buscar.py (campo key=...). 'python fuentes.py' lista todas.
"""
import sys, os
try:
    import pymupdf as fitz      # pymupdf >= 1.24
except ImportError:
    import fitz
from fuentes import sources
BASE=os.path.dirname(os.path.abspath(__file__))
SCRATCH=os.environ.get("CLAUDE_SCRATCH", os.path.join(BASE,"_render"))
os.makedirs(SCRATCH, exist_ok=True)
SRC={s["key"]:s["path"] for s in sources()}

def render(key, spec, dpi=150):
    doc=fitz.open(SRC[key])
    pages=range(int(spec.split("-")[0]), int(spec.split("-")[1])+1) if "-" in spec else [int(spec)]
    outs=[]
    for pn in pages:
        pix=doc[pn-1].get_pixmap(dpi=dpi)
        out=os.path.join(SCRATCH, f"{key}_p{pn}.png"); pix.save(out); outs.append(out)
    return outs

if __name__=="__main__":
    key=sys.argv[1]; spec=sys.argv[2]
    if key not in SRC:
        print("keys validas:", ", ".join(SRC)); sys.exit(1)
    for o in render(key, spec): print(o)
