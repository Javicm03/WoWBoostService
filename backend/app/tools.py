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
    contact: str = "",
    notes: str = "",
) -> str:
    """Save a clearly requested service as an unconfirmed draft for human follow-up.

    Never store passwords, authentication codes, payment information, or account tokens.
    Call only after the customer has expressed that they want the service and the basic
    request details are known. Contact details are optional. Do not claim that a booking,
    price, or purchase is confirmed or that a message was sent automatically.
    """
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
