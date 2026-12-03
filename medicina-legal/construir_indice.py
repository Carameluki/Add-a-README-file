# -*- coding: utf-8 -*-
"""
Construye indice.json del curso COMPLETO de Medicina Legal.
  - banco:    preguntas estructuradas del VIP PACK (correcta = resaltado amarillo)
  - material: TODAS las paginas de los 26 PDFs del curso + bancos (texto fitz + OCR)
Uso:  python construir_indice.py   (correr ocr_pass.py antes para el OCR)
"""
import json, os, re, unicodedata
try:
    import pymupdf as fitz      # pymupdf >= 1.24
except ImportError:
    import fitz
from fuentes import sources

BASE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(BASE, "indice.json")
OCR  = os.path.join(BASE, "ocr_cache.json")
OCR_CACHE = json.load(open(OCR, encoding="utf-8")) if os.path.exists(OCR) else {}
# Descripciones hechas leyendo con vision las paginas "ciegas" (fotos sin texto
# que el OCR no puede leer). Clave "key:pagina". Ver vision_cache.json.
VIS  = os.path.join(BASE, "vision_cache.json")
VISION = json.load(open(VIS, encoding="utf-8")) if os.path.exists(VIS) else {}

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

# ---------- BANCO VIP PACK (parser de resaltado amarillo) ----------
def yellow_rects(pg):
    out=[]
    for d in pg.get_drawings():
        f=d.get("fill")
        if f and len(f)==3 and f[0]>0.85 and f[1]>0.78 and f[2]<0.45:
            out.append(d["rect"])
    return out

def page_lines(pg):
    yr=yellow_rects(pg)
    def hot(b):
        b=fitz.Rect(b); return any(b.intersects(r) for r in yr)
    lines=[]
    for blk in pg.get_text("dict")["blocks"]:
        for ln in blk.get("lines",[]):
            spans=ln["spans"]; txt="".join(s["text"] for s in spans).strip()
            if not txt: continue
            x0=min(s["bbox"][0] for s in spans); y0=min(s["bbox"][1] for s in spans)
            lines.append((y0,x0,txt,any(hot(s["bbox"]) for s in spans)))
    lines.sort(); return lines

def build_bank(vip_path):
    doc=fitz.open(vip_path); preguntas=[]; cur=None
    for pno in range(len(doc)):
        for y0,x0,txt,yel in page_lines(doc[pno]):
            if re.match(r"^\d+\s*puntos", txt, re.I): continue
            m=re.match(r"^PREGUNTA\s+(\d+)", txt, re.I)
            if m:
                if cur: preguntas.append(cur)
                cur={"n":int(m.group(1)),"pagina":pno+1,"enunciado":"","alternativas":[],"correcta_partes":[]}
                continue
            if txt.startswith("PC2") and x0>150: continue
            if cur is None: continue
            if x0<130: cur["enunciado"]+=(" " if cur["enunciado"] else "")+txt
            else:
                cur["alternativas"].append(txt)
                if yel: cur["correcta_partes"].append(txt)
    if cur: preguntas.append(cur)
    out=[]
    for p in preguntas:
        correcta=" ".join(p["correcta_partes"]).strip(); enun=p["enunciado"].strip(); alts=p["alternativas"]
        if not (15<=len(enun)<=280): continue
        if not (2<=len(alts)<=6): continue
        if not (3<=len(correcta)<=180): continue
        if re.search(r"\b[a-d]\)\s", enun): continue
        if enun.count("?")>1 or re.search(r"\d\.-", enun): continue
        out.append({"n":p["n"],"pagina":p["pagina"],"enunciado":enun,
                    "alternativas":alts,"correcta":correcta,"norm":norm(enun)})
    clean_pages=set(b["pagina"] for b in out)
    return out, clean_pages

# ---------- MATERIAL (todas las paginas de todas las fuentes) ----------
def build_material(clean_bank_pages):
    mats=[]
    for s in sources():
        doc=fitz.open(s["path"])
        for pno in range(len(doc)):
            t=doc[pno].get_text("text").strip()
            o=OCR_CACHE.get(f'{s["key"]}:{pno+1}', "")
            v=VISION.get(f'{s["key"]}:{pno+1}', "")
            es_captura = (s["key"]=="vip") and (pno+1 not in clean_bank_pages)
            mats.append({"key":s["key"],"label":s["label"],"tipo":s["tipo"],
                         "semana":s["semana"],"pagina":pno+1,
                         "texto":t,"ocr":o,"vision":v,"solo_imagen":len(t)<80,
                         "es_captura":es_captura,"norm":norm(t+" "+o+" "+v)})
    return mats

def main():
    srcs=sources()
    vip=next(s for s in srcs if s["key"]=="vip")
    bank, clean_pages = build_bank(vip["path"])
    material = build_material(clean_pages)
    data={"banco":bank,"material":material,
          "meta":{"banco_preguntas":len(bank),
                  "material_paginas":len(material),
                  "fuentes":len(srcs),
                  "paginas_con_ocr":sum(1 for m in material if len(m["ocr"])>20),
                  "paginas_con_vision":sum(1 for m in material if m["vision"])}}
    json.dump(data, open(OUT,"w",encoding="utf-8"), ensure_ascii=False)
    print("indice.json creado"); print(json.dumps(data["meta"],ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
