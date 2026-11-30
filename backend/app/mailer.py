"""Build and deliver the internal request email and customer confirmation."""
from email.message import EmailMessage
from html import escape
import re
from uuid import uuid4
import smtplib
import ssl

from . import config
from .schemas import BoosterContactRequest


class MailDeliveryError(RuntimeError):
    """A safe, user-facing mail error without exposing customer data or credentials."""


SERVICE_COPY = {
    "Mejora en JcJ": "El cliente quiere consultar opciones de rango, honor, grupos organizados o juego acompañado en contenido JcJ.",
    "Ayuda en bandas": "El cliente quiere información sobre completar una banda, derrotar jefes y las opciones de botín disponibles.",
    "Ayuda en mazmorras": "El cliente quiere organizar una mazmorra y consultar acompañamiento, experiencia o equipo.",
    "Subida de nivel": "El cliente quiere ayuda para subir un personaje de nivel, completar misiones o avanzar con un personaje secundario.",
    "Servicios de oro": "El cliente quiere consultar opciones relacionadas con obtención o entrega de oro.",
    "Mejora de profesiones": "El cliente quiere desarrollar una profesión, conseguir recetas o reunir materiales.",
    "Mejora de equipo": "El cliente quiere mejorar su equipo para JcE o JcJ, completar piezas previas a banda o conseguir conjuntos.",
    "Mejora de reputación": "El cliente quiere avanzar con una facción y conocer las recompensas o hitos disponibles.",
    "Obtención de monturas": "El cliente quiere consultar rutas e intentos para obtener una montura concreta.",
}


def _context(request: BoosterContactRequest) -> dict[str, str]:
    service_description = SERVICE_COPY.get(request.service)
    if not service_description:
        raise ValueError("El servicio seleccionado no está disponible.")
    return {
        "id": f"AB-{uuid4().hex[:8].upper()}",
        "name": request.name.strip(),
        "email": request.email.strip(),
        "service": request.service.strip(),
        "details": request.details.strip() or "El cliente todavía no ha añadido detalles adicionales.",
        "booster": request.booster,
        "description": service_description,
    }


def _from_header() -> str:
    from_email = config.SMTP_FROM_EMAIL.strip() or config.SMTP_USERNAME.strip()
    return from_email if "<" in from_email else f"Azeroth Boosters <{from_email}>"


