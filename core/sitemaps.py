"""XML sitemap covering only public-facing corporate pages."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    """Generates sitemap entries for public pages, excluding /status/ and admin."""

    protocol = "https"
    changefreq = "monthly"

    _priority_map = {
        "core:home": 1.0,
        "core:services": 0.9,
        "core:coverage": 0.9,
        "core:contact": 0.8,
        "core:privacy_policy": 0.3,
        "core:terms_of_service": 0.3,
    }

    def items(self) -> list[str]:
        return [
            "core:home",
            "core:services",
            "core:coverage",
            "core:contact",
            "core:privacy_policy",
            "core:terms_of_service",
        ]

    def location(self, item: str) -> str:
        return reverse(item)

    def priority(self, item: str) -> float:
        return self._priority_map.get(item, 0.5)
