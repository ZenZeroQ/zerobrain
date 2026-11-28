# El resultado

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
