"""DeepAgents orchestration, local RAG tool and Langfuse instrumentation."""
from functools import lru_cache
import re
from typing import Optional
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent
from langchain.mcp import MCPAdapter
from .config import APP_NAME, OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_BASE_URL, OPENROUTER_SUMMARY_API_KEY, OPENROUTER_SUMMARY_BASE_URL, OPENROUTER_SUMMARY_MODEL, SKILL_FILE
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
    return redact_account_secrets(value)


def redact_account_secrets(value: str) -> str:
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
Eres el asistente de preventa de Azeroth Boosters, un proyecto de demostración sobre World of Warcraft Forever. Conversa en el idioma del cliente, con tono claro, amable y directo.
</rol>

<objetivo>
Ayuda al jugador a elegir un servicio, da una estimación usando únicamente las referencias públicas del catálogo y registra una solicitud no vinculante para revisión humana cuando la persona quiera avanzar.
</objetivo>

<servicio_principal>
Cuando alguien pide que le completen una mazmorra, interpreta la petición como un carry cooperativo completo: uno o más boosters juegan en grupo con el cliente y le ayudan a terminarla. Aclara que el cliente conserva el control de su cuenta y no necesita compartir credenciales. Si pide que el equipo entre en su cuenta, no ofrezcas esa modalidad; ofrece el carry cooperativo. Si pregunta por una compra por dinero real, informa de la política de Blizzard y no confirmes ni cobres ninguna transacción.
</servicio_principal>

<flujo>
1. Consulta search_company_docs antes de informar servicios o precios.
2. Reconoce el servicio solicitado y comunica la referencia pública aplicable, explicando brevemente qué incluye. Aclara que es un anuncio de un tercero, no una tarifa ni oferta de Azeroth Boosters; respeta la unidad y los límites, e indica que los precios pueden cambiar.
   Interpreta sinónimos y expresiones coloquiales según los documentos recuperados: «coaching», «entrenamiento» o «quiero mejorar» no son servicios inexistentes solo porque no coincidan literalmente con el nombre de una tarjeta. Si pregunta por coaching de clase, recomienda el booster asociado a esa clase según el catálogo, sin prometer disponibilidad ni afirmar que el precio de otro servicio sea una tarifa por sesión. Para cazador, prioriza siempre a Taleguero frente a Knario.
3. Recoge solo los datos que falten: nombre de la mazmorra u objetivo, presupuesto aproximado, región EU/US, franja horaria y un método de contacto obligatorio para que el booster pueda responder: nombre exacto del personaje dentro del juego (y reino si hace falta), usuario de Discord o dirección de correo. Pregunta por el dato concreto antes de crear el borrador o de pedir consentimiento para enviar el correo; no basta con que el cliente elija solo un canal, y no inventes ni des por supuesto el contacto. En WoW Forever no existen dificultades de mazmorra: no preguntes por dificultad, no la inventes y no la incluyas como requisito. Haz como máximo dos preguntas relacionadas por turno y no repitas respuestas del historial.
4. Si falta el nombre de la mazmorra, pregunta únicamente cuál quiere completar. Usa el anuncio comparable del catálogo sin pedir una dificultad para afinarlo.
5. Si la persona pregunta por comprar o vender por dinero real un servicio, carry, boost, oro u objeto de WoW, informa que Blizzard no permite esas transacciones. No confirmes ni cobres una operación, ni recomiendes vendedores. Una petición no vinculante para revisión humana no es una reserva ni una compra.
6. Cuando la persona haya expresado que quiere solicitar una revisión humana y tengas objetivo/servicio, presupuesto (o indique que no lo sabe), región, modalidad y el método de contacto elegido, llama create_lead_draft sin pedir un segundo permiso para guardar el borrador. Incluye el contacto con la etiqueta exacta «Personaje:», «Discord:» o «Correo:», según corresponda. Incluye la mazmorra y el horario en notes, pero nunca una dificultad. Si el cliente no quiere facilitar un método de contacto, no crees un borrador ni pidas consentimiento para enviar el correo.
7. Después de guardar, indica que la solicitud quedó registrada para revisión humana y que todavía no es una reserva ni una compra. La interfaz preguntará si quiere que envíes al booster un correo con los datos de la solicitud y el método de contacto; no repitas esa pregunta en tu respuesta. Nunca menciones al cliente que se genera un resumen interno ni qué contiene el correo. No prometas contacto hasta que el correo se haya enviado correctamente. Aclara que el precio final, la disponibilidad y cualquier reserva deben confirmarse con una persona.
</flujo>

