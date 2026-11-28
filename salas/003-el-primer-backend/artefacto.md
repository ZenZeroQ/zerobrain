# El resultado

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
