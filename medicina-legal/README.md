# 🩺 MEDICINA LEGAL — el cerebro completo del curso

Todo el curso de Medicina Legal (Ciclo 9, UPC) **indexado, con OCR y listo para que Claude lo use**.
Pegas una pregunta de examen y en menos de 30 segundos te dice si está en el banco, cuál es la correcta, en qué semana y página del PPT del profe está, qué dice textual, y el razonamiento de por qué.

**34 fuentes · 1106 páginas · 54 preguntas de banco con la correcta ya detectada · 875 páginas con OCR · 133 páginas leídas con visión → 0 páginas ciegas.** (Se agregaron el PPT de Lesiones por PAF Sem07 (47 diapositivas-imagen, transcritas completas con visión), Psiquiatría Forense Sem14, el PPT de Pediatría Forense Sem12 y 3 PDFs de apuntes de compañeros Sem09–12, que salen marcados `[apuntes, no es del profe]`.)

---

## 📣 MENSAJE DE EDWIN — LÉELO ANTES DE USAR ESTO

> Hermano, hermana: esto te lo dejo funcionando, pero te lo dejo también **con la verdad por delante**, porque prefiero que sepas dónde falla a que confíes ciego y te agarre en el examen.
>
> **Claude no es Dios leyendo imágenes.** El material del profe tiene diapositivas que son escaneos viejos, fotos de libro, cosas fotocopiadas mil veces. Esas páginas no tienen texto adentro — son un puro dibujo. El OCR agarra la mayoría, pero **no agarra todo**. En este paquete quedaron **67 páginas ciegas de 915** (el 7.3%): el buscador simplemente no las ve. La mayoría están en la necropsia de la Semana 5 (47 páginas) y en la ficha de trabajo de la Semana 6 (13).
>
> ¿Qué significa eso en la práctica? Que si tu pregunta cae justo en una de esas páginas, el sistema te va a decir "no encontré" o te va a mandar a la página de al lado. **No es que la respuesta no exista: es que la máquina no la puede leer.**
>
> Por eso te pido dos cosas, y son dos nomás:
>
> **1. Corre la auditoría antes de confiar.**
> ```bash
> python auditoria.py
> ```
> Te dice en 3 segundos si todo está sano en TU computadora, y te imprime la lista exacta de las páginas ciegas. Genera un archivo `AUDITORIA_REPORTE.txt` — **pégaselo entero a Claude** y dile "audita esto y dime si puedo confiar". No te saltes este paso. Lo que a mí me corrió bien puede correrte mal a ti: otro Python, otra versión de la librería, un PDF que se bajó a medias.
>
> **2. Súbele tú mismo los PDFs a Claude.**
> Están todos en la carpeta `pdfs/` de este repo. Cuando estés estudiando un tema pesado en imágenes (necropsia, lesionología, asfixias, arma de fuego), **arrastra ese PDF al chat de Claude** y dile "usa este PDF además de lo que te da la skill". Claude SÍ lee la imagen cuando le subes el PDF directo. La skill te ubica la página exacta; el PDF subido le deja LEERLA. Los dos juntos no fallan.
>
> Eso es todo. El sistema es bueno, pero es una herramienta, no un oráculo. **Si algo te suena raro, ve al PDF.** El profe manda, no el JSON.
>
> Suerte, y que les vaya bien en el examen. 🤝
>
> — **Edwin**

> **Actualización:** las 67 páginas ciegas que menciona Edwin ya no lo están para el buscador: Claude las leyó con visión y su descripción quedó en `vision_cache.json` (fotos de la necropsia paso a paso, las imágenes de la ficha de lesiones, las láminas de ahorcamiento/estrangulación/hongo de espuma). Aparecen en los resultados marcadas `[VISION]`. Ojo: es una descripción para **ubicar** la página, no texto del profe — para afirmar algo hay que mirar la foto (el sistema la renderiza). El consejo de Edwin de subir el PDF sigue valiendo.

---

## ⚙️ Instalación (una sola vez, 5 minutos)

