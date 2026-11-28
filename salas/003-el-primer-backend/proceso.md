# El proceso

El día que arrancó, el punto de partida fue una frase: *"esto no es un sistema."*

Después vinieron las decisiones, que es donde estuvo el trabajo real:

### 1. ¿Un solo programa o un modelo de programas?

La respuesta fue "programas terapéuticos" (P1, P2, P3), cada uno con su estrategia nutricional, su duración y su contenido. Esto multiplicó el modelo de datos: las recetas, los artículos y las técnicas de respiración dejan de ser globales y pasan a pertenecer a un programa.

### 2. ¿Dónde viven los datos?

La respuesta fue Supabase, por una razón concreta: **Row Level Security**. Con RLS, las reglas de "qué paciente puede ver qué" se aplican en la base de datos, no en el código de la aplicación. Si mañana el código tiene un error de autorización, la base igual no entrega el dato equivocado.

Para un sistema que guarda datos clínicos, eso no es un detalle de implementación: es parte del modelo de negocio.

### 3. ¿Qué hago con lo que no sé?

Acá está el método, y es lo único que hago:

<!-- cita:**Le pido a la IA una solución, y después le pregunto por qué.** Si la respuesta me convence, se queda. Si no, pregunto de nuevo.-->

Nunca acepté un archivo generado sin entender qué hacía. No porque me importara la sintaxis, sino porque **una línea que no entiendo es una línea que no puedo arreglar mañana.**

### 4. La corrección de rumbo

En un punto le dije a la IA que generara "un sistema completo" y me devolvió algo Huge, con fifty features. Le dije que no. La razón:

**Un sistema que hace todo no lo puede mantener nadie.** Y el objetivo mío no era que funcionara — era que **ella** pudiera entender qué pasaba dentro.

Ese fue el momento en que el proyecto dejó de ser mío y pasó a ser de ella. Y ahí empezó el trabajo de verdad.
