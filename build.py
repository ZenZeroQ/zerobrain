#!/usr/bin/env python3
"""
ZeroBrain — generador de sitio estático.

Cero dependencias externas. Solo Python 3.8+ de la stdlib.

    python3 build.py

Lee:
    config.json          → metadatos del sitio y las alas (temas)
    salas/*.md           → una sala por archivo
    plantillas/*.html    → plantillas base y de sala
    plantillas/estilo.css
    estatico/*           → archivos que se copian tal cual (favicon, etc.)

Escribe:
    dist/                → el sitio listo para publicar (Cloudflare Pages, Vercel, GitHub Pages, Netlify)

Cero JavaScript en el sitio: todo se renderiza en el servidor (build) para que
cualquier agente de IA pueda leerlo sin ejecutar JavaScript.
"""

import html
import json
import os
import re
import shutil
import sys
from datetime import date

RAIZ = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(RAIZ, "dist")
SALAS = os.path.join(RAIZ, "salas")
PLANTILLAS = os.path.join(RAIZ, "plantillas")
ESTATICO = os.path.join(RAIZ, "estatico")

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


# ─────────────────────────────────────────────────────────────────────────────
# Utilidades
# ─────────────────────────────────────────────────────────────────────────────

def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def slug_limpio(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().strip())
    return re.sub(r"-{2,}", "-", s).strip("-")


def fecha_legible(f):
    """'2026-05-14' → '14 de mayo de 2026'"""
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
             "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    try:
        y, m, d = (int(x) for x in f.split("-"))
        return f"{d} de {meses[m - 1]} de {y}"
    except Exception:
        return f


# ─────────────────────────────────────────────────────────────────────────────
# Frontmatter (parser mínimo, sin yaml)
# ─────────────────────────────────────────────────────────────────────────────

def leer_frontmatter(path):
    """Devuelve (dict, cuerpo_markdown). Soporta:
        clave: valor
        clave: [a, b, c]
        clave: true / false
        clave: "texto entre comillas"
    """
    with open(path, "r", encoding="utf-8") as f:
        texto = f.read()

    if not texto.startswith("---"):
        return {}, texto

    fin = texto.find("\n---", 3)
    if fin == -1:
        return {}, texto

    cruda = texto[3:fin].strip("\n")
    cuerpo = texto[fin + 4:].lstrip("\n")
    datos = {}

    for linea in cruda.split("\n"):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if ":" not in linea:
            continue
        clave, _, valor = linea.partition(":")
        clave = clave.strip().lower()
        valor = valor.strip()

        if valor.startswith("[") and valor.endswith("]"):
            interior = valor[1:-1].strip()
            datos[clave] = [x.strip().strip('"\'') for x in interior.split(",") if x.strip()]
        elif valor.startswith('"') and valor.endswith('"'):
            datos[clave] = valor[1:-1]
        elif valor.startswith("'") and valor.endswith("'"):
            datos[clave] = valor[1:-1]
        elif valor.lower() in ("true", "false"):
            datos[clave] = valor.lower() == "true"
        else:
            datos[clave] = valor

    return datos, cuerpo


# ─────────────────────────────────────────────────────────────────────────────
# Markdown → HTML (subconjunto suficiente, sin dependencias)
# ─────────────────────────────────────────────────────────────────────────────

def inline(t):
    t = esc(t)
    bloques = []

    def guardar(m):
        bloques.append(m.group(1))
        return "\x00C%d\x00" % (len(bloques) - 1)

    # código en línea primero: protege el resto de las reglas
    t = re.sub(r"`([^`]+)`", guardar, t)

    # imágenes
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)",
               lambda m: '<img src="%s" alt="%s"%s>' % (
                   m.group(2), m.group(1),
                   ' title="%s"' % m.group(3) if m.group(3) else ""), t)

    # links
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"([^\"]*)\")?\)",
               lambda m: '<a href="%s"%s>%s</a>' % (
                   m.group(2),
                   ' title="%s"' % m.group(3) if m.group(3) else "",
                   m.group(1)), t)

    # negrita / cursiva / tachado
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w_])_([^_\n]+)_(?![\w_])", r"<em>\1</em>", t)
    t = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", t)

    # restaurar código
    t = re.sub(r"\x00C(\d+)\x00",
               lambda m: "<code>%s</code>" % bloques[int(m.group(1))], t)
    return t


