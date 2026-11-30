"""Agent action: save a proposed customer request for human review."""
import json
from datetime import datetime, timezone
from pathlib import Path
from langchain.tools import tool
from .config import LEADS_FILE


@tool
def save_lead_draft(
    service_interest: str,
    goal: str,
    budget_eur: str,
    region: str,
    preferred_mode: str,
    contact: str,
    notes: str = "",
) -> str:
    """Save a clearly requested service as an unconfirmed draft for human follow-up.

    Never store passwords, authentication codes, payment information, or account tokens.
    Call only after the customer has expressed that they want the service and the basic
    request details and a labeled contact method are known. Do not claim that a booking,
    price, or purchase is confirmed or that a message was sent automatically.
    """
    contact = contact.strip()
    method, separator, value = contact.partition(":")
    if not separator or method.strip().casefold() not in {"personaje", "discord", "correo"} or not value.strip():
        raise ValueError("Antes de registrar el borrador, solicita un contacto: Personaje: nombre, Discord: usuario o Correo: dirección.")
    if value.strip().casefold() in {"no", "n/a", "na", "ninguno", "ninguna", "pendiente", "prefiero no compartirlo", "prefiero no indicarlo"}:
        raise ValueError("El contacto debe incluir un nombre de personaje, usuario de Discord o dirección de correo proporcionado por el cliente.")

    record = {
        "id": datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f"),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending_human_review",
        "service_interest": service_interest[:160],
        "goal": goal[:500],
        "budget_eur": budget_eur[:80],
        "region": region[:40],
        "preferred_mode": preferred_mode[:80],
        "contact": contact[:160],
        "notes": notes[:500],
    }
    Path(LEADS_FILE).parent.mkdir(parents=True, exist_ok=True)
    with Path(LEADS_FILE).open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return "Solicitud registrada localmente como borrador pendiente de revisión humana. No se ha confirmado una reserva, ni se ha enviado un mensaje al cliente."
