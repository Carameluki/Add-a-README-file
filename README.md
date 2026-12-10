# 🩺 Medicina Legal + guías de estudio

Material de estudio con el **copiloto de Medicina Legal** (skill `medlegal` para Claude) integrado.

## Qué hay

| Ruta | Qué es |
|---|---|
| `.claude/skills/medlegal/` | La skill. Se activa sola al abrir este repo con Claude Code (web, app o terminal). |
| `medicina-legal/` | El "cerebro": 30 PDFs del curso (Ciclo 9 UPC) + 3 de apuntes de compañeros (Sem09–12), índice con OCR + visión, buscador y auditoría. Ver su [README](medicina-legal/README.md). |
| `edades-laxantes.png` | Tabla de laxantes por edad (guía de estreñimiento pediátrico). |
| `herniaciones.png` | Diagrama de herniaciones cerebrales (guía de alteración de conciencia). |

## Cómo se usa

Abre una sesión de Claude Code con este repo y escribe:

```
/medlegal
```

o pega directamente una pregunta de examen **con sus alternativas**. Claude responde en 3 partes:

- **🔴 BANCO**: si está en el banco VIP PACK y cuál es la correcta.
- **📖 MATERIAL**: semana, PPT/manual y página del curso, citando lo que dice el profe.
- **🧠 VEREDICTO**: su razonamiento alternativa por alternativa, con 🚩 si algo choca.

La primera vez en cada sesión instala `pymupdf` y corre la auditoría (unos 10 segundos).

### A mano, sin Claude

```bash
cd medicina-legal
pip install -r requirements.txt
python auditoria.py
python responder.py "tu pregunta con sus alternativas"
```

## Estado (auditoría)

`EL CEREBRO ESTA SANO` · 34 fuentes · 1106 páginas · 54 preguntas de banco (las 54 se encuentran aunque las pegues con alternativas) · 0 páginas ciegas (133 páginas de fotos, tablas o diapositivas-imagen leídas con visión).

---

*Basado en [edmiorodriguez07-pixel/medicina-legal](https://github.com/edmiorodriguez07-pixel/medicina-legal) (Edwin). Los PDFs son del docente y de fuentes oficiales; se comparten con fines de estudio y los derechos son de sus autores.*
