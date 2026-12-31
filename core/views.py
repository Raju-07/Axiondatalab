"""Views for Axion Data Lab public pages, contact form, SEO files, and survey redirects."""
from django.conf import settings
from django.contrib import messages
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .forms import ContactInquiryForm
from .models import SurveyRedirect
from .utils import (
    get_client_ip,
    sanitize_pid,
    send_contact_notification,
    truncate_user_agent,
)

STATUS_METADATA: dict[str, dict[str, str]] = {
    SurveyRedirect.Status.COMPLETE: {
        "label": "Complete",
        "heading": "Thank You — Response Recorded",
        "description": (
            "Your survey completion has been logged successfully. "
            "You may now close this browser window."
        ),
        "badge_class": (
            "border-emerald-300 bg-emerald-50 text-emerald-900 "
            "dark:border-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-200"
        ),
    },
    SurveyRedirect.Status.TERMINATE: {
        "label": "Terminate",
        "heading": "Status Recorded — Survey Ended",
        "description": (
            "Thank you for your time. Based on the study criteria, this session has concluded "
            "and your status has been recorded. You may now close this browser window."
        ),
        "badge_class": (
            "border-slate-300 bg-slate-100 text-slate-800 "
            "dark:border-slate-700 dark:bg-slate-800/80 dark:text-slate-200"
        ),
    },
    SurveyRedirect.Status.QUOTAFULL: {
        "label": "Quota Full",
        "heading": "Status Recorded — Study Quota Reached",
        "description": (
            "Thank you for your participation. The required sample quota for your profile has "
            "already been reached and your status has been recorded. You may now close this browser window."
        ),
        "badge_class": (
            "border-amber-300 bg-amber-50 text-amber-900 "
            "dark:border-amber-800 dark:bg-amber-950/60 dark:text-amber-200"
        ),
    },
}


@require_GET
def home(request: HttpRequest) -> HttpResponse:
    """Render the corporate home page."""
    return render(request, "core/home.html", {"active_nav": "home"})


@require_GET
def services(request: HttpRequest) -> HttpResponse:
    """Render the services overview page."""
    return render(request, "core/services.html", {"active_nav": "services"})


@require_GET
def coverage(request: HttpRequest) -> HttpResponse:
    """Render the global panel coverage and quality pillars page."""
    regions = [
        {
            "name": "North America",
            "markets": "United States, Canada",
            "codes": ["US", "CA"],
            "focus": "B2C General Population, IT & Enterprise Decision-Makers, Healthcare",
        },
        {
            "name": "Europe",
            "markets": "United Kingdom, Germany, France, Spain, Italy",
            "codes": ["UK", "DE", "FR", "ES", "IT"],
            "focus": "GDPR-Aligned Consumer Panels, Financial Services, SMB Leadership",
        },
        {
            "name": "APAC",
            "markets": "India, Singapore, Australia",
            "codes": ["IN", "SG", "AU"],
            "focus": "Digital Consumers, Regional B2B Buyers, High-Volume Quantitative Tracking",
        },
    ]
    return render(
        request,
        "core/coverage.html",
        {"active_nav": "coverage", "regions": regions},
    )


@require_GET
def privacy_policy(request: HttpRequest) -> HttpResponse:
    """Render the GDPR & ESOMAR aligned privacy policy."""
    return render(
        request,
        "core/privacy_policy.html",
        {"active_nav": "privacy", "last_updated": "January 15, 2026"},
    )


@require_GET
def terms_of_service(request: HttpRequest) -> HttpResponse:
    """Render the B2B terms of service."""
    return render(
        request,
        "core/terms_of_service.html",
        {"active_nav": "terms", "last_updated": "January 15, 2026"},
    )


@require_http_methods(["GET", "POST"])
def contact(request: HttpRequest) -> HttpResponse:
    """Handle B2B partnership inquiries using the Post/Redirect/Get pattern."""
    if request.method == "POST":
        form = ContactInquiryForm(request.POST)
        if form.is_valid():
            if form.is_spam():
                # Silently accept honeypot submissions without storing or emailing
                messages.success(
                    request,
                    "Thank you for reaching out. Our partnerships team will respond shortly.",
                )
                return redirect("core:contact")

            inquiry = form.save(commit=False)
            inquiry.ip_address = get_client_ip(request)
            inquiry.save()

            send_contact_notification(inquiry)

            messages.success(
                request,
                "Thank you. Your inquiry has been received by our partnerships team. "
                "We typically respond within one business day.",
            )
            return redirect("core:contact")
    else:
        form = ContactInquiryForm()

    return render(
        request,
        "core/contact.html",
        {"active_nav": "contact", "form": form},
    )


@require_GET
def survey_status(request: HttpRequest, status_type: str) -> HttpResponse:
    """
    Record survey redirect events (/status/complete, /status/terminate, /status/quotafull).

    Adds strict X-Robots-Tag and Cache-Control headers to prevent indexing and
    proxy caching of participant-specific URLs.
    """
    normalized_status = status_type.strip().lower()
    meta = STATUS_METADATA.get(normalized_status)
    if meta is None:
        raise Http404("Unknown survey redirect status.")

    pid = sanitize_pid(request.GET.get("pid", ""), max_length=128)
    ip_address = get_client_ip(request)
    user_agent = truncate_user_agent(request.META.get("HTTP_USER_AGENT", ""), max_length=1024)

    SurveyRedirect.objects.create(
        pid=pid,
        status=normalized_status,
        ip_address=ip_address,
        user_agent=user_agent,
    )

    response = render(
        request,
        "core/status.html",
        {
            "status_key": normalized_status,
            "status_label": meta["label"],
            "status_heading": meta["heading"],
            "status_description": meta["description"],
            "status_badge_class": meta["badge_class"],
            "pid": pid,
        },
    )
    response["X-Robots-Tag"] = "noindex, nofollow"
    response["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
    response["Pragma"] = "no-cache"
    return response


@require_GET
def robots_txt(request: HttpRequest) -> HttpResponse:
    """Serve robots.txt disallowing respondent redirect endpoints and the admin route."""
    admin_prefix = settings.ADMIN_URL_PATH.strip("/")
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /status/",
        f"Disallow: /{admin_prefix}/",
        "",
        f"Sitemap: https://{settings.SITE_DOMAIN}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def custom_404(request: HttpRequest, exception: Exception) -> HttpResponse:
    """Render branded flat B2B 404 page."""
    return render(request, "404.html", status=404)


def custom_500(request: HttpRequest) -> HttpResponse:
    """Render branded flat B2B 500 page."""
    return render(request, "500.html", status=500)
