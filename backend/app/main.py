from contextlib import asynccontextmanager
import asyncio
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .agent import flush_langfuse, run_agent, summarize_conversation
from .config import APP_NAME, FRONTEND_ORIGIN, OPENROUTER_API_KEY, LANGFUSE_ENABLED, BOOSTER_CONTACT_EMAIL, SMTP_USERNAME, SMTP_PASSWORD
from .mailer import MailDeliveryError, send_booster_contact_email, send_conversation_summary_email
from .rag import retriever
from .schemas import ChatRequest, ChatResponse, HealthResponse, BoosterContactRequest, BoosterContactResponse

@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    flush_langfuse()


app = FastAPI(title=f"{APP_NAME} API", version="0.1.0", lifespan=lifespan)
draft_sessions: set[str] = set()
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys([
        FRONTEND_ORIGIN,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://0.0.0.0:3000",
    ])),
    # Nuxt may choose another local port when 3000 is already in use.
    allow_origin_regex=r"^http://(?:(?:localhost|127\.0\.0\.1|0\.0\.0\.0)|(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})):30(?:0\d|1\d)$",
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", model_configured=bool(OPENROUTER_API_KEY), observability_enabled=LANGFUSE_ENABLED)


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid4())
    if request.email_consent == "accepted":
        if session_id not in draft_sessions:
            raise HTTPException(status_code=409, detail="Primero debe registrarse una solicitud antes de enviar el correo.")
        try:
            summary = await asyncio.to_thread(summarize_conversation, request.history)
            await asyncio.to_thread(send_conversation_summary_email, summary, session_id)
        except (RuntimeError, ValueError) as exc:
            raise HTTPException(status_code=503, detail="No se pudo preparar el correo para el equipo. La solicitud sigue guardada y puedes intentarlo de nuevo.") from exc
        except MailDeliveryError as exc:
            raise HTTPException(status_code=502, detail="No se pudo enviar el correo al equipo. La solicitud sigue guardada y puedes intentarlo de nuevo.") from exc
        draft_sessions.discard(session_id)
        return ChatResponse(reply="Correo enviado correctamente al equipo. El método de contacto que indicaste se incluyó para que un booster pueda responderte; el precio, la disponibilidad y cualquier reserva deben confirmarse con el equipo.", email_summary_sent=True, session_id=session_id)
    if request.email_consent == "declined":
        return ChatResponse(reply="De acuerdo. No enviaré ningún correo al booster. La solicitud queda guardada para revisión humana.", session_id=session_id)
    try:
        reply, draft_created = await run_agent(request.message, request.history, session_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="No se pudo completar la conversación. Revisa la configuración del modelo y vuelve a intentarlo.") from exc
    if draft_created:
        draft_sessions.add(session_id)
    sources = sorted({str(m["source"]) for m in retriever.search(request.message)})
    return ChatResponse(reply=reply, sources=sources, draft_created=draft_created, email_consent_required=draft_created, session_id=session_id)


@app.post("/api/boosters/contact", response_model=BoosterContactResponse)
async def contact_booster(request: BoosterContactRequest):
    if not request.data_sharing_consent:
        raise HTTPException(status_code=400, detail="Debes aceptar que tus datos se compartan con el booster para enviar la solicitud.")
    if not BOOSTER_CONTACT_EMAIL or not SMTP_USERNAME or not SMTP_PASSWORD:
        raise HTTPException(status_code=503, detail="Configura BOOSTER_CONTACT_EMAIL, SMTP_USERNAME y SMTP_PASSWORD en el archivo .env.")
    try:
        confirmation_sent = await asyncio.to_thread(send_booster_contact_email, request)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except MailDeliveryError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="No se pudo enviar el correo por Gmail. Revisa el usuario y la contraseña de aplicación SMTP.") from exc
    message = "Tu solicitud se ha recibido correctamente. El equipo se pondrá en contacto contigo lo antes posible."
    if not confirmation_sent:
        message += " No hemos podido enviar el correo de confirmación, pero el equipo ya ha recibido tu solicitud."
    return BoosterContactResponse(message=message)
