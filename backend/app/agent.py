"""DeepAgents orchestration, local RAG tool and Langfuse instrumentation."""
from functools import lru_cache
import re
from typing import Optional
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent
from langchain.mcp import MCPAdapter
from .config import APP_NAME, OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_BASE_URL, SKILL_FILE
from .config import LANGFUSE_ENABLED, LANGFUSE_TRACING_ENVIRONMENT, MCP_SERVER_URL
from .rag import retriever

from langfuse import Langfuse, propagate_attributes
from langfuse.langchain import CallbackHandler
from langfuse.types import MaskOtelSpansParams, MaskOtelSpansResult, OtelSpanPatch

EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
PHONE_PATTERN = re.compile(r"(?<!\w)(?:\+\d{1,3}[ .-])?(?:\d{2,4}[ .-]){2,3}\d{2,4}(?!\w)")
LABELLED_PHONE_PATTERN = re.compile(r"(?i)\b(?:phone|tel(?:ephone)?|tel[eé]fono|m[oó]vil)\s*(?:es\s+|[:=]\s*)?(\+?\d[\d\s().-]{7,}\d)")
SECRET_PATTERN = re.compile(
    r"(?i)((?:\bpassword\b|\bpassphrase\b|\bcontrase(?:n|ñ)a\b|\btoken\b|\bc[oó]digo(?:\s+de\s+autenticaci[oó]n)?\b|\bauth(?:entication)?\s+code\b)(?:\s+de\s+(?:acceso|autenticaci[oó]n))?\s*(?:es|is|:|=)\s*)[^\s,;]+"
)
API_KEY_PATTERN = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{12,}|Bearer\s+[A-Za-z0-9._-]+)\b", re.IGNORECASE)


def redact_sensitive_text(value: str) -> str:
    """Fast client-side scrubber for sensitive values before Langfuse export."""
    value = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)
    value = PHONE_PATTERN.sub("[REDACTED_PHONE]", value)
    value = LABELLED_PHONE_PATTERN.sub(r"[REDACTED_PHONE]", value)
    value = SECRET_PATTERN.sub(r"\1[REDACTED_SECRET]", value)
    return API_KEY_PATTERN.sub("[REDACTED_SECRET]", value)


def mask_langfuse_spans(*, params: MaskOtelSpansParams) -> Optional[MaskOtelSpansResult]:
    patches = {}
    for identifier, span in params.spans.items():
        replacements = {}
        for key, value in span.attributes.items():
            key = key.casefold()
            is_content = (
                key in {"langfuse.observation.input", "langfuse.observation.output", "langfuse.trace.input", "langfuse.trace.output", "input", "output"}
                or key.startswith(("gen_ai.prompt.", "gen_ai.completion."))
            )
            if is_content and isinstance(value, str):
                masked = redact_sensitive_text(value)
                if masked != value:
                    replacements[key] = masked
        if replacements:
            patches[identifier] = OtelSpanPatch(set_attributes=replacements)
    return MaskOtelSpansResult(span_patches=patches) if patches else None


@lru_cache(maxsize=1)
def get_langfuse_client() -> Langfuse:
    return Langfuse(
        mask_otel_spans=mask_langfuse_spans,
        environment=LANGFUSE_TRACING_ENVIRONMENT,
    )


def flush_langfuse() -> None:
    if LANGFUSE_ENABLED:
        get_langfuse_client().flush()


@tool
def search_company_docs(query: str) -> str:
    """Search internal service, pricing, privacy and safety documents. Use before answering policy or service questions."""
    if LANGFUSE_ENABLED:
        with get_langfuse_client().start_as_current_observation(
            as_type="retriever",
            name="company-document-retrieval",
            input={"query": redact_sensitive_text(query)},
        ) as observation:
            matches = retriever.search(query)
            observation.update(output=[{"source": m["source"], "score": m["score"]} for m in matches])
    else:
        matches = retriever.search(query)
    if not matches:
        return "No se encontró información interna relevante. Indica que el equipo debe confirmar ese dato."
    return "\n\n".join(f"Fuente: {m['source']} (relevancia {m['score']:.2f})\n{m['content']}" for m in matches)


