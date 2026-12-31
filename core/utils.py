"""Utility helpers for IP extraction, input sanitization, CSV safety, and email alerts."""
import ipaddress
import json
import logging
import re
import urllib.error
import urllib.request
from typing import Any

from django.conf import settings
from django.core.mail import send_mail
from django.http import HttpRequest

logger = logging.getLogger(__name__)

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")


def _parse_valid_ip(candidate: str) -> str | None:
    """Return a normalized IPv4/IPv6 string if valid, otherwise None."""
    cleaned = candidate.strip()
    if not cleaned:
        return None
    try:
        return str(ipaddress.ip_address(cleaned))
    except ValueError:
        return None


def get_client_ip(request: HttpRequest) -> str | None:
    """
    Extract the real client IP address safely.

    Priority order:
      1. CF-Connecting-IP (when TRUST_CLOUDFLARE_HEADERS is enabled)
      2. First valid IP in X-Forwarded-For
      3. REMOTE_ADDR
    """
    if getattr(settings, "TRUST_CLOUDFLARE_HEADERS", True):
        cf_ip = request.META.get("HTTP_CF_CONNECTING_IP", "")
        parsed = _parse_valid_ip(cf_ip)
        if parsed:
            return parsed

    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded_for:
        first_ip = forwarded_for.split(",")[0]
        parsed = _parse_valid_ip(first_ip)
        if parsed:
            return parsed

    remote_addr = request.META.get("REMOTE_ADDR", "")
    return _parse_valid_ip(remote_addr)


def sanitize_pid(raw_pid: str, max_length: int = 128) -> str:
    """Strip whitespace and control characters from a PID and enforce max length."""
    cleaned = _CONTROL_CHARS_RE.sub("", (raw_pid or "")).strip()
    return cleaned[:max_length]


def truncate_user_agent(raw_ua: str, max_length: int = 1024) -> str:
    """Sanitize and safely truncate an HTTP User-Agent header value."""
    cleaned = _CONTROL_CHARS_RE.sub(" ", (raw_ua or "")).strip()
    return cleaned[:max_length]


def sanitize_csv_cell(value: Any) -> str:
    """Protect exported CSV files against spreadsheet formula injection."""
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return f"'{text}"
    return text


def send_contact_notification(inquiry: Any) -> bool:
    """
    Notify the partnerships mailbox of a new ContactInquiry.

    Uses Resend HTTP API if RESEND_API_KEY is configured, otherwise falls back
    to Django's configured SMTP/email backend. Never raises exceptions so an
    email outage cannot fail a valid user submission.
    """
    subject = f"New B2B Inquiry: {inquiry.company_name} ({inquiry.name})"
    body = (
        f"A new partnership inquiry has been submitted on {settings.SITE_NAME}.\n\n"
        f"Name: {inquiry.name}\n"
        f"Company: {inquiry.company_name}\n"
        f"Work Email: {inquiry.work_email}\n"
        f"IP Address: {inquiry.ip_address or 'Unavailable'}\n"
        f"Submitted At: {inquiry.created_at:%Y-%m-%d %H:%M:%S UTC}\n\n"
        f"Message:\n{inquiry.message}\n"
    )
    recipient = settings.CONTACT_EMAIL

    if settings.RESEND_API_KEY:
        try:
            payload = json.dumps(
                {
                    "from": settings.RESEND_FROM_EMAIL,
                    "to": [recipient],
                    "reply_to": inquiry.work_email,
                    "subject": subject,
                    "text": body,
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                url="https://api.resend.com/emails",
                data=payload,
                headers={
                    "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=settings.EMAIL_TIMEOUT) as resp:
                if 200 <= resp.status < 300:
                    return True
                logger.error("Resend API returned non-2xx status: %s", resp.status)
                return False
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            logger.error("Failed to send inquiry email via Resend: %s", exc)
            return False

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
        return True
    except Exception as exc:  # pragma: no cover - defensive guard for SMTP outages
        logger.error("Failed to send inquiry email via SMTP: %s", exc)
        return False
