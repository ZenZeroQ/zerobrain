---
titulo: El primer backend
tipo: proyecto
fecha: 2026-05-14
resumen: "Una amiga nutricionista tenía un HTML que no funcionaba como sistema. Le armé un backend completo en una tarde: Next.js, Prisma, Supabase, Vercel."
tags: [nextjs, supabase, prisma, postgres, vercel]
proceso: proceso.md
artefacto: artefacto.md
---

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
