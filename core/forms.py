"""Forms for B2B contact inquiries with honeypot spam protection."""
from django import forms

from .models import ContactInquiry

_INPUT_CLASSES = (
    "w-full rounded-sm border border-line-light bg-canvas-light px-3.5 py-2.5 "
    "text-sm text-slate-900 placeholder-slate-400 transition-colors "
    "focus:border-brand focus:outline-none focus:ring-1 focus:ring-brand "
    "dark:border-line-dark dark:bg-canvas-dark dark:text-slate-100 "
    "dark:placeholder-slate-500 dark:focus:border-brand-darkText dark:focus:ring-brand-darkText"
)


class ContactInquiryForm(forms.ModelForm):
    """Validated B2B contact form with an invisible honeypot field."""

    # Honeypot field: must remain blank for legitimate human submissions.
    website = forms.CharField(
        required=False,
        label="Website",
        widget=forms.TextInput(
            attrs={
                "tabindex": "-1",
                "autocomplete": "off",
                "aria-hidden": "true",
            }
        ),
    )

    class Meta:
        model = ContactInquiry
        fields = ["name", "company_name", "work_email", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": _INPUT_CLASSES,
                    "placeholder": "Jane Doe",
                    "autocomplete": "name",
                    "required": True,
                }
            ),
            "company_name": forms.TextInput(
                attrs={
                    "class": _INPUT_CLASSES,
                    "placeholder": "Acme Research Partners",
                    "autocomplete": "organization",
                    "required": True,
                }
            ),
            "work_email": forms.EmailInput(
                attrs={
                    "class": _INPUT_CLASSES,
                    "placeholder": "jane.doe@company.com",
                    "autocomplete": "email",
                    "required": True,
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "class": f"{_INPUT_CLASSES} min-h-[140px] resize-y",
                    "placeholder": (
                        "Share your target markets, audience criteria, estimated sample size, "
                        "and desired timeline."
                    ),
                    "rows": 5,
                    "required": True,
                }
            ),
        }
        error_messages = {
            "name": {"required": "Please enter your full name."},
            "company_name": {"required": "Please enter your company name."},
            "work_email": {
                "required": "Please enter your work email address.",
                "invalid": "Please enter a valid work email address.",
            },
            "message": {"required": "Please include brief details about your inquiry."},
        }

    def clean_name(self) -> str:
        value = self.cleaned_data.get("name", "").strip()
        if len(value) < 2:
            raise forms.ValidationError("Please enter your full name (at least 2 characters).")
        return value

    def clean_company_name(self) -> str:
        value = self.cleaned_data.get("company_name", "").strip()
        if len(value) < 2:
            raise forms.ValidationError("Please enter your company name.")
        return value

    def clean_work_email(self) -> str:
        return self.cleaned_data.get("work_email", "").strip().lower()

    def clean_message(self) -> str:
        value = self.cleaned_data.get("message", "").strip()
        if len(value) < 10:
            raise forms.ValidationError(
                "Please provide at least 10 characters describing your research request."
            )
        return value

    def is_spam(self) -> bool:
        """Return True if the hidden honeypot field was populated."""
        return bool(self.cleaned_data.get("website", "").strip())
