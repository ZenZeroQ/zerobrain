---
titulo: Hola, desde mi propio correo
tipo: proyecto
fecha: 2026-11-26
resumen: "El sistema de Nutrir enviaba los códigos de acceso con el SMTP por defecto de Supabase: dos emails por hora. Monté un servicio propio con Resend, mi dominio y Cloudflare."
tags: [email, resend, cloudflare, dns, supabase]
proceso: proceso.md
artefacto: artefacto.md
---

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
