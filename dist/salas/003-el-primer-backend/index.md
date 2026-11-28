# El primer backend

Una amiga nutricionista tenía un HTML que no funcionaba como sistema. Le armé un backend completo en una tarde: Next.js, Prisma, Supabase, Vercel.

*Lo que salió · 14 de mayo de 2026 · ZeroBrain*


## El proceso

El día que arrancó, el punto de partida fue una frase: *"esto no es un sistema."*

Después vinieron las decisiones, que es donde estuvo el trabajo real:

### 1. ¿Un solo programa o un modelo de programas?

La respuesta fue "programas terapéuticos" (P1, P2, P3), cada uno con su estrategia nutricional, su duración y su contenido. Esto multiplicó el modelo de datos: las recetas, los artículos y las técnicas de respiración dejan de ser globales y pasan a pertenecer a un programa.

### 2. ¿Dónde viven los datos?

La respuesta fue Supabase, por una razón concreta: **Row Level Security**. Con RLS, las reglas de "qué paciente puede ver qué" se aplican en la base de datos, no en el código de la aplicación. Si mañana el código tiene un error de autorización, la base igual no entrega el dato equivocado.

Para un sistema que guarda datos clínicos, eso no es un detalle de implementación: es parte del modelo de negocio.

### 3. ¿Qué hago con lo que no sé?

Acá está el método, y es lo único que hago:
> **Le pido a la IA una solución, y después le pregunto por qué.** Si la respuesta me convence, se queda. Si no, pregunto de nuevo.
Nunca acepté un archivo generado sin entender qué hacía. No porque me importara la sintaxis, sino porque **una línea que no entiendo es una línea que no puedo arreglar mañana.**

### 4. La corrección de rumbo

En un punto le dije a la IA que generara "un sistema completo" y me devolvió algo Huge, con fifty features. Le dije que no. La razón:

**Un sistema que hace todo no lo puede mantener nadie.** Y el objetivo mío no era que funcionara — era que **ella** pudiera entender qué pasaba dentro.

Ese fue el momento en que el proyecto dejó de ser mío y pasó a ser de ella. Y ahí empezó el trabajo de verdad.


## El resultado

Un sistema en producción, con dos vistas: la del paciente y la del nutricionista.

Lo que tiene:

- **Autenticación por magic link** con Supabase Auth, y roles (paciente / nutricionista) protegidos por middleware.
- **20+ tablas** normalizadas en Prisma, con relaciones explícitas, índices y RLS en Supabase.
- **Dashboard** con programa activo, hábitos del día, adherencia, macros calculados, notas de la nutricionista.
- **Panel del nutricionista**: pacientes, asignación de programas, recetario, artículos, modo consulta.
- **Menú semanal** por programa, **respiración guiada** con configuración flexible en JSON, **calculadoras clínicas**.
- **Desplegado en Vercel**, con deploy automático desde GitHub.

Lo que **no** tenía, y sigue siendo la lista de trabajo honesta:

- La racha de hábitos estaba hardcodeada en `0`.
- El gráfico de evolución de glucosa era una simulación calculada con restas falsas sobre el valor inicial.
- Las alertas clínicas eran un único objeto fijo en el código.

Esas tres cosas las marqué como "segunda etapa" y se lo dije a ella. El código, al menos, era honesto al respecto: los comentarios en el propio source lo decían.

> La lección: un placeholder documentado es aceptable. Un placeholder que simula ser real, no.

## El punto de partida

Una colega —nutricionista clínica— había construido con su propia IA un **HTML** para registrar comidas diarias. Se veía bien. Pero un HTML es un archivo: lo abrís y lo mirás. No guarda nada, no tiene usuarios, no hay datos de nadie.

Me dijo: *"esto no es un sistema."* Y tenía razón.

## Lo que hice

Le ofrecí el backend. Lo construí en una tarde, por chat, usando una IA para escribir el código y yo para dirigirlo.

El stack terminó siendo este, y cada decisión tiene su porqué:

| Capa | Elección | Por qué |
|---|---|---|
| Framework | Next.js 14 (App Router) | Server components y API routes en el mismo proyecto |
| Lenguaje | TypeScript estricto | Los errores aparecen antes de ejecutarse |
| Base de datos | PostgreSQL en Supabase | Auth,Row Level Security y base de datos en un solo lugar |
| ORM | Prisma 5 | Migraciones controladas y tipos automáticos |
| Hosting | Vercel | Deploy automático desde GitHub |

**Lo importante no es el stack. Es que el stack es aburrido.** Todo lo que elegí son tecnologías que la documentación ya describe, que cualquier modelo conoce bien y que se documentan solas. Eso es lo que hace que el código sea mantenible por alguien que no es programador.

## Lo que no sale de esta sala

Esta sala es la tercera del mapa. La cuarta es donde el proyecto se complicó, y es más interesante que esta.