def _internal_message(ctx: dict[str, str]) -> EmailMessage:
    name = escape(ctx["name"])
    email = escape(ctx["email"])
    service = escape(ctx["service"])
    description = escape(ctx["description"])
    details = escape(ctx["details"]).replace("\n", "<br>")
    booster = escape(ctx["booster"])
    request_id = escape(ctx["id"])
    message = EmailMessage()
    message["Subject"] = f"[Azeroth Boosters] Nueva consulta · {ctx['service']} · {ctx['booster']}"
    message["From"] = _from_header()
    message["To"] = config.BOOSTER_CONTACT_EMAIL.strip()
    message["Reply-To"] = ctx["email"]
    message.set_content(f"""NUEVA SOLICITUD · {ctx['id']}

Hola {ctx['booster']},

{ctx['name']} quiere consultar un servicio de Azeroth Boosters.

SERVICIO
{ctx['service']}
{ctx['description']}

CLIENTE
Nombre: {ctx['name']}
Correo: {ctx['email']}

DETALLES
{ctx['details']}

Puedes responder directamente a este correo. El precio, la disponibilidad y cualquier reserva quedan pendientes de confirmación.

Azeroth Boosters · Solicitud de contacto
""")
    message.add_alternative(f"""<!doctype html>
<html lang="es"><body style="margin:0;padding:28px 12px;background:#101613;font-family:Arial,Helvetica,sans-serif;color:#e8e1d2">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:640px;background:#171e18;border:1px solid #52604d">
<tr><td style="padding:28px 32px;background:#202a22;border-bottom:1px solid #bd914b">
<div style="color:#d3ab6d;font-size:12px;font-weight:bold;letter-spacing:3px">AZEROTH BOOSTERS</div>
<div style="margin-top:14px;color:#899982;font-size:11px;font-weight:bold;letter-spacing:2px">NUEVA SOLICITUD · {request_id}</div>
<h1 style="margin:9px 0 0;color:#f3eee3;font-family:Georgia,serif;font-size:27px;font-weight:normal">Consulta pendiente de revisión</h1>
</td></tr>
<tr><td style="padding:28px 32px">
<p style="margin:0 0 22px;color:#d2d0c6;font-size:15px;line-height:1.7">Hola <strong style="color:#f0d18a">{booster}</strong>, <strong style="color:#f0d18a">{name}</strong> quiere contactar contigo.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#211f1a;border:1px solid #715d35"><tr><td style="padding:19px 20px">
<div style="color:#d3ab6d;font-size:11px;font-weight:bold;letter-spacing:2px">SERVICIO SOLICITADO</div>
<div style="margin-top:8px;color:#f3d27e;font-family:Georgia,serif;font-size:23px">{service}</div>
<p style="margin:9px 0 0;color:#c8c5bb;font-size:13px;line-height:1.65">{description}</p>
</td></tr></table>
<h2 style="margin:27px 0 10px;color:#d3ab6d;font-size:12px;letter-spacing:2px">DATOS DEL CLIENTE</h2>
<p style="margin:0;color:#dedbd4;font-size:14px;line-height:1.8"><strong>{name}</strong><br><a href="mailto:{email}" style="color:#d3ab6d">{email}</a></p>
<h2 style="margin:27px 0 10px;color:#d3ab6d;font-size:12px;letter-spacing:2px">DETALLES DE LA CONSULTA</h2>
<div style="padding:16px 18px;border-left:3px solid #bd914b;background:#111713;color:#d4d5d3;font-size:14px;line-height:1.75">{details}</div>
<p style="margin:24px 0 0;color:#9fa99c;font-size:12px;line-height:1.7">Puedes responder directamente a este correo. El precio, la disponibilidad y cualquier reserva quedan pendientes de confirmación.</p>
</td></tr>
<tr><td style="padding:18px 32px;border-top:1px solid #344233;color:#839080;font-size:11px">Azeroth Boosters · Revisión humana · Proyecto académico</td></tr>
</table></td></tr></table></body></html>""", subtype="html")
    return message


def _customer_message(ctx: dict[str, str]) -> EmailMessage:
    name = escape(ctx["name"])
    service = escape(ctx["service"])
    booster = escape(ctx["booster"])
    request_id = escape(ctx["id"])
    message = EmailMessage()
    message["Subject"] = f"[Azeroth Boosters] Hemos recibido tu solicitud · {ctx['id']}"
    message["From"] = _from_header()
    message["To"] = ctx["email"]
    message.set_content(f"""Hola {ctx['name']},

Hemos recibido correctamente tu solicitud sobre «{ctx['service']}» con {ctx['booster']}.

Referencia: {ctx['id']}

El equipo revisará los detalles y se pondrá en contacto contigo. Este mensaje solo confirma la recepción: no confirma precio, disponibilidad, reserva ni contratación.

Gracias por confiar en Azeroth Boosters.
""")
    message.add_alternative(f"""<!doctype html>
<html lang="es"><body style="margin:0;padding:28px 12px;background:#101613;font-family:Arial,Helvetica,sans-serif;color:#e8e1d2">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;background:#171e18;border:1px solid #52604d">
<tr><td style="padding:28px 30px;background:#202a22;border-bottom:1px solid #bd914b"><div style="color:#d3ab6d;font-size:12px;font-weight:bold;letter-spacing:3px">AZEROTH BOOSTERS</div><h1 style="margin:15px 0 0;color:#f3eee3;font-family:Georgia,serif;font-size:28px;font-weight:normal">Solicitud recibida</h1></td></tr>
<tr><td style="padding:30px"><p style="margin:0 0 20px;color:#d2d0c6;font-size:15px;line-height:1.7">Hola <strong style="color:#f0d18a">{name}</strong>,</p><p style="margin:0 0 24px;color:#bfc4b9;font-size:14px;line-height:1.75">Hemos recibido correctamente tu solicitud. El equipo revisará los detalles y se pondrá en contacto contigo.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#211f1a;border:1px solid #715d35"><tr><td style="padding:18px 20px"><div style="color:#d3ab6d;font-size:11px;font-weight:bold;letter-spacing:2px">TU CONSULTA</div><div style="margin-top:8px;color:#f3d27e;font-family:Georgia,serif;font-size:21px">{service}</div><div style="margin-top:8px;color:#aaa99e;font-size:13px">Booster solicitado: {booster}<br>Referencia: {request_id}</div></td></tr></table>
<div style="margin-top:24px;padding:14px 16px;border-left:3px solid #526b5d;background:#111713;color:#bfcbb9;font-size:13px;line-height:1.7">Este correo confirma únicamente la recepción. El precio, la disponibilidad y cualquier reserva quedan pendientes de confirmación.</div>
<p style="margin:25px 0 0;color:#9fa99c;font-size:13px;line-height:1.7">Gracias por confiar en Azeroth Boosters.</p></td></tr>
<tr><td style="padding:18px 30px;border-top:1px solid #344233;color:#839080;font-size:11px">Azeroth Boosters · Proyecto académico · Referencias de mercado de terceros</td></tr>
</table></td></tr></table></body></html>""", subtype="html")
    return message


