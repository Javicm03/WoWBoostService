# Desarrollo, despliegue y demostración

## Desarrollo local

Para los requisitos y comandos de arranque de Nuxt, FastAPI y el servidor MCP, sigue la sección **Configuración y arranque local** del [README](../README.md). Los tres procesos deben estar activos para probar el flujo completo del chat.

## Despliegue en un proveedor

La aplicación consta de tres procesos independientes: frontend Nuxt, API FastAPI y servidor MCP FastMCP. El proveedor elegido debe admitir Node.js y procesos Python persistentes, además de permitir que la API llegue al MCP por una red privada.

- Configura `NUXT_PUBLIC_API_BASE` con la URL pública de la API y `FRONTEND_ORIGIN` con el origen exacto del frontend.
- Configura `MCP_SERVER_URL` con la URL interna del MCP, incluido `/mcp`. El servidor debe escuchar en una interfaz accesible desde la API, pero no se debe exponer públicamente: este prototipo no incorpora autenticación para el MCP.
- Guarda `OPENROUTER_API_KEY` y las credenciales SMTP en el gestor de secretos del proveedor, nunca en el frontend ni en el repositorio. Langfuse es opcional.
- El archivo `backend/data/leads.jsonl` necesita almacenamiento persistente si se quiere conservar entre reinicios. No es adecuado para varias instancias ni sustituye una base de datos.
- Antes de tratar datos reales o aceptar tráfico público, añade autenticación/autorización, límites de uso, retención y borrado de datos, y almacenamiento seguro.

## Guion para grabar una demostración (2–3 minutos)

1. Presenta Azeroth Boosters como un prototipo académico: catálogo informativo y solicitudes sujetas a revisión humana, sin pagos ni reservas.
2. Pregunta por ayuda para completar una mazmorra en EU y con un presupuesto concreto. Muestra cómo el asistente consulta el catálogo y pregunta solo por los datos que faltan.
3. Completa los datos de ejemplo y pide avanzar. Enseña el borrador local pendiente de revisión humana; aclara que no confirma precio, disponibilidad ni reserva.
4. Si está configurado Langfuse, muestra una traza generada con datos ficticios. También puedes mostrar el formulario de contacto de un booster y su confirmación por correo.

No uses datos personales, contraseñas, códigos de autenticación ni credenciales reales durante la grabación. El repositorio incluye el producto y este guion, no una grabación ni una publicación en un proveedor.
