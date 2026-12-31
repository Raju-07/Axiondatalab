"""Django Admin configuration with CSV export actions for Axion Data Lab."""
import csv
from collections.abc import Sequence

from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.utils import timezone

from .models import ContactInquiry, SurveyRedirect
from .utils import sanitize_csv_cell


class ExportCsvMixin:
    """Adds a formula-safe CSV export action to ModelAdmin classes."""

    csv_export_fields: Sequence[str] = ()
    csv_filename_prefix: str = "export"

    @admin.action(description="Export Selected to CSV")
    def export_selected_to_csv(
        self, request: HttpRequest, queryset: QuerySet
    ) -> HttpResponse:
        timestamp = timezone.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.csv_filename_prefix}_{timestamp}.csv"

        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        response["X-Content-Type-Options"] = "nosniff"

        writer = csv.writer(response)
        fields = list(self.csv_export_fields)
        writer.writerow(fields)

        for obj in queryset.iterator(chunk_size=500):
            row = []
            for field in fields:
                value = getattr(obj, field, "")
                row.append(sanitize_csv_cell(value))
            writer.writerow(row)

        return response


@admin.register(SurveyRedirect)
class SurveyRedirectAdmin(ExportCsvMixin, admin.ModelAdmin):
    csv_export_fields = ("id", "pid", "status", "ip_address", "user_agent", "created_at")
    csv_filename_prefix = "survey_redirects"

    list_display = ("pid_display", "status", "ip_address", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("pid", "ip_address", "user_agent")
    readonly_fields = ("pid", "status", "ip_address", "user_agent", "created_at")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_per_page = 50
    actions = ("export_selected_to_csv",)

    @admin.display(description="Participant ID (PID)", ordering="pid")
    def pid_display(self, obj: SurveyRedirect) -> str:
        return obj.pid or "—"


@admin.register(ContactInquiry)
class ContactInquiryAdmin(ExportCsvMixin, admin.ModelAdmin):
    csv_export_fields = (
        "id",
        "name",
        "company_name",
        "work_email",
        "message",
        "ip_address",
        "is_contacted",
        "created_at",
    )
    csv_filename_prefix = "contact_inquiries"

    list_display = ("company_name", "name", "work_email", "is_contacted", "created_at")
    list_filter = ("is_contacted", "created_at")
    list_editable = ("is_contacted",)
    search_fields = ("company_name", "work_email", "name", "message")
    readonly_fields = ("name", "company_name", "work_email", "message", "ip_address", "created_at")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_per_page = 50
    actions = ("export_selected_to_csv",)
