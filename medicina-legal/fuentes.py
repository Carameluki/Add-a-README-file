# -*- coding: utf-8 -*-
"""Registro de fuentes PORTABLE (rutas relativas a ./pdfs)."""
import glob, os, re
BASE = os.path.dirname(os.path.abspath(__file__))
PDFS = os.path.join(BASE, "pdfs")
def slug(s):
    s = re.sub(r"[^A-Za-z0-9]+","_",s).strip("_").lower(); return s[:40]
def sources():
    out=[]
    for f in sorted(glob.glob(os.path.join(PDFS,"*.pdf"))):
        name=os.path.basename(f)
        if name in ("MED LEGAL VIP PACK.pdf","PC1 OSOKING.pdf"): continue
        stem=os.path.splitext(name)[0]
        if stem.startswith("Apuntes"):
            # resumenes hechos por companeros: utiles, pero NO son material del profe
            label="Apuntes de companeros - "+stem.replace("Apuntes__","").replace("_"," ")+" [apuntes, no es del profe]"
            out.append({"key":slug(stem),"path":f,"label":label,"tipo":"apuntes","semana":0,"recurso":False})
            continue
        m=re.match(r"Semana(\d+)",stem); sem=int(m.group(1)) if m else 0
        rec="Recursos" in stem
        label=re.sub(r"^Semana\d+_?","",stem).replace("__"," ").replace("_"," ").strip()
        label=f"Sem{sem:02d} - {label}"+(" [manual/recurso]" if rec else "")
        out.append({"key":slug(stem),"path":f,"label":label,"tipo":"curso","semana":sem,"recurso":rec})
    out.append({"key":"vip","path":os.path.join(PDFS,"MED LEGAL VIP PACK.pdf"),"label":"BANCO VIP PACK (PC2)","tipo":"banco","semana":0,"recurso":False})
    out.append({"key":"pc1","path":os.path.join(PDFS,"PC1 OSOKING.pdf"),"label":"PC1 OSOKING (notas V/F)","tipo":"banco","semana":0,"recurso":False})
    return out
if __name__=="__main__":
    for s in sources(): print(s["key"],"|",s["label"])
