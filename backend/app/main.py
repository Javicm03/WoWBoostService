from contextlib import asynccontextmanager
import asyncio
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .agent import flush_langfuse, run_agent
from .config import APP_NAME, FRONTEND_ORIGIN, OPENROUTER_API_KEY, LANGFUSE_ENABLED, BOOSTER_CONTACT_EMAIL, SMTP_USERNAME, SMTP_PASSWORD
from .mailer import MailDeliveryError, send_booster_contact_email
from .rag import retriever
from .schemas import ChatRequest, ChatResponse, HealthResponse, BoosterContactRequest, BoosterContactResponse

@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    flush_langfuse()


app = FastAPI(title=f"{APP_NAME} API", version="0.1.0", lifespan=lifespan)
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
    try:
        reply, draft_created = await run_agent(request.message, request.history, session_id)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="No se pudo completar la conversación. Revisa la configuración del modelo y vuelve a intentarlo.") from exc
    sources = sorted({str(m["source"]) for m in retriever.search(request.message)})
    return ChatResponse(reply=reply, sources=sources, draft_created=draft_created, session_id=session_id)


@app.post("/api/boosters/contact", response_model=BoosterContactResponse)
async def contact_booster(request: BoosterContactRequest):
    if not BOOSTER_CONTACT_EMAIL or not SMTP_USERNAME or not SMTP_PASSWORD:
        raise HTTPException(status_code=503, detail="Configura BOOSTER_CONTACT_EMAIL, SMTP_USERNAME y SMTP_PASSWORD en el archivo .env.")
    try:
        await asyncio.to_thread(send_booster_contact_email, request)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except MailDeliveryError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="No se pudo enviar el correo por Gmail. Revisa el usuario y la contraseña de aplicación SMTP.") from exc
    return BoosterContactResponse(message="Tu solicitud se ha enviado al booster. Se pondrá en contacto contigo lo antes posible.")
