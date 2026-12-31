"""Root URL configuration for Axion Data Lab."""
from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from core.sitemaps import StaticViewSitemap
from core.views import robots_txt

sitemaps = {
    "static": StaticViewSitemap,
}

# Normalize admin URL path so it always ends with a single trailing slash
admin_path = settings.ADMIN_URL_PATH.strip("/")
admin_url = f"{admin_path}/" if admin_path else "ops-portal/"

admin.site.site_header = f"{settings.SITE_NAME} Operations"
admin.site.site_title = f"{settings.SITE_NAME} Admin"
admin.site.index_title = "Research Operations & Inquiries"

urlpatterns = [
    path(admin_url, admin.site.urls),
    path("robots.txt", robots_txt, name="robots_txt"),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    path("", include("core.urls")),
]

handler404 = "core.views.custom_404"
handler500 = "core.views.custom_500"