def md_a_html(md):
    lineas = md.replace("\r\n", "\n").split("\n")
    salida = []
    i = 0
    n = len(lineas)

    def lista(items, ordenada):
        tag = "ol" if ordenada else "ul"
        out = ["<%s>" % tag]
        for item in items:
            out.append("<li>%s</li>" % inline(item))
        out.append("</%s>" % tag)
        return "\n".join(out)

    while i < n:
        linea = lineas[i]
        vacio = linea.strip() == ""

        if vacio:
            i += 1
            continue

        # bloque de código
        if linea.strip().startswith("```"):
            idioma = linea.strip()[3:].strip()
            i += 1
            buf = []
            while i < n and not lineas[i].strip().startswith("```"):
                buf.append(lineas[i])
                i += 1
            i += 1
            clase = ' class="language-%s"' % esc(idioma) if idioma else ""
            salida.append("<pre><code%s>%s</code></pre>" % (clase, esc("\n".join(buf))))
            continue

        # línea horizontal
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", linea):
            salida.append("<hr>")
            i += 1
            continue

        # encabezado
        m = re.match(r"^(#{1,6})\s+(.*)$", linea)
        if m:
            nivel = len(m.group(1))
            texto = m.group(2).strip()
            ancla = slug_limpio(re.sub(r"[`*_]", "", texto))
            salida.append('<h%d id="%s">%s</h%d>' % (nivel, ancla, inline(texto), nivel))
            i += 1
            continue

        # tabla
        if "|" in linea and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lineas[i + 1]):
            def celdas(l):
                l = l.strip()
                if l.startswith("|"):
                    l = l[1:]
                if l.endswith("|"):
                    l = l[:-1]
                return [c.strip() for c in l.split("|")]

            encabezado = celdas(linea)
            i += 2
            filas = []
            while i < n and "|" in lineas[i] and lineas[i].strip():
                filas.append(celdas(lineas[i]))
                i += 1
            out = ["<table><thead><tr>"]
            for c in encabezado:
                out.append("<th>%s</th>" % inline(c))
            out.append("</tr></thead><tbody>")
            for f in filas:
                out.append("<tr>")
                for c in f:
                    out.append("<td>%s</td>" % inline(c))
                out.append("</tr>")
            out.append("</tbody></table>")
            salida.append("".join(out))
            continue

        # cita
        if linea.lstrip().startswith(">"):
            buf = []
            while i < n and lineas[i].lstrip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lineas[i]))
                i += 1
            salida.append("<blockquote>%s</blockquote>" % md_a_html("\n".join(buf)))
            continue

        # listas (con un nivel de anidación)
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", linea)
        if m:
            base = len(m.group(1))
            ordenada = bool(re.match(r"\d", m.group(2)))
            items = []
            while i < n:
                mm = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", lineas[i])
                if not mm:
                    if lineas[i].strip() == "" and i + 1 < n and \
                       re.match(r"^(\s*)([-*+]|\d+\.)\s+", lineas[i + 1]) and \
                       len(re.match(r"^(\s*)", lineas[i + 1]).group(1)) > base:
                        i += 1
                        continue
                    break
                nivel = len(mm.group(1))
                if nivel < base:
                    break
                if nivel > base:
                    # sub-lista: la anidamos como html dentro del item
                    sub = []
                    while i < n:
                        m3 = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", lineas[i])
                        if not m3 or len(m3.group(1)) <= base:
                            break
                        sub.append("  " * (len(m3.group(1)) - base - 2) + m3.group(3))
                        i += 1
                    items[-1] = items[-1] + "\n" + md_a_html("\n".join(sub))
                else:
                    items.append(mm.group(3))
                    i += 1
            salida.append(lista(items, ordenada))
            continue

        # cita destacada:  <!-- cita:texto -->
        m = re.match(r"^\s*<!--\s*cita:(.*?)\s*-->\s*$", linea)
        if m:
            salida.append('<blockquote class="cita">%s</blockquote>' % inline(m.group(1)))
            i += 1
            continue

        # html crudo
        if linea.lstrip().startswith("<"):
            buf = []
            while i < n and lineas[i].strip().startswith("<"):
                buf.append(lineas[i])
                i += 1
            salida.append("\n".join(buf))
            continue

        # párrafo
        buf = []
        while i < n and lineas[i].strip() and not re.match(
                r"^\s*(#{1,6}\s|[-*+]\s|\d+\.\s|>|\||```|-{3,}\s*$|<!--)", lineas[i]):
            buf.append(lineas[i])
            i += 1
        if buf:
            salida.append("<p>%s</p>" % inline(" ".join(x.strip() for x in buf)))

    return "\n".join(salida)


# ─────────────────────────────────────────────────────────────────────────────
# Carga de salas
# ─────────────────────────────────────────────────────────────────────────────

