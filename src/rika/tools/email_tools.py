from email.header import decode_header
from email.mime.text import MIMEText
from email.utils import parsedate_to_datetime
import email
import imaplib
import logging
import smtplib
import time
from rika.config import CONTACT_LIST
from rika.config import EMAIL
from rika.config import EMAIL_PASSWORD
from rika.config import IMAP_SERVERS
from rika.config import SMTP_PORT
from rika.config import SMTP_SERVER
from rika.config import USER_EMAIL
from rika.mailconfig import is_configured
from rika.logs import log
from rika.notifications import sendNotification


logger = logging.getLogger(__name__)

def _decode_header(value: str) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    result = []
    for part, charset in parts:
        if isinstance(part, bytes):
            result.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            result.append(str(part))
    return " ".join(result).strip()

def _extract_body(msg: email.message.Message) -> dict:
    plain, html = [], []
    if msg.is_multipart():
        for part in msg.walk():
            if "attachment" in str(part.get("Content-Disposition", "")):
                continue
            payload = part.get_payload(decode=True)
            if payload is None:
                continue
            charset = part.get_content_charset() or "utf-8"
            text = payload.decode(charset, errors="replace")
            if part.get_content_type() == "text/plain":
                plain.append(text)
            elif part.get_content_type() == "text/html":
                html.append(text)
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            text = payload.decode(charset, errors="replace")
            if msg.get_content_type() == "text/html":
                html.append(text)
            else:
                plain.append(text)
    return {"plain": "\n".join(plain).strip(), "html": "\n".join(html).strip()}

def _get_attachments(msg: email.message.Message) -> list:
    attachments = []
    if msg.is_multipart():
        for part in msg.walk():
            if "attachment" in str(part.get("Content-Disposition", "")):
                attachments.append(_decode_header(part.get_filename() or "unknown"))
    return attachments

def _connect(host: str, port: int, address: str, password: str) -> imaplib.IMAP4_SSL:
    """Open a fresh authenticated IMAP connection."""
    imap = imaplib.IMAP4_SSL(host, port)
    imap.login(address, password)
    return imap

def _safe_logout(imap: imaplib.IMAP4_SSL) -> None:
    """Best-effort close/logout — never raises."""
    try:
        imap.close()
    except Exception:
        pass
    try:
        imap.logout()
    except Exception:
        pass

def getEmail(
    address: str,
    password: str,
    folder: str = "INBOX",
    retries: int = 3,
    retry_delay: float = 2.0,
) -> list[dict]:
    """
    Retourne un array de dicts représentant chaque email non lu.

    Paramètres
    ----------
    address     : adresse email complète (ex: moi@gmail.com)
    password    : mot de passe d'application
    folder      : dossier IMAP à lire (INBOX par défaut)
    retries     : nombre de tentatives en cas d'erreur IMAP
    retry_delay : secondes d'attente entre chaque tentative

    Retour
    ------
    [
        {
            "id":           "42",
            "date":         "2024-03-15T10:30:00+00:00",
            "from":         "Alice <alice@example.com>",
            "to":           "Bob <bob@example.com>",
            "subject":      "Bonjour",
            "content-plain": "Contenu texte brut",
            "content-HTML":  "<p>Contenu HTML</p>",
            "attachments":  ["document.pdf"]
        },
        ...
    ]
    """
    if not is_configured(address, password):
        return []  # boîte non configurée (rika setup) : rien à lire, aucune connexion tentée
    domain = address.split("@")[-1].lower()
    host, port = IMAP_SERVERS.get(domain, (f"imap.{domain}", 993))

    last_exc: Exception | None = None

    for attempt in range(1, retries + 1):
        imap: imaplib.IMAP4_SSL | None = None
        try:
            imap = _connect(host, port, address, password)
            imap.select(folder)

            _, data = imap.search(None, "UNSEEN")
            ids = data[0].split()

            emails = []
            for uid in ids:
                _, raw = imap.fetch(uid, "(RFC822)")
                if not raw or raw[0] is None:
                    continue
                msg = email.message_from_bytes(raw[0][1])
                body = _extract_body(msg)

                date_str = msg.get("Date", "")
                try:
                    date = parsedate_to_datetime(date_str).isoformat()
                except Exception:
                    date = date_str

                emails.append({
                    "id":            uid.decode(),
                    "date":          date,
                    "from":          _decode_header(msg.get("From", "")),
                    "to":            _decode_header(msg.get("To", "")),
                    "subject":       _decode_header(msg.get("Subject", "")),
                    "content-plain": body["plain"],
                    "content-HTML":  body["html"],
                    "attachments":   _get_attachments(msg),
                })

            return emails  # success — exit immediately

        except (imaplib.IMAP4.abort, imaplib.IMAP4.error, OSError) as exc:
            last_exc = exc
            logger.warning("IMAP attempt %d/%d failed: %s", attempt, retries, exc)
            if imap is not None:
                _safe_logout(imap)
            if attempt < retries:
                time.sleep(retry_delay)

    return []

# =====================
# TOOL: sendEmail
# =====================
def sendEmail( receiver: str, subject: str, text: str ):
    if receiver == "user-email":
        receiver = USER_EMAIL
    else:
        found = False
        for contact in CONTACT_LIST:
            if receiver == contact["name"]:
                receiver = contact["email"]
                found = True
                break
        if receiver.find( '@' ) != -1 and receiver.find( ".com" ) != -1:
            found = True
        if not found:
            return f"aucun contact trouvé pour {receiver}", True
    if not is_configured( EMAIL, EMAIL_PASSWORD ):
        return "aucune adresse email configurée pour l'agent (lancez `rika settings`)", True
    msg = MIMEText( text )
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = receiver

    # print( f"{receiver=}, {subject=}, {text=}" )

    try:
        with smtplib.SMTP( SMTP_SERVER, SMTP_PORT ) as server:
            server.starttls()
            server.login( EMAIL, EMAIL_PASSWORD )
            server.sendmail( EMAIL, receiver, msg.as_string() )
        sendNotification( f"email envoyé à {receiver}" )
        log( "Email sent", "", 'info' )
    except Exception as e:
        log( "Email error", str( e ), 'error' )
        return "Envoie du courriel raté", True
    
    return "Envoie du courriel réussi", False

