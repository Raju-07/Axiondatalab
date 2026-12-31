"""URL routing for the core application."""
from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("coverage/", views.coverage, name="coverage"),
    path("privacy-policy/", views.privacy_policy, name="privacy_policy"),
    path("terms-of-service/", views.terms_of_service, name="terms_of_service"),
    path("contact/", views.contact, name="contact"),
    # Handle survey redirect endpoints both with and without trailing slash to avoid 301 hops
    path("status/<str:status_type>", views.survey_status, name="survey_status_noslash"),
    path("status/<str:status_type>/", views.survey_status, name="survey_status"),
]
