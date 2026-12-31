# Generated for Axion Data Lab core models.
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="ContactInquiry",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=150, verbose_name="Full Name")),
                (
                    "company_name",
                    models.CharField(max_length=200, verbose_name="Company Name"),
                ),
                (
                    "work_email",
                    models.EmailField(max_length=254, verbose_name="Work Email"),
                ),
                ("message", models.TextField(max_length=5000, verbose_name="Message")),
                (
                    "ip_address",
                    models.GenericIPAddressField(
                        blank=True, null=True, verbose_name="IP Address"
                    ),
                ),
                (
                    "created_at",
                    models.DateTimeField(
                        auto_now_add=True, db_index=True, verbose_name="Submitted At"
                    ),
                ),
                (
                    "is_contacted",
                    models.BooleanField(
                        db_index=True,
                        default=False,
                        help_text="Mark as contacted after follow-up by the partnerships team.",
                        verbose_name="Contacted",
                    ),
                ),
            ],
            options={
                "verbose_name": "Contact Inquiry",
                "verbose_name_plural": "Contact Inquiries",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="SurveyRedirect",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "pid",
                    models.CharField(
                        blank=True,
                        db_index=True,
                        help_text="Participant or respondent reference identifier passed via query string.",
                        max_length=128,
                        verbose_name="Participant ID (PID)",
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("complete", "Complete"),
                            ("terminate", "Terminate"),
                            ("quotafull", "Quota Full"),
                        ],
                        db_index=True,
                        max_length=20,
                        verbose_name="Status",
                    ),
                ),
                (
                    "ip_address",
                    models.GenericIPAddressField(
                        blank=True, null=True, verbose_name="IP Address"
                    ),
                ),
                ("user_agent", models.TextField(blank=True, verbose_name="User Agent")),
                (
                    "created_at",
                    models.DateTimeField(
                        auto_now_add=True, db_index=True, verbose_name="Recorded At"
                    ),
                ),
            ],
            options={
                "verbose_name": "Survey Redirect",
                "verbose_name_plural": "Survey Redirects",
                "ordering": ["-created_at"],
                "indexes": [
                    models.Index(
                        fields=["status", "created_at"], name="sr_status_created_idx"
                    ),
                ],
            },
        ),
    ]
