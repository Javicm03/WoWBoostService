"""Send service-specific booster contact emails without logging customer PII."""
from email.message import EmailMessage
from html import escape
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


def send_booster_contact_email(request: BoosterContactRequest) -> None:
    service_description = SERVICE_COPY.get(request.service)
    if not service_description:
        raise ValueError("El servicio seleccionado no está disponible.")
    if not all((config.SMTP_USERNAME, config.SMTP_PASSWORD, config.BOOSTER_CONTACT_EMAIL)):
        raise ValueError("Faltan SMTP_USERNAME, SMTP_PASSWORD o BOOSTER_CONTACT_EMAIL en .env.")

    name = request.name.strip()
    email = request.email.strip()
    details = request.details.strip() or "El cliente todavía no ha añadido detalles adicionales."
    subject = f"[Azeroth Boosters] Nueva consulta: {request.service}"
    plain_body = f"""Hola Insanity,

Un cliente quiere contactar contigo para consultar un servicio de Azeroth Boosters.

SERVICIO SOLICITADO
{request.service}
{service_description}

DATOS DEL CLIENTE
Nombre: {name}
Correo para responder: {email}

LO QUE NOS HA CONTADO
{details}

Puedes responder directamente a este correo; la dirección del cliente está configurada como Reply-To.
Esta solicitud es una consulta inicial: el precio, la disponibilidad y cualquier reserva quedan pendientes de confirmación.

Azeroth Boosters · Solicitud de contacto
"""

    safe_name = escape(name)
    safe_email = escape(email)
    safe_service = escape(request.service)
    safe_description = escape(service_description)
    safe_details = escape(details).replace("\n", "<br>")
    html_body = f"""<!doctype html>
<html lang="es"><body style="margin:0;padding:32px 12px;background:#10151d;font-family:Arial,sans-serif;color:#e9e5dc">
  <table role="presentation" style="width:100%;max-width:640px;margin:auto;border-collapse:collapse;background:#171e28;border:1px solid #34414d;border-radius:16px;overflow:hidden">
    <tr><td style="padding:24px 30px;background:#202a35;border-bottom:1px solid #48505a">
      <div style="color:#e6b951;font-size:12px;font-weight:bold;letter-spacing:3px">AZEROTH BOOSTERS</div>
      <h1 style="margin:12px 0 0;font-size:23px;color:#f3eee3">Nueva solicitud de contacto</h1>
    </td></tr>
    <tr><td style="padding:26px 30px">
      <p style="margin:0 0 18px;line-height:1.65">Hola Insanity, <strong>{safe_name}</strong> quiere contactar contigo para consultar un servicio.</p>
      <div style="padding:17px 18px;border:1px solid #55492f;border-radius:12px;background:#211f1a">
        <div style="color:#c4a75f;font-size:11px;font-weight:bold;letter-spacing:1.5px">SERVICIO SOLICITADO</div>
        <h2 style="margin:8px 0;color:#f3d27e;font-size:20px">{safe_service}</h2>
        <p style="margin:0;color:#c6c4bd;line-height:1.6">{safe_description}</p>
      </div>
      <h3 style="margin:24px 0 10px;color:#f0d18a;font-size:13px;letter-spacing:1px">DATOS DEL CLIENTE</h3>
      <p style="margin:5px 0;color:#dedbd4">Nombre: {safe_name}<br>Correo: <a href="mailto:{safe_email}" style="color:#84d5e8">{safe_email}</a></p>
      <h3 style="margin:23px 0 9px;color:#f0d18a;font-size:13px;letter-spacing:1px">DETALLES DE LA CONSULTA</h3>
      <div style="padding:14px 16px;border-left:3px solid #c59a42;background:#111821;color:#d4d5d3;line-height:1.7">{safe_details}</div>
      <p style="margin:22px 0 0;color:#9fa6ad;font-size:13px;line-height:1.65">Puedes responder directamente a este correo: la dirección del cliente está configurada como Reply-To. El precio, la disponibilidad y cualquier reserva quedan pendientes de confirmación.</p>
    </td></tr>
    <tr><td style="padding:17px 30px;border-top:1px solid #303945;color:#818994;font-size:11px">Azeroth Boosters · Solicitud de contacto</td></tr>
  </table>
</body></html>"""

    from_email = config.SMTP_FROM_EMAIL.strip() or config.SMTP_USERNAME.strip()
    from_header = from_email if "<" in from_email else f"Azeroth Boosters <{from_email}>"
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = from_header
    message["To"] = config.BOOSTER_CONTACT_EMAIL.strip()
    message["Reply-To"] = email
    message.set_content(plain_body)
    message.add_alternative(html_body, subtype="html")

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
        raise MailDeliveryError("Gmail rechazó el inicio de sesión. Comprueba que uses una contraseña de aplicación y reinicia el backend.") from exc
    except smtplib.SMTPRecipientsRefused as exc:
        raise MailDeliveryError("Gmail rechazó el correo destinatario. Comprueba BOOSTER_CONTACT_EMAIL.") from exc
    except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected, TimeoutError, OSError) as exc:
        raise MailDeliveryError("No se pudo conectar con Gmail SMTP. Comprueba internet, SMTP_HOST y SMTP_PORT.") from exc
    except smtplib.SMTPException as exc:
        raise MailDeliveryError("Gmail SMTP no aceptó el mensaje. Revisa la configuración de la cuenta.") from exc