def _format_summary(summary: str) -> tuple[str, str]:
    plain_lines = []
    html_lines = []
    for line in summary.splitlines():
        heading = re.sub(r"^\s*#+\s*", "", line).strip()
        if line.lstrip().startswith("#"):
            plain_lines.append(heading)
            html_lines.append(f'<div style="margin:16px 0 6px;color:#d3ab6d;font-size:13px;font-weight:bold;letter-spacing:1px">{escape(heading)}</div>')
            continue
        plain_lines.append(re.sub(r"\*{2}([^*]+)\*{2}", r"\1", line))
        safe_line = escape(line).replace("\n", "<br>")
        safe_line = re.sub(r"\*{2}([^*]+)\*{2}", r"<strong style=\"color:#f0d18a\">\1</strong>", safe_line)
        html_lines.append(safe_line or "<br>")
    return "\n".join(plain_lines), "<br>".join(html_lines)


def send_conversation_summary_email(summary: str, session_id: str) -> None:
    if not all((config.SMTP_USERNAME, config.SMTP_PASSWORD, config.BOOSTER_CONTACT_EMAIL)):
        raise ValueError("Faltan SMTP_USERNAME, SMTP_PASSWORD o BOOSTER_CONTACT_EMAIL en .env.")
    plain_summary, safe_summary = _format_summary(summary)
    request_id = escape(session_id[:100])
    message = EmailMessage()
    message["Subject"] = f"[Azeroth Boosters] Resumen de conversación · {session_id[:24]}"
    message["From"] = _from_header()
    message["To"] = config.BOOSTER_CONTACT_EMAIL.strip()
    message.set_content(f"RESUMEN DE CONVERSACIÓN · {session_id[:24]}\n\n{plain_summary}\n\nConsulta pendiente de revisión humana. Precio, disponibilidad y reserva deben confirmarse con el equipo.")
    message.add_alternative(f"""<!doctype html><html lang=\"es\"><body style=\"margin:0;padding:28px 12px;background:#101613;font-family:Arial,Helvetica,sans-serif;color:#e8e1d2\"><table role=\"presentation\" width=\"100%\" cellpadding=\"0\" cellspacing=\"0\" border=\"0\"><tr><td align=\"center\"><table role=\"presentation\" width=\"100%\" cellpadding=\"0\" cellspacing=\"0\" border=\"0\" style=\"max-width:640px;background:#171e18;border:1px solid #52604d\"><tr><td style=\"padding:28px 32px;background:#202a22;border-bottom:1px solid #bd914b\"><div style=\"color:#d3ab6d;font-size:12px;font-weight:bold;letter-spacing:3px\">AZEROTH BOOSTERS</div><div style=\"margin-top:14px;color:#899982;font-size:11px;font-weight:bold;letter-spacing:2px\">RESUMEN DE CONVERSACIÓN · {request_id}</div><h1 style=\"margin:9px 0 0;color:#f3eee3;font-family:Georgia,serif;font-size:27px;font-weight:normal\">Nueva solicitud para revisar</h1></td></tr><tr><td style=\"padding:28px 32px\"><div style=\"padding:18px;border-left:3px solid #bd914b;background:#111713;color:#d4d5d3;font-size:14px;line-height:1.8\">{safe_summary}</div><p style=\"margin:24px 0 0;color:#9fa99c;font-size:12px;line-height:1.7\">Este resumen se ha enviado con autorización explícita del cliente. Precio, disponibilidad y reserva deben confirmarse con el equipo.</p></td></tr><tr><td style=\"padding:18px 32px;border-top:1px solid #344233;color:#839080;font-size:11px\">Azeroth Boosters · Revisión humana · Proyecto académico</td></tr></table></td></tr></table></body></html>""", subtype="html")

    try:
        if config.SMTP_USE_SSL:
            with smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, context=ssl.create_default_context(), timeout=20) as server:
                server.login(config.SMTP_USERNAME.strip(), config.SMTP_PASSWORD.replace(" ", ""))
                server.send_message(message)
        else:
            with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=20) as server:
                server.ehlo()
                server.starttls(context=ssl.create_default_context())
                server.ehlo()
                server.login(config.SMTP_USERNAME.strip(), config.SMTP_PASSWORD.replace(" ", ""))
                server.send_message(message)
    except smtplib.SMTPAuthenticationError as exc:
        raise MailDeliveryError("Gmail rechazó el inicio de sesión del correo de resumen.") from exc
    except (smtplib.SMTPRecipientsRefused, smtplib.SMTPException, TimeoutError, OSError) as exc:
        raise MailDeliveryError("No se pudo enviar el resumen al correo del equipo.") from exc


