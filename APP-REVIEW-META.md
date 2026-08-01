# App Review de Meta — Agente Cercos (Messenger + Instagram)

Guía para pasar la revisión y que el bot atienda al **público general** (no solo a roles/testers).
El envío se hace desde **developers.facebook.com → tu app → Revisión de la app**.

## Datos de la app
- **App:** Agente Cercos — ID `1535437128335817` — tipo Negocios — modo **Activo**
- **Página FB:** Cercosdeseguridad.cl (`1052857051244571`)
- **Instagram:** @cercosdeseguridad.cl (`17841440369847825`)
- **Integración a revisar:** Instagram + Messenger vía **Facebook login** (Página). *(NO la de "inicio de
  sesión de Instagram", que es otra app y no la usamos.)*

---

## 1. Prerrequisitos (revisar ANTES de enviar)
- [x] App en modo **Activo** (Live)
- [ ] **Verificación del negocio** aprobada → Business Settings → *Seguridad e identidad / Centro de
      seguridad*. (Estaba "en revisión"; confirmar que ya diga **Verificado**.)
- [ ] **Política de privacidad** publicada y su URL cargada en *Configuración de la app → Básica*.
- [ ] **Ícono** de la app (1024×1024) y **categoría** completos en *Básica*.
- [ ] Los permisos agregados como casos de uso en *Revisión de la app*.

---

## 2. Permisos a solicitar (Acceso Avanzado) + descripción para pegar

### `pages_messaging`
> Operamos un asistente de atención al cliente en Facebook Messenger para la página
> "Cercosdeseguridad.cl", empresa que vende cercos perimetrales. Cuando un cliente escribe a la
> página, la app recibe el mensaje por webhook, genera una respuesta (responde consultas de producto,
> entrega cotizaciones de precios y coordina el contacto con un ejecutivo) y la envía de vuelta por
> Messenger. Solo respondemos conversaciones iniciadas por el cliente.

### `instagram_manage_messages`
> Atendemos los mensajes directos de la cuenta de Instagram @cercosdeseguridad.cl. Cuando un cliente
> envía un DM, la app lo recibe por webhook y responde con información de productos, cotizaciones de
> cercos y coordinación de contacto. Solo respondemos DMs iniciados por el cliente, dentro de la
> ventana de 24 horas de la plataforma.

### `instagram_basic`
> Lo usamos para identificar la cuenta profesional de Instagram vinculada (@cercosdeseguridad.cl) y
> asociar correctamente los mensajes entrantes y salientes a esa cuenta al operar el asistente.

### `pages_manage_metadata`
> Lo usamos para suscribir la página al webhook de mensajería (campo `messages`) y así recibir los
> mensajes entrantes que el asistente responde.

---

## 3. Guion del video (screencast obligatorio)
Meta exige un video mostrando **cada permiso en uso** con una cuenta que **NO sea admin** de la app
(demuestra el caso público). Graba pantalla con narración o subtítulos:

1. Muestra la app en el dashboard: nombre "Agente Cercos" y **Modo: Activo**.
2. **Messenger:** desde una cuenta de Facebook de prueba (sin rol de admin), escribe a la página
   "Cercosdeseguridad.cl": *"Hola, quiero cotizar un cerco de 100 metros de 1,8 m"*. Muestra la
   **respuesta automática** del bot con la cotización.
3. **Instagram:** desde una cuenta de prueba, envía un DM a @cercosdeseguridad.cl con la misma
   consulta. Muestra la **respuesta**.
4. Muestra que el bot **pide el teléfono** y dice que un ejecutivo continuará (derivación del lead).
5. En pantalla o narración, indica qué permiso permite cada paso (recibir/responder mensajes).

Duración sugerida: 1–3 min. Sube el archivo o un enlace no listado de YouTube/Drive.

---

## 4. Instrucciones para el revisor (pegar en el campo de test)
> Para probar el asistente: envíe un mensaje por Messenger a la página de Facebook
> "Cercosdeseguridad.cl", o un DM a la cuenta de Instagram @cercosdeseguridad.cl, preguntando por una
> cotización de cerco (por ejemplo "100 metros de 1,8 m"). El asistente responde automáticamente con
> una cotización de precios y solicita datos de contacto para que un ejecutivo continúe. Todas las
> respuestas se generan solo ante mensajes iniciados por el usuario.

*(Si Meta pide credenciales de prueba, crea una cuenta de test y entrégalas aquí.)*

---

## 5. Política de privacidad (requisito bloqueante)
Debe existir una página pública (ej. `https://cercosdeseguridad.cl/privacidad`) que cubra:
- **Qué datos se recogen:** nombre, teléfono, ciudad y el contenido de los mensajes del cliente.
- **Para qué:** atender consultas, entregar cotizaciones y coordinar la venta de cercos.
- **Con quién se comparten:** con el CRM interno (Kommo) y el equipo de ventas de CDS.
- **Cómo contactar / solicitar borrado:** un correo de contacto (Ventas@cercosdeseguridad.cl).

---

## Orden sugerido
1. Confirmar verificación del negocio (aprobada).
2. Publicar la política de privacidad y cargar su URL en *Básica*.
3. Grabar el video.
4. En *Revisión de la app*, agregar los 4 permisos, pegar las descripciones (secc. 2), adjuntar el
   video y las instrucciones del revisor (secc. 4).
5. Enviar. La revisión suele tardar días hábiles; responden por correo/notificaciones.
