# Despliegue y guion de demostración

## Despliegue local con Docker

1. Crea `.env` desde `.env.example` y añade `OPENROUTER_API_KEY`.
2. Desde la raíz, ejecuta `docker compose up --build`.
3. Abre `http://localhost:3000`; comprueba el estado en `http://localhost:8000/api/health`.
4. Para ver trazas, añade `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` y `LANGFUSE_BASE_URL` a `.env` y reinicia los contenedores. Usa `LANGFUSE_TRACING_ENVIRONMENT=development` en local y cambia a `production` en el despliegue.

## Publicación en servicios cloud

La solución está separada en tres contenedores: frontend Nuxt, API FastAPI y servidor MCP FastMCP. Una opción de despliegue es publicar API y MCP desde `backend/Dockerfile` (con comandos/puertos distintos) en Render/Railway y el frontend desde `frontend/Dockerfile` en un proveedor de contenedores o mediante Vercel. Define `NUXT_PUBLIC_API_BASE` con la URL pública de la API, `FRONTEND_ORIGIN` con el dominio del frontend y `MCP_SERVER_URL` con la URL del servidor MCP. Configura OpenRouter y Langfuse desde el gestor de secretos del proveedor. No incluyas claves en el frontend.

El JSONL local es efímero en buena parte de los hosts gratuitos. Para conservar solicitudes hay que montar un volumen persistente o sustituir la herramienta por una base de datos. No despliegues con datos reales hasta añadir autenticación y una política de privacidad/retención.

## Guion para grabar un vídeo (2–3 minutos)

1. Presenta el caso: el asistente ayuda a identificar el servicio y prepara una solicitud, sin realizar una compra.
2. Pregunta: «Quiero que me completen una mazmorra estándar; juego en EU y puedo gastar 20 €». Enseña cómo el agente recupera el precio orientativo del catálogo y pregunta lo que falta.
3. Responde las aclaraciones. Cuando el servicio y los datos básicos estén claros, el agente registra automáticamente la solicitud como borrador pendiente de revisión humana.
4. Enseña el aviso de revisión humana y el registro `pending_human_review` (usa una solicitud ficticia).
5. Prueba un dato que no figure en los documentos y señala que el agente debe dejarlo para confirmación humana.
6. Enseña una traza de Langfuse con llamadas al modelo y herramientas. Usa nombres de prueba, nunca datos personales.

El vídeo se graba después de configurar la clave y arrancar el sistema. El repositorio incluye el producto y el guion, pero no contiene una grabación ni una publicación cloud.
