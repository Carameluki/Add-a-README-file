# -*- coding: utf-8 -*-
"""
OCR de las paginas-imagen de TODAS las fuentes -> ocr_cache.json.
Cachea por (key,pagina); re-ejecutar solo procesa lo que falte.
Solo OCR-ea paginas con poco texto extraible o con imagenes (las que lo necesitan).
Uso:  python ocr_pass.py
"""
import os, io, json, time, sys
try:
    import pymupdf as fitz      # pymupdf >= 1.24
except ImportError:
    import fitz
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR
from fuentes import sources

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "ocr_cache.json")

def load_cache():
    return json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
def save_cache(c):
    tmp = CACHE + ".tmp"; json.dump(c, open(tmp,"w",encoding="utf-8"), ensure_ascii=False); os.replace(tmp, CACHE)

def needs_ocr(pg):
    return len(pg.get_text("text").strip()) < 80 or len(pg.get_images()) > 0

def main():
    ocr = RapidOCR(); cache = load_cache(); t0 = time.time(); done = 0
    for s in sources():
        doc = fitz.open(s["path"]); key = s["key"]
        for pno in range(len(doc)):
            ck = f"{key}:{pno+1}"
            if ck in cache: continue
            if not needs_ocr(doc[pno]):
                cache[ck] = ""; continue          # pagina de puro texto: no hace falta OCR
            pix = doc[pno].get_pixmap(dpi=170)
            im = np.array(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"))
            res, _ = ocr(im)
            cache[ck] = " ".join(r[1] for r in res) if res else ""
            done += 1
            if done % 10 == 0:
                save_cache(cache); print(f"[{key}] {pno+1}/{len(doc)} | OCR hechas:{done} | {time.time()-t0:.0f}s", flush=True)
        save_cache(cache); print(f"== {s['label'][:40]} COMPLETO ({len(doc)} pag) ==", flush=True)
    save_cache(cache); print(f"OCR TOTAL LISTO en {time.time()-t0:.0f}s. OCR nuevas:{done}, entradas:{len(cache)}", flush=True)

if __name__ == "__main__":
    main()
