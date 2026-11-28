#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Importa una transcripción cruda de chat al formato normalizado de ZeroBrain.

Recibe el HTML (o el texto plano) de una conversación y escribe un `.txt`
con la forma que `build.py` sabe convertir en diálogo:

    @@TURN Daniel
    El primer párrafo del turno.

    El segundo párrafo.

    @@TURN Gemini
    ...

Uso:

    python3 tools/importar-transcripcion.py obra.html \
        --autor "Daniel" --ia "Gemini" \
        --salida salas/002-la-primera-conversacion/transcripcion.txt

La transcripción queda **verbatim**: no se cambia una palabra. Lo único que
se hace es reponer la estructura que el copiado desde un chat aplastó
(vinetas, encabezados y tablas).
"""

import argparse
import html
import io
import os
import re
import sys

# ─────────────────────────────────────────────────────────────────────────────
# Tablas: el copiado desde un chat aplasta las columnas en un solo párrafo.
# Estas son las que aparecen en las transcripciones de zeronihilunitas.
# Para agregar una tabla nueva, basta con ponerla acá.
# ─────────────────────────────────────────────────────────────────────────────

TITULOS_FASES = [
    "El Logro", "La Brecha", "Los Saboteadores", "La Raíz", "El Cierre",
    "El Hallazgo del Bus", "El Despertar del Subconsciente",
    'La Crisis de los "Diplomas"',
]

TITULOS_DIPLOMAS = [
    "El Escultor de la Precisión", "El Abogado del Diablo",
    "El Arquitecto de Sistemas", "El Explorador de la Empatía",
]

TABLAS = [
    {
        "cabecera": re.compile(r"^Tipo de Diploma Habilidad Desarrollada"),
        "columnas": ["Tipo de diploma", "Habilidad desarrollada",
                     'El "ancla" con la realidad'],
        "corte": re.compile("^(" + "|".join(re.escape(t) for t in TITULOS_DIPLOMAS) + r")\s+"),
        "columnas_derecha": 2,
    },
    {
        "cabecera": re.compile(r"^Fase Idea Central Conclusión Clave$"),
        "columnas": ["Fase", "Idea central", "Conclusión clave"],
        "corte": re.compile("^(\\d+\\.\\s+(?:" +
                            "|".join(re.escape(t) for t in TITULOS_FASES) + r"))\s+"),
        "columnas_derecha": 2,
    },
    {
        "cabecera": re.compile(r"^Actor Tipo de responsabilidad$"),
        "columnas": ["Actor", "Tipo de responsabilidad"],
        "corte": re.compile(r"^(Creadores|Empresas|Usuarios|Sociedad)\s+"),
        "columnas_derecha": 1,
    },
]

# Un punto que cierra frase: va precedido por una palabra larga (no por una
# abreviatura como "vs.") y seguido de una mayúscula.
FRONTERA_FRASE = re.compile(r"\.(?=\s+[A-ZÁÉÍÓÚÑ])")
ABREVIATURA = re.compile(r"\b[A-Za-zÁÉÍÓÚÑáéíóúñ]{1,4}\.$")


def partir_en_frases(texto, n):
    """Divide `texto` en n partes por fronte de frase."""
    if n <= 1:
        return [texto.strip()]

    # Se ignoran los puntos que son abreviaturas ("vs.", "etc.").
    limites = []
    for m in FRONTERA_FRASE.finditer(texto):
        antes = texto[:m.start()]
        if ABREVIATURA.search(antes):
            continue
        limites.append(m.start())

    if len(limites) < n - 1:
        return [texto.strip()]

    corte = limites[n - 2]
    partes = [texto[:corte].strip()] + [p.strip() for p in texto[corte:].split(".", 1)]
    return [p for p in partes if p] or [texto.strip()]


# Encabezados de nivel 2: arrancan con un marcador visual.
MARCADOR_H2 = re.compile(r"^\s*([\U0001F300-\U0001FAFF☀-➿])\s*(.+)$")

# Una viñeta del chat quedó como un párrafo con un espacio adelante.
VIÑETA = re.compile(r"^ (\S.*)$")


# ─────────────────────────────────────────────────────────────────────────────
# Lectura
# ─────────────────────────────────────────────────────────────────────────────

def a_texto_plano(ruta):
    """Devuelve el texto de un .html (con <p> como separadores) o de un .txt."""
    s = io.open(ruta, encoding="utf-8", errors="replace").read()
    if not ruta.lower().endswith(".html"):
        return s
    s = re.sub(r"<(script|style)\b.*?</\1>", "", s, flags=re.S | re.I)
    s = re.sub(r"</p\s*>", "\n\n", s, flags=re.I)
    s = re.sub(r"<p[^>]*>", "", s, flags=re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s)


def partir_turnos(texto):
    """Parte el texto en [(etiqueta, cuerpo), ...] usando los marcadores."""
    # Ojo: el primer marcador suele venir con un espacio adelante y los
    # siguientes no. Por eso se permite whitespace inicial.
    marca = re.compile(r"^[ \t]*Usuario\s*#\s*([1G2])\s*:\s*", re.M)
    found = list(marca.finditer(texto))
    turnos = []
    for i, m in enumerate(found):
        fin = found[i + 1].start() if i + 1 < len(found) else len(texto)
        turnos.append((m.group(1), texto[m.end():fin].strip()))
    return turnos


def nombre_turno(etiqueta, autor, ia, ia2):
    if etiqueta == "1":
        return autor
    if etiqueta == "G":
        return ia
    return ia2 or ia


# ─────────────────────────────────────────────────────────────────────────────
# Estructura
# ─────────────────────────────────────────────────────────────────────────────

def es_encabezado(parrafo):
    """Un párrafo suelto, corto y sin terminador de oración, es un título."""
    p = parrafo.strip()
    if len(p) > 100 or len(p) < 3:
        return False
    if p.startswith("Usuario"):
        return False
    if re.match(r"^\d+\.\s+", p) and not p.endswith("."):
        return True
    if p.startswith("¿") and p.endswith("?"):
        return True
    if p.endswith((".", ",", ";", "!", ":")):
        return False
    # No es título si arranca con una viñeta o con texto en minúscula.
    return bool(re.match(r"^[A-ZÁÉÍÓÚÑ¿\U0001F300-\U0001FAFF]", p))


def normalizar_bloque(bloque, tablas):
    """Un bloque = lista de párrafos separados por línea en blanco.
    Devuelve markdown."""
    salida = []
    i = 0
    while i < len(bloque):
        par = bloque[i]

        # ── tabla aplastada ──
        tabla = None
        for t in tablas:
            if t["cabecera"].match(par.strip()):
                tabla = t
                break
        if tabla:
            filas = []
            j = i + 1
            while j < len(bloque):
                m = tabla["corte"].match(bloque[j].strip())
                if not m:
                    break
                resto = bloque[j].strip()[m.end():]
                # La fila puede seguir en los párrafos siguientes mientras
                # no termine en punto (o en el corte de la fila siguiente).
                k = j + 1
                while k < len(bloque) and not bloque[k].strip().endswith("."):
                    if tabla["corte"].match(bloque[k].strip()):
                        break
                    # Un título corta la fila: no es parte de la tabla.
                    if es_encabezado(bloque[k]):
                        break
                    resto += " " + bloque[k].strip()
                    k += 1
                filas.append((m.group(1), resto))
                j = k
            if filas:
                tabla_md = ["| " + " | ".join(tabla["columnas"]) + " |",
                            "|" + "|".join([" --- "] * len(tabla["columnas"])) + "|"]
                for izq, der in filas:
                    partes = partir_en_frases(der, tabla.get("columnas_derecha", 1))
                    celdas = [izq] + partes
                    while len(celdas) < len(tabla["columnas"]):
                        celdas.append("")
                    tabla_md.append("| " + " | ".join(celdas[:len(tabla["columnas"])]) + " |")
                # La tabla es un bloque: sus filas van con saltos simples,
                # no con un párrafo entre cada una.
                salida.append("\n".join(tabla_md))
                i = j
                continue

        # ── encabezado con marcador visual (🕒 👤 💡) ──
        m = MARCADOR_H2.match(par)
        if m:
            salida.append("## %s %s" % (m.group(1), m.group(2).strip()))
            i += 1
            continue

        # ── viñeta ──
        m = VIÑETA.match(par)
        if m and len(par.strip()) > 2:
            salida.append("- %s" % m.group(1).strip())
            i += 1
            continue

        # ── encabezado ──
        if es_encabezado(par):
            salida.append("### %s" % par.strip())
            i += 1
            continue

        # ── párrafo normal ──
        salida.append(par.strip())
        i += 1
    return salida


def procesar_turno(cuerpo, tablas):
    """Un turno crudo → párrafos unwrapped → markdown."""
    texto = cuerpo.replace("\r\n", "\n")
    # unwrap: se unen las líneas salvo cuando hay línea en blanco
    parrafos = []
    actual = []
    for linea in texto.split("\n"):
        if linea.strip() == "":
            if actual:
                parrafos.append(" ".join(x.strip() for x in actual).strip())
                actual = []
        else:
            actual.append(linea)
    if actual:
        parrafos.append(" ".join(x.strip() for x in actual).strip())

    parrafos = [p for p in parrafos if p]
    return normalizar_bloque(parrafos, tablas)


# ─────────────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", help="archivo .html o .txt de la transcripción")
    ap.add_argument("--autor", default="Yo", help="nombre de quien escribe")
    ap.add_argument("--ia", default="IA", help="nombre de la IA (etiqueta #G)")
    ap.add_argument("--ia2", default=None, help="nombre de la IA (etiqueta #2)")
    ap.add_argument("--salida", required=True, help="archivo .txt de salida")
    args = ap.parse_args()

    texto = a_texto_plano(args.entrada)
    turnos = partir_turnos(texto)
    if not turnos:
        sys.exit("No se encontró ningún turno. Revisá el formato de la entrada.")

    out = []
    for etiqueta, cuerpo in turnos:
        quien = nombre_turno(etiqueta, args.autor, args.ia, args.ia2)
        lineas = procesar_turno(cuerpo, TABLAS)
        if not lineas:
            continue
        out.append("@@TURN %s" % quien)
        out.append("\n\n".join(lineas))
        out.append("")

    ruta = args.salida
    if os.path.dirname(ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
    io.open(ruta, "w", encoding="utf-8").write("\n".join(out).strip() + "\n")

    print("✓ %d turnos → %s" % (len(turnos), ruta))
    print("  %d palabras" % len(" ".join(out).split()))


if __name__ == "__main__":
    main()
