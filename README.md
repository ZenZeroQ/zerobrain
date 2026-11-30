<<<<<<< HEAD
# ZeroBrain

> Cerebro cero. Todo lo demás, lo aprendí con IA.

Un laberinto de salas. Cada sala documenta **una conversación con una IA** y **el artefacto que salió de ella**. El recorrido es cronológico: es un mapa de cómo una persona sin idea de programación terminó construyendo cosas.

- **Sitio en producción:** https://zerobrain.zenzori.cl
- **Generador:** `build.py` — Python 3.8+, **cero dependencias** (nada de `pip install`)
- **Salida:** `dist/` — HTML estático, **cero JavaScript**
- **Para IAs:** además de HTML, cada página tiene un gemelo `.md`, más `llms.txt`, `llms-full.txt` y `laberinto.svg`

---

## 1. Construir el sitio

Un solo comando:

```bash
cd zerobrain
python3 build.py
```

Eso regenera `dist/` desde cero (borra lo anterior y lo vuelve a crear). Verás:

```
✓ 4 salas generadas en dist/
   · 001-tres-anos-de-java  (fracaso, 2023-06-01)
   · 002-el-primer-backend  (proyecto, 2026-05-14)
   · 003-el-pdf-de-once-paginas  (proceso, 2026-10-05)
   · 004-hola-desde-mi-propio-correo  (proyecto, 2026-11-26)
✓ llms.txt · llms-full.txt · laberinto.svg · sitemap.xml · robots.txt · _headers
  Sirve dist/ con cualquier hosting estático.
```

### Ver el resultado antes de publicarlo

```bash
python3 -m http.server 8899 --directory dist
```

Después abre <http://localhost:8899> en el navegador. Para cerrar el servidor, presiona `Ctrl+C` en la terminal donde lo estás corriendo.

> **No abras `dist/index.html` haciendo doble clic.** Al abrirlo como archivo local (`file://`) las rutas de los links pueden fallar. Siempre míralo por el servidor local.

---

## 2. Agregar una sala

Son tres pasos. Lo importante: **el orden en el laberinto no lo decides tú, lo decide la fecha.**

### Paso 1 — Crear el archivo de la sala

En `salas/`, crea un archivo Markdown. El nombre del archivo **es** la dirección web, así que conviene numerarlo para que el orden del mapa sea legible:

```
salas/005-mi-sala-nueva.md
```

Reglas del nombre: solo minúsculas, números y guiones. Sin tildes, sin espacios, sin mayúsculas. Ejemplos válidos: `005-mi-sala-nueva`, `006-el-bucle`, `007-post-1`.

### Paso 2 — Escribir el frontmatter

Todo archivo de sala empieza con un bloque `---` ... `---` que le dice al generador qué es:

```markdown
---
titulo: Mi sala nueva
tipo: proyecto
fecha: 2026-12-15
resumen: "Una frase autocontenida que una IA pueda citar sin abrir la página."
tags: [ia, nextjs]
---

El cuerpo del archivo va aquí. Esto es lo que aparece si abres el `.md` directo.
```

**Los campos y qué hacen:**

| Campo | Obligatorio | Qué es |
|---|---|---|
| `titulo` | sí | El nombre visible de la sala. |
| `tipo` | sí | Debe coincidir **exactamente** con la clave de un ala: `proceso`, `proyecto`, `escritura` o `fracaso`. Define el color de la sala en el mapa. |
| `fecha` | sí | Formato `AAAA-MM-DD`. **El orden cronológico del laberinto sale de acá.** Dos salas con la misma fecha se ordenan por nombre de archivo. |
| `resumen` | sí | Una o dos frases. Aparece en el índice del hub, en `llms.txt` y en la cabecera de la sala. **Escríbelo como si nadie más lo va a leer**: es lo que las IAs van a citar. |
| `tags` | no | Lista: `tags: [a, b, c]`. Se muestran como etiquetas. |
| `proceso` | no | `proceso.md` — el bloque "El proceso" de la sala. |
| `artefacto` | no | `artefacto.md` — el bloque "El resultado" de la sala. |
| `transcripcion` | no | Un `.txt` con la conversación cruda. Genera una página de diálogo aparte. Ver abajo. |
| `ia` | no | El nombre de la IA de la sala (`ia: Gemini`). Se usa para distinguir visualmente quién habla en la transcripción. |
| `original` | no | La URL donde vive el original de la transcripción, si existe. Se muestra como enlace al pie. |
| `autor` | no | Si lo ponés, pisa el autor del sitio para esa sala. |