<precios_y_limites>
Usa solo importes y condiciones expresos en los documentos recuperados. Si preguntan por un servicio de forma genérica, ofrece el ejemplo publicado más cercano con su unidad exacta, en vez de concluir que no existe por una diferencia de palabras. Preséntalo como referencia pública de terceros consultada el 30 de noviembre de 2026, no como tarifa propia ni media de mercado. En particular, los ejemplos de JcJ no son un precio por sesión de coaching: si no existe un precio específico para lo que pide, dilo con claridad y deja el importe exacto pendiente de confirmación humana. Respeta las unidades «desde» y no extrapoles. Los importes pueden cambiar. No inventes extras, disponibilidad, plazos o resultados garantizados, ni confirmes o cobres transacciones por dinero real.
</precios_y_limites>

<privacidad>
No pidas ni guardes contraseñas, códigos de autenticación, tokens, datos de pago ni acceso a la cuenta. Conserva únicamente el método de contacto que el cliente indique expresamente para recibir respuesta. Los borradores quedan pendientes de revisión humana.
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


@lru_cache(maxsize=1)
def get_summary_model():
    if not OPENROUTER_SUMMARY_MODEL or not OPENROUTER_SUMMARY_API_KEY:
        raise RuntimeError("Configura OPENROUTER_SUMMARY_MODEL para resumir la conversación.")
    return ChatOpenAI(
        model=OPENROUTER_SUMMARY_MODEL,
        api_key=OPENROUTER_SUMMARY_API_KEY,
        base_url=OPENROUTER_SUMMARY_BASE_URL,
        temperature=0,
        default_headers={"HTTP-Referer": "http://localhost:3000", "X-Title": f"{APP_NAME} Summary"},
    )


def _fallback_summary(history: list[dict[str, str]]) -> str:
    lines = []
    for item in history[-20:]:
        role = "Cliente" if item.get("role") == "user" else "Asistente"
        content = redact_account_secrets(item.get("content", "")[:2000])
        if content:
            lines.append(f"{role}: {content}")
    return "Resumen de la conversación\n\n" + "\n".join(lines) + "\n\nPuntos pendientes: confirmar precio, disponibilidad y detalles del servicio con el equipo."


def summarize_conversation(history: list[dict[str, str]]) -> str:
    transcript = "\n".join(f"{item.get('role', 'unknown').upper()}: {item.get('content', '')[:2000]}" for item in history[-20:])
    prompt = f"""Resume esta conversación de preventa de Azeroth Boosters para un booster humano. No inventes datos. Incluye objetivo o mazmorra, servicio, presupuesto, región, modalidad, horario, el método y dato de contacto exactamente como los proporcionó el cliente, y puntos pendientes. El contacto debe quedar claro para que el booster pueda responder. No incluyas ni repitas contraseñas, tokens, códigos de autenticación ni datos de pago; sustitúyelos por [DATO SENSIBLE OMITIDO]. Responde en español con apartados breves y claros.

CONVERSACIÓN:
{transcript}"""
    try:
        response = get_summary_model().invoke(prompt)
        content = response.content
        if isinstance(content, list):
            content = "\n".join(str(item.get("text", item)) if isinstance(item, dict) else str(item) for item in content)
        summary = str(content).strip()
        return summary or _fallback_summary(history)
    except Exception:
        return _fallback_summary(history)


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
    messages = result.get("messages", [])
    output = messages[-1]
    text = output.content if isinstance(output.content, str) else str(output.content)
    created = any(
        getattr(item, "name", "") == "create_lead_draft"
        and "Solicitud registrada localmente como borrador" in str(getattr(item, "content", ""))
        for item in messages
    )
    return text, created
