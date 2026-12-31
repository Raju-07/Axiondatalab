"""Global template context processor for Axion Data Lab brand identity."""
from django.conf import settings
from django.http import HttpRequest


def site_identity(request: HttpRequest) -> dict[str, str]:
    """Expose brand settings globally to all Django templates."""
    canonical_url = f"https://{settings.SITE_DOMAIN}{request.path}"
    return {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_DOMAIN": settings.SITE_DOMAIN,
        "SITE_URL": settings.SITE_URL,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "CANONICAL_URL": canonical_url,
    }