> **Tip:** las comillas en `resumen` son obligatorias si el texto tiene dos puntos, comas o `:`. Si da error al construir, es casi siempre esto.

### Paso 3 — (Opcional) Los dos bloques: proceso y artefacto

Esta es la parte que hace que una sala sea una sala. La sala tiene **dos caras**:

- **El proceso** → la conversación, las decisiones, los callejones sin salida.
- **El resultado** → el artefacto que salió.

Crea una carpeta con el mismo nombre del archivo, sin la extensión:

```
salas/005-mi-sala-nueva/
    proceso.md
    artefacto.md
```

Y en el frontmatter los apuntas:

```markdown
proceso: proceso.md
artefacto: artefacto.md
```

En esos archivos escribes Markdown normal. Si el archivo arranca con un `# Título` propio, **se descarta** (la plantilla ya pone el encabezado del bloque).

Si no creas esos archivos, la sala se publica igual, con una sola cara.

### Paso 4 — (Opcional) La transcripción completa

Si la conversación es demasiado larga para resumir (y muchas lo son), podés dejar el original entero. La página de la sala queda con el resumen, y el texto crudo va a su propia página.

El archivo es un `.txt` con este formato:

```
@@TURN Daniel
Lo que dijo, en párrafos.

@@TURN Gemini
Lo que respondió, en párrafos.
```

Y en el frontmatter:

```yaml
ia: Gemini
transcripcion: transcripcion.txt
original: https://ejemplo.cl/obra.html
```

El generador arma la página `/salas/<slug>/transcripcion/`, con el texto de un lado y el de otro, alternando el color según quién habla. También genera el gemelo `.md` de esa página, y la transcripción entera se incluye en `llms-full.txt`.

#### Importar una transcripción que ya tenés

Si la conversación la tenés copiada de un chat (en HTML o en texto plano), hay una herramienta que hace la conversión:

```bash
python3 tools/importar-transcripcion.py mi-obra.html \
    --autor "Daniel" --ia "Gemini" \
    --salida salas/002-mi-sala/transcripcion.txt
```

Rehace la estructura que el copiado aplastó: separa los turnos, deshace los saltos de línea, reconoce encabezados y viñetas, y reconstruye las tablas. **No cambia una palabra**: solo devuelve la forma.

Si tu conversación tiene tablas que no reconoce, se agregan al final de `tools/importar-transcripcion.py`, en la lista `TABLAS`.

### Paso 5 — Construir y verificar

```bash
python3 build.py
```

Y mira el resultado en <http://localhost:8899/salas/005-mi-sala-nueva/>.

---

## 3. Formas de escribir (Markdown)

El generador entiende un subconjunto acotado de Markdown, suficiente para escribir sin pelearse:

- `# Título`, `## Subtítulo`, `### Subtítulo`
- **negrita**, *cursiva*, `código`
- Listas con `-` y numeradas con `1.`
- > cita en bloque
- `| tabla | con | columnas |`
- ``` bloque de código ```
- [enlace](https://ejemplo.cl)

Y un par de extras que **no** son Markdown estándar pero existen en este proyecto:

```markdown
<!-- cita:El texto que se quiere destacar como cita de la conversación.-->
```

Se renderiza como un bloque citado con barra lateral.

Si necesitas algo que no esté en esta lista, probablemente se renderice como texto plano. No rompe nada, pero conviene revisarlo.

---

## 4. Qué hay en cada carpeta

```
zerobrain/
├── build.py            El generador. Todo el sitio sale de acá.
├── config.json         Título, lema, URL del sitio y las 4 alas (colores).
├── plantillas/         Los templates del sitio.
│   ├── base.html          El shell del hub.
│   ├── sala.html          El shell de cada sala.
│   └── estilo.css         Todo el diseño.
├── salas/              ← ACÁ VIVE EL CONTENIDO.
│   ├── 001-....md        Una sala (con su frontmatter).
│   └── 001-.../          Sus caras: proceso.md, artefacto.md, transcripcion.txt
├── tools/              Utilidades.
│   └── importar-transcripcion.py   Convierte un chat copiado al formato del sitio.
├── capturas/           Capturas de pantalla del prototipo.
└── dist/               El sitio generado. Esto es lo que se sube al hosting.
```

**Regla de oro:** casi todo lo que vas a cambiar está en `salas/` o en `config.json`. `build.py` casi nunca se toca.

---

## 5. Personalizar el sitio

Todo esto vive en `config.json`:

```json
{
  "sitio": {
    "titulo": "ZeroBrain",
    "kicker": "Un laberinto de cosas que aprendí con IA",
    "lema": "Cerebro cero. Todo lo demás, lo aprendí con IA.",
    "bajada": "Empecé sin saber casi nada de programación...",
    "descripcion": "ZeroBrain es un laberinto de salas...",
    "base_url": "https://zerobrain.zenzori.cl",
    "autor": ""
  },
  "alas": [ ... ]
}
```

- `base_url` **tiene que terminar sin barra** y ser la URL real. Se usa en el sitemap, en `llms.txt` y en los links absolutos.
- `autor` si lo rellenás, aparece en los metadatos.
- `mapa.por_fila` cuántas salas entran por fila en el mapa. `null` = automático.

### Agregar un ala nueva

Las alas son las categorías del mapa. Hay 4 de fábrica:

| Clave | Nombre | Color | Para qué |
|---|---|---|---|
| `proceso` | El proceso | ámbar | Las conversaciones, las decisiones. |
| `proyecto` | Lo que salió | verde | Cosas que quedaron funcionando. |
| `escritura` | Lo escrito | lavanda | Cuentos, ensayos, textos. |
| `fracaso` | Lo que no salió | rosa | Callejones sin salida. |

Para agregar una quinta (por ejemplo `viajes`), agrega un bloque más en `"alas"`:

```json
{
  "clave": "viajes",
  "nombre": "Lo que viajé",
  "color": "#6aa9c9",
  "descripcion": "Sitios, rutas y cosas vistas, armadas con ayuda de una IA."
}
```

Y luego usa `tipo: viajes` en las salas de esa categoría. El color acepta cualquier hex de 6 caracteres.

---

## 6. Desplegar

`dist/` es HTML estático puro. Sirve en cualquier hosting: Netlify, Cloudflare Pages, Vercel, GitHub Pages, o incluso un bucket en un servidor propio.

### Opción A — Netlify (recomendada si ya lo tenés ahí)

Netlify trae Python preinstalado, así que **el build se hace solo en la nube**. Vos solo subís código.

En la raíz del proyecto hay un `netlify.toml` que ya viene listo:

```toml
[build]
  command = "python3 build.py"
  publish = "dist"
  environment = { PYTHON_VERSION = "3.12" }
```

Si lo tenés en la interfaz de Netlify en vez del archivo, es lo mismo:

1. **Site configuration → Build & deploy → Build settings**
   - **Build command:** `python3 build.py`
   - **Publish directory:** `dist`
   - **Base directory:** vacío (si el repo es solo ZeroBrain) o `zerobrain` (si el repo tiene subcarpetas y ZeroBrain vive en una)
2. **Site configuration → Build & deploy → Continuous deployment**
   - **Production branch:** la rama que hoy publica (típicamente `main`)
   - Cualquier otra rama genera un **Deploy Preview** automático: una URL donde se ve el sitio sin tocar producción. Es el lugar ideal para revisar antes de mergear.
3. **Site configuration → Domain management** → agregás `zerobrain.zenzori.cl`.

Con esta opción, `dist/` **no se sube a Git** (está en el `.gitignore`): Netlify lo genera en cada despliegue. Tu flujo queda en un solo paso — escribís el `.md`, hacés commit, push, y listo.

### Opción B — Cloudflare Pages

1. **Workers & Pages → Create → Pages → Connect to Git**.
2. **Framework preset:** `None`
3. **Build command:** `python3 build.py`
4. **Build output directory:** `dist`
5. **Environment variable:** `PYTHON_VERSION` = `3.12`
6. **Save and Deploy**, y después el dominio en *Custom domains*.

### Opción C — Netlify publicando `dist/` ya construido

Si preferís que el build lo corras vos:

1. En `.gitignore`, borrá la línea `dist/`.
2. **Build command:** vacío. **Publish directory:** `dist`.
3. Cada vez que agregás una sala: escribís el `.md`, corrés `python3 build.py`, y subís **la carpeta `dist/`** también. Subir solo el `.md` no cambia nada en la web.

### Opción D — Vercel

Vercel necesita Node para construir. Crea un `package.json` en la raíz:

```json
{
  "name": "zerobrain",
  "private": true,
  "scripts": {
    "build": "python3 build.py",
    "outputDirectory": "dist"
  }
}
```

Y en Vercel: Framework → **Other**, Build command `python3 build.py`, Output directory `dist`.

> ⚠️ **El plan Hobby de Vercel solo permite uso personal o no comercial.** No lo uses para `zerodev.zenzori.cl` ni para un sitio que ofrece servicios. Netlify y Cloudflare sí permiten uso comercial en el plan gratuito.

> En Vercel puede hacer falta fijar la versión de Python con `PYTHON_VERSION=3.12` en las variables de entorno.

---

## 7. Los archivos para IAs

No es un adorno: el sitio está diseñado para que las IAs lo lean bien. Por eso no hay ni una línea de JavaScript (3 de cada 4 asistentes no ejecutan JS cuando leen una página en vivo).

| Archivo | Qué es |
|---|---|
| `/llms.txt` | El índice del sitio, en texto plano. Le dice a una IA qué hay y dónde. |
| `/llms-full.txt` | Todo el contenido del sitio en un solo archivo de texto. |
| `/salas/<slug>/index.md` | El gemelo Markdown de cada sala. ~25× menos tokens que el HTML. |
| `/index.md` | El gemelo Markdown del hub. |
| `/laberinto.svg` | El mapa. SVG = texto, se puede leer igual que un documento. |
| `/sitemap.xml` | Para buscadores. |
| `/_headers` | Cabeceras HTTP de Cloudflare Pages (tipos de contenido correctos para `.md` y `.txt`). |

En el `<head>` de cada página hay un `<link rel="alternate" type="text/markdown">` que apunta al gemelo, para que una IA que llega por el HTML sepa que existe la versión ligera.

---

## 8. Checklist antes de publicar

- [ ] `python3 build.py` corre sin errores
- [ ] `http://localhost:8899` se ve bien
- [ ] Las salas nuevas aparecen en el mapa y en el índice
- [ ] `base_url` en `config.json` es la URL correcta
- [ ] Ninguna sala menciona datos de terceros sin filtrar (nombres, correos, datos clínicos)
- [ ] La carpeta `dist/` está subida al hosting

---

## 9. Problemas frecuentes

**"No such file or directory" o error al construir**
Ruta equivocada. `build.py` tiene que ejecutarse desde la carpeta del proyecto:
```bash
cd zerobrain && python3 build.py
```

**La sala nueva no aparece**
Revisa, en este orden:
1. ¿El archivo está en `salas/` y termina en `.md`?
2. ¿El nombre solo tiene minúsculas, números y guiones?
3. ¿El frontmatter tiene `---` al principio y al final?
4. ¿El campo `tipo` coincide con una clave de `config.json`?
5. ¿La fecha está en formato `AAAA-MM-DD`?

**Error de sintaxis en el `resumen`**
Ponlo entre comillas: `resumen: "El texto completo: con dos puntos."`

**El mapa se ve cortado o las etiquetas no entran**
Ajustá cuántas salas van por fila. En `config.json`:

```json
"mapa": {
  "por_fila": 3
}
```

Con `null` (o sin la sección) el generador lo decide solo: 3 por fila mientras sean pocas salas, 4 cuando haya más de 12. Si lo fijás, se respeta siempre.

**Los links del mapa no funcionan al abrir el HTML local**
Es el problema del `file://`. Usá el servidor local, no doble clic.

---

## 10. La regla de oro del proyecto

> El contenido va en `salas/`. El generador no se toca salvo que algo esté roto de verdad.

Cada vez que agregás una sala, tocás **un solo archivo nuevo** y corrés **un solo comando**. Ese es todo el flujo.
=======
This is a [Next.js](https://nextjs.org) project bootstrapped with [`create-next-app`](https://nextjs.org/docs/app/api-reference/cli/create-next-app).

## Getting Started

First, run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
# or
bun dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.
>>>>>>> main