def cargar_salas():
    salas = []
    if not os.path.isdir(SALAS):
        return salas
    for nombre in sorted(os.listdir(SALAS)):
        if not nombre.endswith(".md"):
            continue
        ruta = os.path.join(SALAS, nombre)
        datos, cuerpo = leer_frontmatter(ruta)
        slug = nombre[:-3]
        if not SLUG_RE.match(slug):
            print("  ! slug inválido (solo minúsculas, números y guiones): %s" % slug, file=sys.stderr)
            continue
        datos.setdefault("slug", slug)
        datos.setdefault("titulo", slug.replace("-", " ").capitalize())
        datos.setdefault("tipo", "proceso")
        datos.setdefault("fecha", "1970-01-01")
        datos.setdefault("resumen", "")
        datos.setdefault("tags", [])
        datos.setdefault("proceso", None)
        datos.setdefault("artefacto", None)
        datos["cuerpo"] = cuerpo
        salas.append(datos)

    salas.sort(key=lambda s: (s.get("fecha", ""), s.get("slug", "")))
    return salas


def leer_extra(sala, campo, etiqueta):
    """Lee el archivo opcional proceso.md / artefacto.md de una sala.
    Si el archivo arranca con un encabezado '# Título', se quita: la plantilla
    ya pone el título del bloque."""
    if not sala.get(campo):
        return None
    ruta = os.path.join(SALAS, sala["slug"], sala[campo])
    if not os.path.exists(ruta):
        print("  ! falta %s para %s" % (ruta, sala["slug"]), file=sys.stderr)
        return None
    with open(ruta, "r", encoding="utf-8") as f:
        texto = f.read()
    lineas = texto.split("\n")
    while lineas and lineas[0].strip() == "":
        lineas.pop(0)
    if lineas and lineas[0].startswith("# "):
        lineas.pop(0)
    return "\n".join(lineas).strip()


# ─────────────────────────────────────────────────────────────────────────────
# Grafo SVG (layout serpente, sin JavaScript)
# ─────────────────────────────────────────────────────────────────────────────

def layout_serpente(n, por_fila=4):
    """Devuelve lista de (x, y) en orden serpente.
    PAD_X deja espacio para que la etiqueta del nodo no se corte."""
    PAD_X = 170
    pts = []
    for i in range(n):
        fila = i // por_fila
        col = i % por_fila
        if fila % 2 == 1:
            col = por_fila - 1 - col
        pts.append((PAD_X + col * 280, 90 + fila * 165))
    return pts


def svg_laberinto(salas, alas, ancho_fijo=None, por_fila=None):
    n = len(salas)
    if n == 0:
        return ""
    if not por_fila:
        por_fila = 4 if n > 12 else max(2, min(3, n))
    pts = layout_serpente(n, por_fila)
    filas = (n + por_fila - 1) // por_fila
    alto = 90 + filas * 165 + 40
    ancho = ancho_fijo or (170 + por_fila * 280 + 40)

    colores = {a["clave"]: a.get("color", "#7fb186") for a in alas}

    partes = []
    partes.append(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
        'width="100%%" height="%d" role="img" '
        'aria-label="Mapa del laberinto ZeroBrain">' % (ancho, alto, alto)
    )
    partes.append('<title>Laberinto ZeroBrain</title>')
    partes.append(
        '<style>'
        '.nodo{fill:none;stroke-width:2.5;}'
        '.nodo:hover{fill:currentColor;}'
        'text{font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;}'
        '.et{fill:#9a988e;font-size:12px;letter-spacing:.09em;}'
        '.tl{fill:#e8e6df;font-size:14px;font-weight:600;}'
        '.sub{fill:#9a988e;font-size:11.5px;}'
        '.aristas path{stroke:#4a5243;stroke-width:2;fill:none;}'
        '</style>'
    )

    # aristas
    partes.append('<g class="aristas">')
    for i in range(n - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        misma_fila = abs(y1 - y2) < 1
        if misma_fila:
            partes.append('<path d="M %d %d C %d %d %d %d %d %d" />' % (
                x1, y1, (x1 + x2) / 2, y1, (x1 + x2) / 2, y2, x2, y2))
        else:
            partes.append('<path d="M %d %d C %d %d %d %d %d %d" />' % (
                x1, y1, x1 + 30, y1 + 45, x2 - 30, y2 - 45, x2, y2))
    partes.append('</g>')

    # nodos
    for i, sala in enumerate(salas):
        x, y = pts[i]
        color = colores.get(sala.get("tipo"), "#7fb186")
        partes.append('<a href="salas/%s/" class="nodo-link">' % esc(sala["slug"]))
        partes.append('<g>')
        partes.append('<circle class="nodo" cx="%d" cy="%d" r="11" stroke="%s" style="color:%s"/>'
                      % (x, y, color, color))
        partes.append('<circle cx="%d" cy="%d" r="3.5" fill="%s"/>' % (x, y, color))
        partes.append('</g>')

        # etiqueta centrada debajo
        palabras = sala["titulo"].split()
        lineas = []
        actual = ""
        for palabra in palabras:
            if len(actual) + len(palabra) + 1 > 24:
                lineas.append(actual)
                actual = palabra
            else:
                actual = (actual + " " + palabra).strip()
        if actual:
            lineas.append(actual)
        lineas = lineas[:2]
        if len(lineas) == 2 and len(sala["titulo"]) > 48:
            lineas[1] = lineas[1][:22] + "…"

        for j, linea in enumerate(lineas):
            partes.append('<text class="tl" x="%d" y="%d" text-anchor="middle">%s</text>'
                          % (x, y + 30 + j * 17, esc(linea)))

        partes.append('<text class="et" x="%d" y="%d" text-anchor="middle">%s · %s</text>'
                      % (x, y + 30 + len(lineas) * 17,
                         esc(sala.get("tipo", "")), esc(fecha_legible(sala.get("fecha", "")))))
        partes.append('</a>')

    partes.append('</svg>')
    return "\n".join(partes)


# ─────────────────────────────────────────────────────────────────────────────
# Páginas
# ─────────────────────────────────────────────────────────────────────────────

def plantilla(nombre):
    with open(os.path.join(PLANTILLAS, nombre), "r", encoding="utf-8") as f:
        return f.read()


def rellenar(molde, valores):
    texto = molde
    for clave, valor in valores.items():
        texto = texto.replace("{{%s}}" % clave, valor if valor is not None else "")
    return texto


def escribir(ruta, contenido):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)


