"""Database models for survey redirect logging and B2B contact inquiries."""
from django.db import models


class SurveyRedirect(models.Model):
    """Logs incoming respondent redirect events from partner survey platforms."""

    class Status(models.TextChoices):
        COMPLETE = "complete", "Complete"
        TERMINATE = "terminate", "Terminate"
        QUOTAFULL = "quotafull", "Quota Full"

    pid = models.CharField(
        "Participant ID (PID)",
        max_length=128,
        blank=True,
        db_index=True,
        help_text="Participant or respondent reference identifier passed via query string.",
    )
    status = models.CharField(
        "Status",
        max_length=20,
        choices=Status.choices,
        db_index=True,
    )
    ip_address = models.GenericIPAddressField(
        "IP Address",
        null=True,
        blank=True,
    )
    user_agent = models.TextField(
        "User Agent",
        blank=True,
    )
    created_at = models.DateTimeField(
        "Recorded At",
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Survey Redirect"
        verbose_name_plural = "Survey Redirects"
        indexes = [
            models.Index(fields=["status", "created_at"], name="sr_status_created_idx"),
        ]

    def __str__(self) -> str:
        ref = self.pid or "no-pid"
        return f"{self.get_status_display()} ({ref})"


class ContactInquiry(models.Model):
    """Stores inbound B2B partnership and feasibility quote inquiries."""

    name = models.CharField("Full Name", max_length=150)
    company_name = models.CharField("Company Name", max_length=200)
    work_email = models.EmailField("Work Email", max_length=254)
    message = models.TextField("Message", max_length=5000)
    ip_address = models.GenericIPAddressField("IP Address", null=True, blank=True)
    created_at = models.DateTimeField("Submitted At", auto_now_add=True, db_index=True)
    is_contacted = models.BooleanField(
        "Contacted",
        default=False,
        db_index=True,
        help_text="Mark as contacted after follow-up by the partnerships team.",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact Inquiry"
        verbose_name_plural = "Contact Inquiries"

    def __str__(self) -> str:
        return f"{self.company_name} — {self.name}"
