# El proceso

El trabajo real fueron las preguntas, no la configuración.

## 1. ¿Por qué dos emails por hora?

Leí la documentación en vez de adivinar. La respuesta fue bastante menos dramática de lo que temía: el límite era **por hora, no por día**, y el servicio por defecto solo entregaba a direcciones del equipo.

Ahí apareció el dato que me hizo aceptar la solución: desde el 3 de junio de 2026, los proyectos nuevos del plan Free **no pueden personalizar las plantillas de email** mientras usen el SMTP por defecto. Con SMTP custom, esa restricción se levanta.

O sea: el servicio de prueba no era solo lento. Era **limitado en capacidades** que yo necesitaba.

## 2. El código o el enlace

El sistema pedía un código de 6 dígitos, pero el email llegaba con un link. Parecía un bug; era una decisión de configuración.

En Supabase, lo que el usuario recibe depende de **la plantilla**, no del código de la app:

- Si la plantilla contiene `{{ .ConfirmationURL }}` → llega un link.
- Si contiene `{{ .Token }}` → llega el código de 6 dígitos.

Sumado a un detalle que no había considerado: **los escáneres de correo corporativo abren los links automáticamente** para verificar malware, y eso consume el magic link. El síntoma clásico es *"el link expiró"* cuando nadie lo usó.

Con un código de 6 dígitos, ese problema desaparece: al link no le importa que un escáner lo abra.

**Códigos sobre links. Siempre.** Para cualquier app donde entren personas reales.

## 3. ¿Dónde termina el dominio?

Acá fue donde más me equivoqué al principio. Pensé que el traspaso de proyecto era "mover unos registros DNS". No.

Hay **seis capas**, y cada una tiene su propio mecanismo:

| Capa | Mecanismo |
|---|---|
| Dominio | Registro a nombre de la Persona (registrador) |
| Resend | Invitarlo como Admin del equipo, o mover el dominio con un TXT de prueba |
| Supabase | Transfer de proyecto **entre organizaciones** (y Free → Free está bloqueado) |
| Vercel | Invitarlo al team |
| GitHub | Transfer del repositorio |
| Secretos | Recrear las variables de entorno en el proyecto nuevo |

**La que duele es Supabase**, y por una razón que no es técnica: los proyectos pertenecen a *organizaciones*, no a cuentas personales. Y si la organización está en plan Free, **no se puede transferir a otra Free.**

Por eso lo hice antes de que entraran datos reales de pacientes. Con datos de prueba, es un trámite. Con fichas de pacientes reales, es un problema legal.

## 4. La lección que se me va a quedar

> Todo lo que parece un problema de configuración es, en realidad, una pregunta de **propiedad**. "Quién tiene la clave", "quién tiene el dominio", "quién tiene los datos". Se responde antes de escribir una línea de código.