def citas_a_bloquequote(md):
    """Convierte <!-- cita:texto --> en un blockquote markdown (> texto).

    En el gemelo .md la cita tiene que quedar visible: un comentario HTML
    sería invisible para el lector y se perdería justo en el formato que
    usan las IAs.
    """
    return re.sub(r"^\s*<!--\s*cita:(.*?)\s*-->\s*$",
                  lambda m: "> " + m.group(1).strip(),
                  md, flags=re.M)


def parse_turnos(txt):
    """Parsea el formato '@@TURN <quien>' en una lista de (quien, cuerpo)."""
    partes = re.split(r"^@@TURN\s+(.+?)\s*$", txt, flags=re.M)
    turnos = []
    for i in range(1, len(partes) - 1, 2):
        cuerpo = partes[i + 1].strip()
        if cuerpo:
            turnos.append((partes[i].strip(), cuerpo))
    return turnos


def html_dialogo(turnos, ia_nombre=None):
    """Un diálogo: cada turno con su autor arriba y el texto abajo."""
    out = []
    for n, (quien, cuerpo) in enumerate(turnos, start=1):
        es_ia = bool(ia_nombre) and quien == ia_nombre
        clase = "turno turno-ia" if es_ia else "turno turno-yo"
        out.append(
            '<div class="%s" id="t%d">\n'
            '  <div class="turno-quien">%s</div>\n'
            '  <div class="turno-cuerpo">%s</div>\n'
            '</div>' % (clase, n, esc(quien), md_a_html(cuerpo)))
    return "\n".join(out)


def md_dialogo(turnos):
    """El gemelo markdown del diálogo."""
    partes = []
    for quien, cuerpo in turnos:
        partes.append("**%s**\n\n%s" % (quien, cuerpo.strip()))
    return "\n\n---\n\n".join(partes)


def bloque_md_twin(sala, cuerpo_md, etiqueta, url_relativa):
    """El markdown gemelo: la misma sala en texto plano, para las IAs."""
    return (
        "# %s\n\n"
        "%s\n\n"
        "Tipo: %s · Fecha: %s\n"
        "%s\n\n"
        "---\n\n%s\n"
        % (sala["titulo"], sala.get("resumen", ""), sala.get("tipo", ""),
           fecha_legible(sala.get("fecha", "")), sala.get("resumen", ""),
           citas_a_bloquequote(cuerpo_md).strip())
    )


def json_ld_sala(sala, url_base, url_sala, md_rel):
    datos = {
        "@context": "https://schema.org",
        "@type": "CreativeWork",
        "name": sala["titulo"],
        "description": sala.get("resumen", ""),
        "dateCreated": sala.get("fecha", ""),
        "url": url_sala,
        "inLanguage": "es",
        "keywords": ", ".join(sala.get("tags", [])) if isinstance(sala.get("tags"), list) else "",
    }
    if sala.get("autor"):
        datos["author"] = {"@type": "Person", "name": sala["autor"]}
    return json.dumps(datos, ensure_ascii=False, indent=2)


