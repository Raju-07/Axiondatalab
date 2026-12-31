"""Comprehensive tests for Axion Data Lab public pages, forms, status endpoints, and admin."""
from unittest.mock import patch

from django.conf import settings
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from .admin import ContactInquiryAdmin, SurveyRedirectAdmin
from .models import ContactInquiry, SurveyRedirect


class PublicPagesTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()

    def test_home_page_content_and_seo(self) -> None:
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Connecting Global Brands with Verified Respondents at Scale",
        )
        self.assertContains(
            response,
            "Programmatic market research, B2B &amp; consumer panel sampling across 50+ countries.",
        )
        self.assertContains(response, "Partner With Us")
        self.assertContains(response, "Explore Global Coverage")
        self.assertContains(response, "10M+")
        self.assertContains(response, "99%")
        self.assertContains(response, "24/7")
        self.assertContains(response, "ESOMAR")
        self.assertContains(response, "GDPR")
        self.assertContains(
            response,
            f'<link rel="canonical" href="https://{settings.SITE_DOMAIN}/">',
            html=False,
        )
        self.assertContains(response, 'property="og:title"', html=False)

    def test_services_page(self) -> None:
        response = self.client.get(reverse("core:services"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Global Quantitative Sampling")
        self.assertContains(response, "B2B &amp; Niche Audience Targeting")
        self.assertContains(response, "Survey Programming &amp; Data Validation")

    def test_coverage_page(self) -> None:
        response = self.client.get(reverse("core:coverage"))
        self.assertEqual(response.status_code, 200)
        for text in (
            "North America",
            "Europe",
            "APAC",
            "United States",
            "Canada",
            "United Kingdom",
            "Germany",
            "France",
            "Spain",
            "Italy",
            "India",
            "Singapore",
            "Australia",
            "Double Opt-in Verification",
            "Geo-IP Validation",
            "Digital Fingerprinting",
            "Anti-Fraud Screening",
        ):
            self.assertContains(response, text)

    def test_legal_pages(self) -> None:
        privacy = self.client.get(reverse("core:privacy_policy"))
        self.assertEqual(privacy.status_code, 200)
        self.assertContains(privacy, "Privacy Policy")
        self.assertContains(privacy, "GDPR")
        self.assertContains(privacy, "ESOMAR")
        self.assertContains(privacy, settings.CONTACT_EMAIL)
        self.assertContains(privacy, "Last Updated")

        terms = self.client.get(reverse("core:terms_of_service"))
        self.assertEqual(terms.status_code, 200)
        self.assertContains(terms, "Terms of Service")
        self.assertContains(terms, "Last Updated")

    def test_robots_txt(self) -> None:
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
        body = response.content.decode("utf-8")
        self.assertIn("Disallow: /status/", body)
        self.assertIn(f"Disallow: /{settings.ADMIN_URL_PATH.strip('/')}/", body)
        self.assertIn(f"Sitemap: https://{settings.SITE_DOMAIN}/sitemap.xml", body)

    def test_sitemap_xml_excludes_status_and_admin(self) -> None:
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode("utf-8")
        self.assertIn("/services/", body)
        self.assertIn("/coverage/", body)
        self.assertIn("/contact/", body)
        self.assertNotIn("/status/", body)
        self.assertNotIn(settings.ADMIN_URL_PATH.strip("/"), body)

    def test_custom_404_page(self) -> None:
        response = self.client.get("/does-not-exist-page/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page Not Found", status_code=404)


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ContactFormTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()
        self.url = reverse("core:contact")

    def test_valid_submission_saves_redirects_and_emails(self) -> None:
        payload = {
            "name": "Jordan Patel",
            "company_name": "Meridian Insights Ltd",
            "work_email": "jordan@meridianinsights.com",
            "message": "Looking for feasibility on a B2B IT decision-maker study in US and UK.",
            "website": "",
        }
        response = self.client.post(
            self.url,
            data=payload,
            HTTP_CF_CONNECTING_IP="198.51.100.24",
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, self.url)
        self.assertContains(response, "Your inquiry has been received")

        inquiry = ContactInquiry.objects.get()
        self.assertEqual(inquiry.name, "Jordan Patel")
        self.assertEqual(inquiry.company_name, "Meridian Insights Ltd")
        self.assertEqual(inquiry.work_email, "jordan@meridianinsights.com")
        self.assertEqual(inquiry.ip_address, "198.51.100.24")
        self.assertFalse(inquiry.is_contacted)

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(settings.CONTACT_EMAIL, mail.outbox[0].to)

    def test_honeypot_silently_drops_spam(self) -> None:
        payload = {
            "name": "Bot User",
            "company_name": "Spam Corp",
            "work_email": "bot@spam.example",
            "message": "Automated spam message with link.",
            "website": "https://spam.example",
        }
        response = self.client.post(self.url, data=payload, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, self.url)
        self.assertEqual(ContactInquiry.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_email_shows_inline_error(self) -> None:
        payload = {
            "name": "Alex Rivera",
            "company_name": "Northstar Analytics",
            "work_email": "not-an-email",
            "message": "Requesting a sample feasibility quote for Germany.",
            "website": "",
        }
        response = self.client.post(self.url, data=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactInquiry.objects.count(), 0)
        self.assertContains(response, "Please enter a valid work email address.")

    @patch("core.utils.send_mail", side_effect=RuntimeError("SMTP down"))
    def test_smtp_outage_does_not_break_submission(self, _mock_send_mail) -> None:
        payload = {
            "name": "Elena Novak",
            "company_name": "Stratagem Research",
            "work_email": "elena@stratagem.example",
            "message": "Need multi-market B2B sample across France, Spain, and Italy.",
            "website": "",
        }
        response = self.client.post(self.url, data=payload, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, self.url)
        self.assertEqual(ContactInquiry.objects.count(), 1)


class SurveyStatusEndpointTests(TestCase):
    def setUp(self) -> None:
        self.client = Client()

    def test_all_three_statuses_without_trailing_slash(self) -> None:
        for status_key, expected_label in (
            ("complete", "Complete"),
            ("terminate", "Terminate"),
            ("quotafull", "Quota Full"),
        ):
            response = self.client.get(
                f"/status/{status_key}?pid=PID-{status_key.upper()}-001",
                HTTP_CF_CONNECTING_IP="203.0.113.10",
                HTTP_X_FORWARDED_FOR="192.0.2.5, 198.51.100.1",
                HTTP_USER_AGENT="SurveyTestAgent/1.0",
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow")
            self.assertIn("no-store", response["Cache-Control"])
            self.assertContains(
                response,
                '<meta name="robots" content="noindex, nofollow">',
                html=False,
            )
            self.assertContains(response, expected_label)
            self.assertContains(response, f"PID-{status_key.upper()}-001")

        self.assertEqual(SurveyRedirect.objects.count(), 3)
        rec = SurveyRedirect.objects.get(status="complete")
        self.assertEqual(rec.ip_address, "203.0.113.10")
        self.assertEqual(rec.user_agent, "SurveyTestAgent/1.0")

    def test_trailing_slash_also_supported(self) -> None:
        response = self.client.get(
            "/status/complete/?pid=SLASH-123",
            HTTP_X_FORWARDED_FOR="192.0.2.77, 10.0.0.1",
        )
        self.assertEqual(response.status_code, 200)
        rec = SurveyRedirect.objects.get(pid="SLASH-123")
        self.assertEqual(rec.ip_address, "192.0.2.77")

    def test_pid_truncation_and_invalid_ip_handling(self) -> None:
        long_pid = "A" * 200
        long_ua = "U" * 1500
        response = self.client.get(
            f"/status/terminate?pid={long_pid}",
            HTTP_CF_CONNECTING_IP="not-a-valid-ip",
            HTTP_X_FORWARDED_FOR="still-invalid",
            REMOTE_ADDR="127.0.0.1",
            HTTP_USER_AGENT=long_ua,
        )
        self.assertEqual(response.status_code, 200)
        rec = SurveyRedirect.objects.get()
        self.assertEqual(len(rec.pid), 128)
        self.assertEqual(len(rec.user_agent), 1024)
        self.assertEqual(rec.ip_address, "127.0.0.1")

    def test_unknown_status_returns_404(self) -> None:
        response = self.client.get("/status/invalid-status?pid=123")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(SurveyRedirect.objects.count(), 0)


class AdminCsvExportTests(TestCase):
    def setUp(self) -> None:
        self.site = AdminSite()
        self.factory = RequestFactory()
        self.user = get_user_model().objects.create_superuser(
            username="opsadmin",
            email="ops@axiondatalab.com",
            password="StrongTestPassword123!",
        )

    def test_survey_redirect_csv_export_neutralizes_formulas(self) -> None:
        SurveyRedirect.objects.create(
            pid="=HYPERLINK(\"http://bad.example\")",
            status=SurveyRedirect.Status.COMPLETE,
            ip_address="203.0.113.42",
            user_agent="Mozilla/5.0",
        )
        model_admin = SurveyRedirectAdmin(SurveyRedirect, self.site)
        request = self.factory.get("/ops-portal/")
        request.user = self.user
        response = model_admin.export_selected_to_csv(
            request, SurveyRedirect.objects.all()
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        content = response.content.decode("utf-8")
        self.assertIn("'=HYPERLINK", content)

    def test_contact_inquiry_csv_export(self) -> None:
        ContactInquiry.objects.create(
            name="Morgan Lee",
            company_name="Apex B2B",
            work_email="morgan@apexb2b.example",
            message="Interested in panel coverage for APAC.",
            ip_address="198.51.100.8",
        )
        model_admin = ContactInquiryAdmin(ContactInquiry, self.site)
        request = self.factory.get("/ops-portal/")
        request.user = self.user
        response = model_admin.export_selected_to_csv(
            request, ContactInquiry.objects.all()
        )
        self.assertEqual(response.status_code, 200)
        content = response.content.decode("utf-8")
        self.assertIn("Apex B2B", content)
        self.assertIn("morgan@apexb2b.example", content)