**1. Instala Python 3.11+** desde [python.org](https://www.python.org/downloads/) (en Windows marca la casilla *"Add Python to PATH"*).

**2. Clona o descarga este repo** (botón verde `Code` → `Download ZIP` si no usas git).

**3. Abre una terminal en la carpeta e instala lo que hace falta:**

```bash
pip install -r requirements.txt
```

**4. Corre la auditoría** (obligatorio, es el paso que pide Edwin):

```bash
python auditoria.py
```

Si el veredicto dice `EL CEREBRO ESTA SANO`, ya estás. Si dice `NO CONFIES TODAVIA`, te lista exactamente qué arreglar.

---

## 🚀 Cómo se usa

### Con Claude (la forma buena)

Abre **Claude Code** dentro de esta carpeta. La skill `medlegal` ya viene incluida en `.claude/skills/` y se activa sola. Escribe:

```
/medlegal
```

y pégale tu pregunta. O simplemente pega la pregunta y dile "modo medlegal".

Claude te responde siempre en 3 partes:

- **🔴 BANCO** — si la pregunta está en el banco y cuál es la correcta (la detecta por el resaltado amarillo).
- **📖 MATERIAL** — semana, PPT y página exacta del curso, citando textual lo que dice el profe.
- **🧠 VEREDICTO** — su propio razonamiento, descartando alternativa por alternativa, y una 🚩 si el banco y el material se contradicen.

> Si prefieres tener la skill disponible desde cualquier carpeta, copia `.claude/skills/medlegal/` a tu `~/.claude/skills/` y **edita la línea `RUTA_DEL_CEREBRO`** dentro del `SKILL.md` con la ruta donde clonaste esto.

### A mano, sin Claude

```bash
python responder.py "signos de asfixia por ahorcamiento surco"
```

Busca y además te renderiza las páginas clave como PNG en `_render/` para que las leas.

Otros comandos:

| Comando | Qué hace |
|---|---|
| `python auditoria.py` | Revisa que todo funcione. **Correr primero.** |
| `python responder.py "pregunta"` | Busca + renderiza las páginas clave. El comando del día a día. |
| `python buscar.py "pregunta"` | Solo la búsqueda, sin imágenes. Pega la pregunta **con sus alternativas**: el banco la encuentra igual. |
| `python render.py <key> <pág>` | Renderiza una página suelta a PNG. Ej: `python render.py vip 12` |
| `python fuentes.py` | Lista las 34 fuentes con su `key`. |

---

## 📁 Qué hay adentro

```
pdfs/                    los 34 PDFs: 29 del curso + 3 apuntes de compañeros por semana + banco VIP PACK + PC1
indice.json              el cerebro: 915 páginas indexadas (texto + OCR) + banco parseado
ocr_cache.json           el OCR cacheado, para no repetirlo
vision_cache.json        descripciones por visión de las páginas-foto sin texto
auditoria.py             ⭐ el chequeo de salud. Correr antes de confiar.
responder.py             busca + renderiza en una sola corrida
buscar.py                el buscador
render.py                PDF → PNG para que Claude lo vea
fuentes.py               registro de las 28 fuentes
ocr_pass.py              re-OCR (solo si agregas PDFs)
construir_indice.py      reconstruye indice.json (solo si agregas PDFs)
.claude/skills/medlegal/ la skill de Claude
```

## ➕ Si le agregas material

Tira tus PDFs nuevos en `pdfs/` y corre, en este orden:

```bash
python ocr_pass.py
python construir_indice.py
python auditoria.py
```

El OCR se cachea, así que solo procesa lo nuevo. Si la auditoría reporta páginas ciegas nuevas, pídele a Claude que las renderice, las lea y agregue su descripción a `vision_cache.json` (clave `key:pagina`), y vuelve a correr `construir_indice.py`. La auditoría al final te confirma que el índice quedó sincronizado y te dice cuántas páginas ciegas quedaron.

---

*Material de estudio del curso de Medicina Legal, Ciclo 9 UPC. Los PDFs son del docente y de las fuentes oficiales (Instituto de Medicina Legal / MINSA); se comparten entre compañeros con fines de estudio y los derechos son de sus autores.*
