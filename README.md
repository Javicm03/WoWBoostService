# Azeroth Boosters

Prototipo académico de un agente conversacional para una empresa ficticia de servicios de World of Warcraft Forever. Azeroth Boosters recoge el objetivo del jugador, presupuesto, región y modalidad preferida, consulta documentación interna (RAG) y prepara una solicitud en `data/leads.jsonl` para revisión humana.

> Catálogo, precios y empresa son ficticios. El agente no acepta pagos, no reserva sesiones y no ejecuta compras. El fichero local es una bandeja de borradores, no un CRM de producción. Tras crear un borrador, el agente pide permiso explícito antes de resumir la conversación y enviarla al correo interno configurado.

## Arquitectura

```mermaid
flowchart LR
  U[Cliente] --> N[Nuxt 3 + shadcn-vue]
  N -->|POST /api/chat| F[FastAPI]
  F --> A[DeepAgents]
  A --> R[Retriever local: documentación Markdown]
  A <--> M[MCP server FastMCP]
  M --> T[Herramienta: guardar solicitud como borrador]
  T --> J[(data/leads.jsonl)]
  A -. trazas .-> L[Langfuse]
  S[Skill: skills/customer-intake/SKILL.md] --> A
  F --> O[OpenRouter]
```

El navegador se sirve desde `frontend`; FastAPI corre en `backend`. Langfuse es opcional y el agente funciona sin sus claves. El proveedor OpenRouter requiere `OPENROUTER_API_KEY`.

## Inicio local

1. Copia `.env.example` como `.env` en la raíz . No compartas ni subas `.env`.
2. En un terminal, inicia el servidor MCP desde `backend` (Python 3.11+):

   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   $env:MCP_TRANSPORT='http'
   python -m app.mcp_server
   ```

3. En otro terminal, inicia la API:

   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```

4. Frontend (Node 20+):

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

5. Abre `http://localhost:3000`. La API está en `http://localhost:8000/docs`.

No abras `http://0.0.0.0:8001/mcp` en el navegador: `0.0.0.0` es una dirección de escucha del servidor MCP y `/mcp` es un endpoint para comunicación entre servicios, no la página web. Para usar la interfaz abre `http://localhost:3000` y mantén activos los terminales de MCP, API y frontend.

### Solicitudes por correo a un booster

En la página de Boosters, `Solicitar un boost` abre un formulario. Al enviarlo, FastAPI genera un correo profesional adaptado al servicio en formatos HTML y texto para `BOOSTER_CONTACT_EMAIL`, establece el correo del cliente como `Reply-To` y envía una confirmación independiente al cliente. El correo de confirmación solo acredita la recepción de la solicitud: no confirma precio, disponibilidad, reserva ni contratación. El envío utiliza Gmail SMTP: configura `BOOSTER_CONTACT_EMAIL`, `SMTP_USERNAME` (tu Gmail), `SMTP_PASSWORD` (contraseña de aplicación) y, opcionalmente, `SMTP_FROM_EMAIL`. Gmail requiere verificación en dos pasos para crear una contraseña de aplicación. El endpoint no guarda ni envía datos de cliente a Langfuse. El resumen del chat usa `OPENROUTER_SUMMARY_MODEL` y solo se envía a `BOOSTER_CONTACT_EMAIL` tras una aceptación explícita. Sin una configuración válida, la solicitud queda guardada y el agente permite reintentarlo, pero no afirma que se envió.

También puedes ejecutar los tres servicios con Docker desde la raíz: `docker compose up --build`.

Para observar trazas crea un proyecto en Langfuse y completa `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` y `LANGFUSE_BASE_URL` en `.env`. `LANGFUSE_TRACING_ENVIRONMENT` separa entornos (por defecto `development`). El tracing se desactiva si faltan las claves. El backend usa el SDK Langfuse Python v5; para una instancia autohospedada, el SDK v5 requiere Langfuse Server v4.59 o posterior.

### Servidor MCP

La API principal conecta DeepAgents al servidor FastMCP mediante el adaptador MCP de LangChain por HTTP. La herramienta `create_lead_draft` se descubre por protocolo y escribe el borrador. En desarrollo manual, mantenlo activo en un terminal junto a FastAPI y Nuxt.

## Seguridad y revisión humana

- Se piden solo datos de contacto opcionales y necesarios para continuar la conversación; no pedir contraseña, código de autenticación ni token del juego.
- El modelo puede proponer una opción, pero no confirmar precio, disponibilidad ni compra.
- Guardar un borrador no envía un mensaje automáticamente. Una persona del equipo revisa el registro y realiza el seguimiento por el contacto que haya dejado el cliente.
- Cuando el cliente expresa que quiere solicitar un servicio y están claros los datos básicos, el agente registra un borrador para revisión humana sin pedir una segunda confirmación de guardado.
- Los precios en `backend/data/company/services.md` son orientativos y ficticios.
- En despliegue real añade autenticación, límites de petición, gestión y borrado de datos, almacenamiento seguro, consentimiento y protección contra abuso.

## Estructura

- `backend/app`: API, agente, RAG y servidor MCP.
- `backend/data/company`: catálogo y políticas que consulta el RAG.
- `backend/skills/customer-intake/SKILL.md`: instrucciones reutilizables para la tarea de captación.
- `frontend`: interfaz Nuxt con componentes estilo shadcn-vue.
- `docs/memoria.md`: memoria académica, NLP, decisiones humanas y evaluación propuesta.

## Limitaciones del prototipo

La recuperación usa similitud léxica TF-IDF local, adecuada para una demo pequeña y sin claves de embeddings. No es una evaluación semántica robusta. La persistencia es JSONL local y está pensada solo para ejecución individual. Si el SDK de DeepAgents o el proveedor cambia, revisa las versiones fijadas en `backend/requirements.txt` y la configuración del modelo.
