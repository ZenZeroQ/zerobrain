# Hola, desde mi propio correo

El sistema de Nutrir enviaba los códigos de acceso con el SMTP por defecto de Supabase: dos emails por hora. Monté un servicio propio con Resend, mi dominio y Cloudflare.

*Lo que salió · 26 de noviembre de 2026 · ZeroBrain*


## El proceso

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


## El resultado

Un sistema de correo que funciona, en un dominio propio, con una separación limpia.

```
zenzori.cl  (raíz)          →  MI correo personal
├── MX  @          → route1/2/3.mx.cloudflare.net     [recibir]
├── TXT @          → v=spf1 include:_spf.mx.cloudflare.net include:smtp2go ~all
├── TXT cf2024-1._domainkey → DKIM de Cloudflare
└── TXT _dmarc     → política DMARC

mail.zenzori.cl  (subdominio) →  NUTRIR
├── MX  send.mail  → feedback-smtp.us-east-1.amazonses.com
├── TXT send.mail  → v=spf1 include:amazonses.com ~all
└── TXT resend._domainkey.mail → DKIM de Resend
```

En operación:

- `noreply@mail.zenzori.cl` → los códigos de acceso de Nutrir, desde el dominio correcto, con SPF y DKIM pasando.
- `contacto@zenzori.cl` → mi Gmail, por Cloudflare Email Routing.
- Plantilla de email propia, en español, con la marca — cosa que el plan Free no permite con el SMTP por defecto.
- Límite de envío subido a lo que corresponde, no a 2 por hora.

## Lo que quedó sin hacer

- **Responder desde `contacto@zenzori.cl`**: con Email Routing no se puede; hace falta SMTP2GO configurado como remitente en Gmail. Está anotado, no implementado.
- **El catch-all quedó en "Drop" y deshabilitado.** A propósito: activar el reenvío total convierte el dominio en un imán de spam, y peor todavía si además está enviando correo.

## La idea que me dejó más tranquilo

El traspaso del proyecto completo, cuando llegue, son **seis pasos mecánicos y ninguno nuevo.** Dominio, equipo de Resend, organización de Supabase, team de Vercel, repo de GitHub, variables de entorno.

Eso se puede documentar en una página y se puede entregar. **Un proyecto que se puede entregar, en realidad se entregó.**

## El problema, en una línea

Los pacientes entraban con un código de 6 dígitos. Ese código lo mandaba Supabase, con su servicio de correo de prueba: **dos emails por hora, y solo a direcciones del equipo.**

Con dos pacientes probando a la vez, el sistema se caía.

## La decisión

Dos servicios, dos responsabilidades, separadas:

| Necesidad | Servicio | Por qué ese |
|---|---|---|
| **Enviar** los códigos de Nutrir | **Resend** vía SMTP custom | Configuración por API key, plantillas propias, límite ajustable |
| **Recibir** en mi propia dirección | **Cloudflare Email Routing** | Gratis, sin código, reenvía a mi Gmail |
| **Enviar** desde mi dominio | **SMTP2GO** (free) | DKIM y SPF automáticos, para que los replies no salgan desde mi Gmail pelado |

## La arquitectura (que es la parte que me costó)

Todo el ruido venía de una misma pregunta: **¿dónde va cada registro DNS?**

La respuesta resultó ser la idea más útil de esta sala:

```
zenzori.cl        →  raíz:  MI correo (recibir + enviar)
mail.zenzori.cl   →  subdominio:  NUTRIR (solo enviar)
```

Resend envía en `mail.zenzori.cl`, así que sus registros viven en `send.mail.zenzori.cl`. Cloudflare Email Routing toma los MX de la **raíz**. Hostnames distintos, cero conflicto.

**Y una trampa que casi me muerde:** cada dominio admite **un solo registro `v=spf1`**. Cloudflare quería poner el suyo y SMTP2GO el suyo, y si publicabas dos, el SPF da error permanente. Se fusionan en uno:

```
v=spf1 include:_spf.mx.cloudflare.net include:<smtp2go> ~all
```

## El bonus que no esperaba

Al montar el correo descubrí algo que no buscaba: que **casi ninguna IA ejecuta JavaScript** al leer una página. De hecho, en una auditoría de 300 de los sitios más citados por asistentes, casi el 20% de los fetches HTTP planos devolvieron una página vacía.

Si tenés un sitio pensado para que las IAs lo lean, el HTML tiene que traer el contenido **ya renderizado en la respuesta**, no generado en el navegador.

Esto —que es un sitio sobre cómo la IA me enseñó a programar— terminó siendo, él mismo, un sitio legible por IA. El círculo cerró solo.

## Y el modelo de las salas

Esta es la sala donde se decidió qué es una sala en ZeroBrain: **una conversación y el artefacto que salió de ella.** No una lista de cosas que hice, ni un diario. La unidad es la **transformación**.