def _send_message(server: smtplib.SMTP, message: EmailMessage) -> None:
    server.send_message(message)


def send_booster_contact_email(request: BoosterContactRequest) -> bool:
    ctx = _context(request)
    if not all((config.SMTP_USERNAME, config.SMTP_PASSWORD, config.BOOSTER_CONTACT_EMAIL)):
        raise ValueError("Faltan SMTP_USERNAME, SMTP_PASSWORD o BOOSTER_CONTACT_EMAIL en .env.")

    def deliver(server: smtplib.SMTP) -> bool:
        _send_message(server, _internal_message(ctx))
        confirmation_sent = True
        try:
            _send_message(server, _customer_message(ctx))
        except (smtplib.SMTPException, TimeoutError, OSError):
            confirmation_sent = False
        return confirmation_sent

    try:
        if config.SMTP_USE_SSL:
            with smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, context=ssl.create_default_context(), timeout=20) as server:
                server.login(config.SMTP_USERNAME.strip(), config.SMTP_PASSWORD.replace(" ", ""))
                return deliver(server)
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=20) as server:
            server.ehlo()
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
            server.login(config.SMTP_USERNAME.strip(), config.SMTP_PASSWORD.replace(" ", ""))
            return deliver(server)
    except smtplib.SMTPAuthenticationError as exc:
        raise MailDeliveryError("Gmail rechazó el inicio de sesión. Comprueba que uses una contraseña de aplicación y reinicia el backend.") from exc
    except smtplib.SMTPRecipientsRefused as exc:
        raise MailDeliveryError("Gmail rechazó el correo destinatario. Comprueba BOOSTER_CONTACT_EMAIL.") from exc
    except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected, TimeoutError, OSError) as exc:
        raise MailDeliveryError("No se pudo conectar con Gmail SMTP. Comprueba internet, SMTP_HOST y SMTP_PORT.") from exc
    except smtplib.SMTPException as exc:
        raise MailDeliveryError("Gmail SMTP no aceptó el mensaje. Revisa la configuración de la cuenta.") from exc