def construir(config, salas, css, base_html, sala_html, transcripcion_html):
    sitio = config.get("sitio", {})
    alas = config.get("alas", [])
    base = sitio.get("base_url", "").rstrip("/")
    nombre_sitio = sitio.get("titulo", "ZeroBrain")

    colores = {a["clave"]: a.get("color", "#7fb186") for a in alas}
    nombres_alas = {a["clave"]: a.get("nombre", a["clave"]) for a in alas}

    # El autor del sitio sirve como autor por defecto de cada sala.
    autor_sitio = sitio.get("autor", "").strip()
    if autor_sitio:
        for s in salas:
            if not s.get("autor"):
                s["autor"] = autor_sitio
    mapa_cfg = config.get("mapa", {}) or {}
    por_fila_cfg = mapa_cfg.get("por_fila")

    # ── hub ────────────────────────────────────────────────────────────────
    svg = svg_laberinto(salas, alas, por_fila=por_fila_cfg)

    indice_human = []
    for ala in alas:
        del_ala = [s for s in salas if s.get("tipo") == ala["clave"]]
        if not del_ala:
            continue
        indice_human.append('<h2 class="ala" style="--color:%s">%s</h2>' % (ala["color"], esc(ala["nombre"])))
        if ala.get("descripcion"):
            indice_human.append('<p class="ala-desc">%s</p>' % esc(ala["descripcion"]))
        indice_human.append('<ol class="lista-salas">')
        for s in del_ala:
            indice_human.append(
                '<li><div><a href="salas/%s/">%s</a> '
                '<span class="meta">%s · %s</span><br />'
                '<span class="res">%s</span></div></li>'
                % (esc(s["slug"]), esc(s["titulo"]),
                   esc(fecha_legible(s.get("fecha", ""))),
                   esc(nombres_alas.get(s.get("tipo", ""), s.get("tipo", ""))),
                   esc(s.get("resumen", "")))
            )
        indice_human.append('</ol>')
    indice_human = "\n".join(indice_human)

    leyenda = "".join(
        '<li><span class="punto" style="background:%s"></span>%s</li>' % (a["color"], esc(a["nombre"]))
        for a in alas
    )

    cuerpo_hub = """
<header class="portada">
  <p class="kicker">%s</p>
  <h1>%s</h1>
  <p class="lema">%s</p>
  <p class="bajada">%s</p>
</header>

<section class="mapa">
  <h2 class="sr">Mapa</h2>
  %s
</section>

<section class="leyenda-wrap">
  <h2 class="seccion-t">Cómo se lee este mapa</h2>
  <ul class="leyenda">%s</ul>
  <p class="nota">El hilo del laberinto es el orden en que pasaron las cosas.
  Cada sala tiene dos caras: <strong>el proceso</strong> (cómo se piensa) y
  <strong>el resultado</strong> (lo que quedó).</p>
</section>

<section class="indice">
  <h2 class="seccion-t">Índice completo</h2>
  %s
</section>

<footer class="pie">
  <p>Generado con <code>build.py</code> · Sin JavaScript · Legible por humanos y por IAs</p>
</footer>
""" % (esc(sitio.get("kicker", "")), esc(nombre_sitio),
       esc(sitio.get("lema", "")), esc(sitio.get("bajada", "")),
       svg, leyenda, indice_human)

    head_extra_hub = ""
    if base:
        head_extra_hub = (
            '<link rel="alternate" type="text/markdown" href="%s/index.md">\n'
            '<link rel="describedby" type="text/plain" href="%s/llms.txt">\n'
            % (base, base)
        )

    hub = rellenar(base_html, {
        "TITULO": "%s — %s" % (nombre_sitio, sitio.get("lema", "")),
        "DESCRIPCION": sitio.get("descripcion", ""),
        "HEAD_EXTRA": head_extra_hub,
        "CSS": css,
        "CUERPO": cuerpo_hub,
        "JSONLD": "",
    })
    escribir(os.path.join(DIST, "index.html"), hub)
    escribir(os.path.join(DIST, "index.md"), hub_markdown(config, salas, base))
    escribir(os.path.join(DIST, "laberinto.svg"),
              svg_laberinto(salas, alas, ancho_fijo=1200, por_fila=por_fila_cfg))

    # ── salas ──────────────────────────────────────────────────────────────
    total = len(salas)
    for i, sala in enumerate(salas):
        slug = sala["slug"]
        dir_sala = os.path.join(DIST, "salas", slug)

        cuerpo_md = sala["cuerpo"]
        html_partes = []

        if sala.get("proceso"):
            texto = leer_extra(sala, "proceso", "El proceso")
            if texto:
                html_partes.append(
                    '<section class="bloque bloque-proceso">\n'
                    '<h2 class="bloque-t">El proceso</h2>\n%s\n</section>'
                    % md_a_html(texto))

        if sala.get("artefacto"):
            texto = leer_extra(sala, "artefacto", "El resultado")
            if texto:
                html_partes.append(
                    '<section class="bloque bloque-artefacto">\n'
                    '<h2 class="bloque-t">El resultado</h2>\n%s\n</section>'
                    % md_a_html(texto))

        html_partes.append('<section class="bloque bloque-relato">\n%s\n</section>'
                            % md_a_html(cuerpo_md))

        # navegación por el hilo
        nav = []
        if i > 0:
            nav.append('<a class="nav-item nav-prev" href="../%s/">← %s</a>'
                       % (esc(salas[i - 1]["slug"]), esc(salas[i - 1]["titulo"])))
        else:
            nav.append('<span></span>')
        if i < total - 1:
            nav.append('<a class="nav-item nav-next" href="../%s/">%s →</a>'
                       % (esc(salas[i + 1]["slug"]), esc(salas[i + 1]["titulo"])))
        nav = '<nav class="hilo">%s</nav>' % "".join(nav)

        tags = ""
        if isinstance(sala.get("tags"), list) and sala.get("tags"):
            tags = '<p class="tags">%s</p>' % " ".join(
                '<span class="tag">%s</span>' % esc(t) for t in sala["tags"])

        link_transcripcion = ""
        if sala.get("transcripcion"):
            link_transcripcion = (
                '<p class="ver-transcripcion">'
                '<a href="transcripcion/">Leer la transcripción completa →</a></p>')

        url_sala = "%s/salas/%s/" % (base, slug) if base else "salas/%s/" % slug

        cuerpo_sala = """
<article class="sala">
  <header class="sala-head">
    <p class="kicker"><a href="../../">%s</a> · %s · <time datetime="%s">%s</time></p>
    <h1>%s</h1>
    <p class="res">%s</p>
    %s
    %s
  </header>
  %s
  %s
</article>
""" % (esc(nombre_sitio), esc(nombres_alas.get(sala.get("tipo", ""), sala.get("tipo", ""))),
       esc(sala.get("fecha", "")), esc(fecha_legible(sala.get("fecha", ""))),
       esc(sala["titulo"]), esc(sala.get("resumen", "")), tags, link_transcripcion,
       "\n".join(html_partes), nav)

        head_extra = ""
        if base:
            head_extra = (
                '<link rel="alternate" type="text/markdown" href="%s/salas/%s/index.md">\n'
                '<link rel="describedby" type="text/plain" href="%s/llms.txt">\n'
                % (base, slug, base)
            )

        jsonld = json_ld_sala(sala, base, url_sala, "%s/salas/%s/index.md" % (base, slug))

        pagina = rellenar(sala_html, {
            "TITULO": "%s — %s" % (sala["titulo"], nombre_sitio),
            "DESCRIPCION": sala.get("resumen", ""),
            "HEAD_EXTRA": head_extra,
            "CSS": css,
            "CUERPO": cuerpo_sala,
            "JSONLD": '<script type="application/ld+json">%s</script>' % jsonld,
        })
        escribir(os.path.join(dir_sala, "index.html"), pagina)

        # gemelo markdown
        gemelo = (
            "# %s\n\n%s\n\n*%s · %s · %s*\n\n"
            % (sala["titulo"], sala.get("resumen", ""),
               nombres_alas.get(sala.get("tipo", ""), sala.get("tipo", "")),
               fecha_legible(sala.get("fecha", "")), nombre_sitio)
        )
        if sala.get("proceso"):
            texto = leer_extra(sala, "proceso", "El proceso")
            if texto:
                gemelo += "\n## El proceso\n\n" + citas_a_bloquequote(texto).strip() + "\n\n"
        if sala.get("artefacto"):
            texto = leer_extra(sala, "artefacto", "El resultado")
            if texto:
                gemelo += "\n## El resultado\n\n" + citas_a_bloquequote(texto).strip() + "\n\n"
        gemelo += citas_a_bloquequote(sala["cuerpo"]).strip() + "\n"
        escribir(os.path.join(dir_sala, "index.md"), gemelo)

        # ── transcripción: el diálogo crudo, en su propia página ────────────
        if sala.get("transcripcion"):
            ruta_t = os.path.join(SALAS, slug, sala["transcripcion"])
            if not os.path.exists(ruta_t):
                print("  ! falta %s" % ruta_t, file=sys.stderr)
            else:
                with open(ruta_t, "r", encoding="utf-8") as f:
                    turnos = parse_turnos(f.read())

                dir_t = os.path.join(dir_sala, "transcripcion")
                os.makedirs(dir_t, exist_ok=True)

                ia_nombre = sala.get("ia", "")
                url_t = "%s/salas/%s/transcripcion/" % (base, slug) if base \
                    else "salas/%s/transcripcion/" % slug

                link_original = ""
                if sala.get("original"):
                    link_original = (
                        '<a class="nav-item nav-next" href="%s" rel="noopener">'
                        'La obra original →</a>' % esc(sala["original"]))
                else:
                    link_original = '<span></span>'

                cuerpo_t = """
<article class="transcripcion">
  <header class="sala-head">
    <p class="kicker"><a href="../../">%s</a> · <a href="../">%s</a> · Transcripción</p>
    <h1>%s</h1>
    <p class="res">%s</p>
  </header>
  <div class="dialogo">
%s
  </div>
  <nav class="hilo">
    <a class="nav-item" href="../">← Volver a la sala</a>
    %s
  </nav>
</article>
""" % (esc(nombre_sitio), esc(sala["titulo"]),
       esc(sala["titulo"]), esc(sala.get("resumen", "")),
       html_dialogo(turnos, ia_nombre), link_original)

                head_t = ""
                if base:
                    head_t = (
                        '<link rel="alternate" type="text/markdown" href="%s/salas/%s/transcripcion/index.md">\n'
                        % (base, slug))

                pagina_t = rellenar(transcripcion_html, {
                    "TITULO": "%s — Transcripción — %s" % (sala["titulo"], nombre_sitio),
                    "DESCRIPCION": sala.get("resumen", ""),
                    "HEAD_EXTRA": head_t,
                    "CSS": css,
                    "CUERPO": cuerpo_t,
                    "JSONLD": "",
                })
                escribir(os.path.join(dir_t, "index.html"), pagina_t)

                md_t = ("# %s — Transcripción\n\n%s\n\n"
                        "**%d turnos.** Transcripción literal de la conversación.\n\n%s\n"
                        % (sala["titulo"], sala.get("resumen", ""), len(turnos),
                           md_dialogo(turnos)))
                escribir(os.path.join(dir_t, "index.md"), md_t)

    # ── índice de salas ───────────────────────────────────────────────────
    entradas = "".join(
        '<li><div><a href="salas/%s/">%s</a> <span class="meta">%s · %s</span></div></li>'
        % (esc(s["slug"]), esc(s["titulo"]),
           esc(fecha_legible(s.get("fecha", ""))),
           esc(nombres_alas.get(s.get("tipo", ""), s.get("tipo", ""))))
        for s in salas
    )
    escribir(os.path.join(DIST, "salas", "index.html"),
             rellenar(base_html, {
                 "TITULO": "Salas — %s" % nombre_sitio,
                 "DESCRIPCION": "Índice de todas las salas del laberinto.",
                 "HEAD_EXTRA": "", "CSS": css,
                 "CUERPO": '<section class="indice"><h1 class="seccion-t">Todas las salas</h1>'
                           '<ol class="lista-salas">%s</ol>'
                           '<p><a href="../">← Volver al mapa</a></p></section>' % entradas,
                 "JSONLD": "",
             }))

    # ── llms.txt / llms-full.txt ──────────────────────────────────────────
    escribir(os.path.join(DIST, "llms.txt"), construir_llms_txt(config, salas, base))
    escribir(os.path.join(DIST, "llms-full.txt"), construir_llms_full(config, salas, base))

    # ── robots.txt / sitemap.xml ──────────────────────────────────────────
    escribir(os.path.join(DIST, "robots.txt"),
             "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % (base or "https://zerobrain.zenzori.cl"))
    sm = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    url_ini = ("%s/" % base) if base else "/"
    sm.append("<url><loc>%s</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>" % url_ini)
    url_salas = ("%s/salas/" % base) if base else "salas/"
    sm.append("<url><loc>%s</loc><changefreq>weekly</changefreq><priority>0.6</priority></url>" % url_salas)
    for s in salas:
        u = "%s/salas/%s/" % (base, s["slug"]) if base else "salas/%s/" % s["slug"]
        sm.append('<url><loc>%s</loc><lastmod>%s</lastmod><priority>0.8</priority></url>'
                  % (u, s.get("fecha", "")))
        if s.get("transcripcion"):
            ut = ("%s/salas/%s/transcripcion/" % (base, s["slug"])) if base \
                else "salas/%s/transcripcion/" % s["slug"]
            sm.append('<url><loc>%s</loc><lastmod>%s</lastmod><priority>0.6</priority></url>'
                      % (ut, s.get("fecha", "")))
    sm.append("</urlset>")
    escribir(os.path.join(DIST, "sitemap.xml"), "\n".join(sm))

    # ── _headers (Cloudflare Pages) ───────────────────────────────────────
    escribir(os.path.join(DIST, "_headers"),
             "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n\n"
             "/llms.txt\n  Content-Type: text/plain; charset=utf-8\n\n"
             "/llms-full.txt\n  Content-Type: text/plain; charset=utf-8\n\n"
             "/*.md\n  Content-Type: text/markdown; charset=utf-8\n")

    # ── estáticos ─────────────────────────────────────────────────────────
    if os.path.isdir(ESTATICO):
        for nombre in os.listdir(ESTATICO):
            origen = os.path.join(ESTATICO, nombre)
            if os.path.isfile(origen):
                shutil.copy2(origen, os.path.join(DIST, nombre))

    return total


def hub_markdown(config, salas, base):
    sitio = config.get("sitio", {})
    nombres_alas = {a["clave"]: a.get("nombre", a["clave"]) for a in config.get("alas", [])}
    out = ["# %s" % sitio.get("titulo", "ZeroBrain"), ""]
    if sitio.get("lema"):
        out += ["> %s" % sitio.get("lema"), ""]
    if sitio.get("bajada"):
        out += [sitio.get("bajada"), ""]
    out += ["## Salas", ""]
    for s in salas:
        u = "%s/salas/%s/" % (base, s["slug"]) if base else "salas/%s/" % s["slug"]
        out.append("- [%s](%sindex.md): %s (%s, %s)" % (
            s["titulo"], u, s.get("resumen", ""),
            nombres_alas.get(s.get("tipo", ""), s.get("tipo", "")),
            fecha_legible(s.get("fecha", ""))))
    out.append("")
    return "\n".join(out)


def construir_llms_txt(config, salas, base):
    sitio = config.get("sitio", {})
    nombres_alas = {a["clave"]: a.get("nombre", a["clave"]) for a in config.get("alas", [])}
    out = ["# %s" % sitio.get("titulo", "ZeroBrain"), ""]
    if sitio.get("lema"):
        out += ["> %s" % sitio.get("lema"), ""]
    if sitio.get("descripcion"):
        out += [sitio.get("descripcion"), ""]
    out += ["## Salas", ""]
    for s in salas:
        u = "%s/salas/%s/" % (base, s["slug"]) if base else "salas/%s/" % s["slug"]
        out.append("- [%s](%sindex.md): %s (%s, %s)" % (
            s["titulo"], u, s.get("resumen", ""),
            nombres_alas.get(s.get("tipo", ""), s.get("tipo", "")),
            fecha_legible(s.get("fecha", ""))))
    out += ["", "## Cómo usar esta información", "",
            "- El markdown de cada sala está en <slug>/index.md.",
            "- La página de cada sala está en <slug>/ (HTML sin JavaScript).",
            "- Cuando una sala tiene transcripción, está en <slug>/transcripcion/index.md.",
            "- El mapa completo está en laberinto.svg.",
            ""]
    return "\n".join(out)


def construir_llms_full(config, salas, base):
    sitio = config.get("sitio", {})
    out = ["# %s — versión completa" % sitio.get("titulo", "ZeroBrain"), ""]
    if sitio.get("lema"):
        out += ["> %s" % sitio.get("lema"), ""]
    out += ["## Todas las salas, texto completo", ""]
    for s in salas:
        out += ["---", "", "### %s" % s["titulo"], ""]
        if s.get("resumen"):
            out += [s["resumen"], ""]
        if s.get("proceso"):
            texto = leer_extra(s, "proceso", "El proceso")
            if texto:
                out += ["#### El proceso", "", citas_a_bloquequote(texto).strip(), ""]
        if s.get("artefacto"):
            texto = leer_extra(s, "artefacto", "El resultado")
            if texto:
                out += ["#### El resultado", "", citas_a_bloquequote(texto).strip(), ""]
        out += [citas_a_bloquequote(s["cuerpo"]).strip(), ""]
        if s.get("transcripcion"):
            ruta_t = os.path.join(SALAS, s["slug"], s["transcripcion"])
            if os.path.exists(ruta_t):
                with open(ruta_t, "r", encoding="utf-8") as f:
                    turnos = parse_turnos(f.read())
                out += ["#### Transcripción completa", "",
                        "%d turnos, verbatim." % len(turnos), ""]
                out += [md_dialogo(turnos), ""]
    return "\n".join(out)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST, exist_ok=True)

    with open(os.path.join(RAIZ, "config.json"), "r", encoding="utf-8") as f:
        config = json.load(f)

    salas = cargar_salas()
    css = plantilla("estilo.css")
    base_html = plantilla("base.html")
    sala_html = plantilla("sala.html")
    transcripcion_html = plantilla("transcripcion.html")

    total = construir(config, salas, css, base_html, sala_html, transcripcion_html)

    print("✓ %d salas generadas en dist/" % total)
    for s in salas:
        print("   · %s  (%s, %s)" % (s["slug"], s.get("tipo", "?"), s.get("fecha", "?")))
    print("✓ llms.txt · llms-full.txt · laberinto.svg · sitemap.xml · robots.txt · _headers")
    print("  Sirve dist/ con cualquier hosting estático.")


if __name__ == "__main__":
    main()
