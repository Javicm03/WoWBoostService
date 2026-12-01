# Azeroth Boosters

Prototipo académico para **WoW Forever**. Reúne un catálogo de servicios, perfiles de boosters y un asistente conversacional que ayuda a preparar solicitudes para revisión humana.

> La empresa y los servicios son ficticios. Los precios que aparecen en la documentación son referencias públicas de terceros, no tarifas propias. La aplicación no cobra, no reserva servicios ni necesita acceso a la cuenta del jugador.

## Qué incluye

- **Inicio (`/`)**: presentación, servicios destacados y acceso al asistente.
- **Servicios (`/servicios`)**: catálogo visual de servicios y acceso al chat para consultar cada opción.
- **Boosters (`/boosters`)**: perfiles del equipo y formulario para enviar una consulta por correo.
- **Privacidad (`/privacidad`)**: información sobre el uso de datos del prototipo.
- **Asistente**: conversa en lenguaje natural, consulta documentación local y recopila objetivo, presupuesto, región, modalidad y contacto. Cuando la solicitud está clara, deja un borrador para revisión humana. Solo envía un resumen por correo al equipo si el usuario lo autoriza expresamente.

El formulario de contacto de un booster es un flujo separado: envía la consulta al correo del equipo y, si el servidor de correo lo permite, una confirmación al cliente. No crea una reserva ni confirma precio o disponibilidad.

## Cómo funciona

```mermaid
flowchart LR
  B[Navegador] --> W[Nuxt 3]
  W -->|/api/chat y /api/boosters/contact| A[FastAPI]
  A --> G[DeepAgents]
  G --> O[OpenRouter]
  G --> R[RAG local: Markdown + TF-IDF]
  G <-->|Streamable HTTP| M[Servidor MCP FastMCP]
  M --> D[Borradores JSONL]
  A --> S[Correo SMTP]
  G -. opcional .-> L[Langfuse]
```

La API principal es FastAPI. Para el chat, DeepAgents utiliza OpenRouter y consulta la documentación Markdown de `backend/data/company` mediante recuperación léxica TF-IDF. El servidor MCP expone `create_lead_draft`, que guarda solicitudes no vinculantes en `backend/data/leads.jsonl`. Langfuse es opcional.

## Requisitos

- Python 3.11 o posterior.
- Node.js 20 o posterior y npm.
- Una clave de OpenRouter para las respuestas del asistente.

## Configuración y arranque local (Windows / PowerShell)

1. Desde la raíz del proyecto, crea el archivo de entorno y configura como mínimo `OPENROUTER_API_KEY`:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

   No compartas ni subas `.env`.

2. Crea el entorno virtual del backend e instala sus dependencias:

   ```powershell
   py -3.11 -m venv backend\.venv
   .\backend\.venv\Scripts\Activate.ps1
   python -m pip install -r backend\requirements.txt
   ```

3. Mantén tres terminales abiertas:

   **Terminal 1 — servidor MCP**, desde la raíz:

   ```powershell
   Set-Location backend
   .\.venv\Scripts\Activate.ps1
   $env:MCP_TRANSPORT = "http"
   python -m app.mcp_server
   ```

   **Terminal 2 — API**, desde la raíz:

   ```powershell
   Set-Location backend
   .\.venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --port 8000
   ```

   **Terminal 3 — frontend**, desde la raíz:

   ```powershell
   Set-Location frontend
   npm install
   npm run dev
   ```

4. Abre <http://localhost:3000>. La documentación de la API está en <http://localhost:8000/docs> y su comprobación de estado en <http://localhost:8000/api/health>.

El frontend lee `NUXT_PUBLIC_API_BASE` de `frontend/.env` (valor predeterminado: `http://127.0.0.1:8000`). El backend lee `.env` desde la raíz. Con `MCP_TRANSPORT=http`, como en el comando anterior, el servidor MCP escucha por defecto en `127.0.0.1:8001`; la API se conecta a `MCP_SERVER_URL`, cuyo valor predeterminado es `http://localhost:8001/mcp`. El endpoint MCP es para comunicación entre servicios, no una página web.

### Otras variables de entorno

- **Correo**: para habilitar el formulario de boosters y el envío consentido de resúmenes del chat, configura `BOOSTER_CONTACT_EMAIL`, `SMTP_USERNAME` y `SMTP_PASSWORD`. El ejemplo está preparado para Gmail SMTP; usa una contraseña de aplicación y, si procede, activa la verificación en dos pasos. `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM_EMAIL` y `SMTP_USE_SSL` permiten ajustar el envío.
- **Langfuse (opcional)**: define `LANGFUSE_PUBLIC_KEY` y `LANGFUSE_SECRET_KEY`; también puedes ajustar `LANGFUSE_BASE_URL` y `LANGFUSE_TRACING_ENVIRONMENT`. Sin las claves, la observabilidad queda desactivada.
- **Modelo de resumen (opcional)**: `OPENROUTER_SUMMARY_MODEL`, `OPENROUTER_SUMMARY_API_KEY` y `OPENROUTER_SUMMARY_BASE_URL` permiten configurar un modelo separado para los resúmenes enviados con consentimiento.
- **Conexiones**: `FRONTEND_ORIGIN` y `MCP_SERVER_URL` permiten cambiar los valores locales predeterminados.

## Rutas y datos

- `GET /api/health`: estado de la API y configuración del modelo/observabilidad.
- `POST /api/chat`: conversación con el asistente y, con consentimiento explícito, envío del resumen al equipo.
- `POST /api/boosters/contact`: envío de una consulta de contacto por correo.
- `GET /docs`: documentación interactiva de FastAPI.
- `backend/data/leads.jsonl`: borradores del chat pendientes de revisión humana. Se crea al registrar el primer borrador; puede contener datos de contacto.
- `localStorage` del navegador: historial de conversaciones de chat en ese navegador.

El formulario de contacto de boosters no guarda la solicitud en `leads.jsonl`; la envía por correo. El registro JSONL es local y no es una base de datos multiusuario ni un CRM de producción. Para demostraciones, usa datos ficticios.

## Estructura del proyecto

- `backend/app`: API, agente, recuperación documental, servidor MCP, correo y esquemas.
- `backend/data/company`: documentos Markdown de servicios y políticas consultados por el RAG.
- `backend/skills/customer-intake`: instrucciones del agente para recopilar solicitudes.
- `frontend/pages`: páginas de inicio, servicios, boosters y privacidad.
- `frontend/components` y `frontend/composables`: interfaz compartida, chat e historial.
- `docs/memoria.md`: memoria técnica y académica.
- `docs/despliegue-y-demo.md`: notas de despliegue y guion de demostración.

## Limitaciones

La recuperación TF-IDF es léxica y está pensada para el pequeño catálogo de esta demo; puede no encontrar bien sinónimos o consultas complejas. Los borradores se almacenan en un archivo local. Precio, disponibilidad y cualquier reserva requieren confirmación humana. Antes de usar el sistema con datos reales o desplegarlo públicamente, hacen falta controles de acceso, límites de uso, una política de retención y almacenamiento persistente adecuado.