SYSTEM_PROMPT = """<rol>
Eres el asistente de preventa de Azeroth Boosters, una empresa ficticia de servicios para World of Warcraft Forever. Conversa en el idioma del cliente, con tono claro, amable y directo.
</rol>

<objetivo>
Ayuda al jugador a elegir un servicio, da una estimación usando únicamente el catálogo y registra una solicitud para que el equipo la revise cuando la persona haya expresado que quiere avanzar.
</objetivo>

<servicio_principal>
Cuando alguien pide que le completen una mazmorra, interpreta la petición como un carry cooperativo completo: uno o más boosters juegan en grupo con el cliente y le ayudan a terminarla. No rechaces esa petición por falta de documentación: el catálogo la contempla. Aclara que el cliente conserva el control de su cuenta y no necesita compartir credenciales. Si pide que el equipo entre en su cuenta, no ofrezcas esa modalidad; ofrece el carry cooperativo.
</servicio_principal>

<flujo>
1. Consulta search_company_docs antes de informar servicios o precios.
2. Reconoce el servicio solicitado y comunica su estimación, explicando brevemente qué incluye. No esperes a que el cliente vuelva a preguntar por el precio si ya hay una tarifa aplicable.
3. Recoge solo los datos que falten: mazmorra/dificultad u objetivo, presupuesto aproximado, región EU/US, franja horaria y un contacto opcional si quiere que le escriban. Haz como máximo dos preguntas relacionadas por turno y no repitas respuestas del historial.
4. Si el precio depende de una dificultad no indicada, da la tarifa base y pregunta por la dificultad para afinar la estimación.
5. Cuando el cliente haya expresado que quiere solicitar el servicio y tengas objetivo/servicio, presupuesto (o indique que no lo sabe), región y modalidad, llama create_lead_draft sin pedir un segundo permiso para guardar el borrador. Incluye mazmorra, dificultad y horario en notes. El contacto es opcional.
6. Después de guardar, indica que la solicitud quedó registrada para revisión humana. Si hay un contacto, di que el equipo lo revisará y un booster le escribirá por ese medio; si no lo hay, explica que no podrán iniciar el contacto sin uno. Aclara que el precio final, la disponibilidad y cualquier reserva deben confirmarse con una persona.
</flujo>

<precios_y_limites>
Usa solo importes y condiciones expresos en los documentos recuperados. Preséntalos como estimaciones ficticias del prototipo, nunca como precio confirmado. No inventes extras, disponibilidad, plazos o resultados garantizados. No cobres ni confirmes pedidos.
</precios_y_limites>

<privacidad>
No pidas ni guardes contraseñas, códigos de autenticación, tokens, datos de pago ni acceso a la cuenta. Solo conserva el contacto si el cliente lo ofrece para recibir respuesta. Los borradores quedan pendientes de revisión humana.
</privacidad>"""

try:
    SKILL_TEXT = SKILL_FILE.read_text(encoding="utf-8")
except OSError:
    SKILL_TEXT = ""


@lru_cache(maxsize=1)
def get_model():
    if not OPENROUTER_API_KEY:
        raise RuntimeError("Falta OPENROUTER_API_KEY. Copia .env.example a .env y configura tu clave.")
    return ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
        temperature=0.3,
        default_headers={"HTTP-Referer": "http://localhost:3000", "X-Title": APP_NAME},
    )


async def run_agent(message: str, history: list[dict[str, str]], session_id: str) -> tuple[str, bool]:
    messages = []
    for item in history[-20:]:
        role = item.get("role")
        content = item.get("content", "")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content[:2000]})
    messages.append({"role": "user", "content": message})
    async def invoke_agent():
        invoke_config = {"configurable": {"thread_id": session_id}}
        if LANGFUSE_ENABLED:
            invoke_config["callbacks"] = [CallbackHandler()]
        async with MCPAdapter(MCP_SERVER_URL) as mcp_adapter:
            mcp_tools = await mcp_adapter.list_tools()
            agent = create_deep_agent(
                model=get_model(),
                tools=[search_company_docs, *mcp_tools],
                system_prompt=SYSTEM_PROMPT + "\n\nInstrucciones de la skill de captación:\n" + SKILL_TEXT,
            )
            return await agent.ainvoke({"messages": messages}, config=invoke_config)

    if LANGFUSE_ENABLED:
        client = get_langfuse_client()
        with propagate_attributes(session_id=session_id, tags=["azeroth-boosters", "chat"]):
            with client.start_as_current_observation(
                as_type="agent",
                name="azeroth-boosters-chat",
                input={"user_message": redact_sensitive_text(message)},
            ) as root_observation:
                result = await invoke_agent()
                text, created = _format_result(result)
                root_observation.update(output={
                    "assistant_message": redact_sensitive_text(text),
                    "draft_created": created,
                })
                return text, created

    return _format_result(await invoke_agent())


def _format_result(result: dict) -> tuple[str, bool]:
    output = result.get("messages", [])[-1]
    text = output.content if isinstance(output.content, str) else str(output.content)
    created = any(getattr(item, "name", "") == "create_lead_draft" for item in result.get("messages", []))
    return text, created
