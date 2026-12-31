"""Compatibility WSGI entrypoint for hosts running `gunicorn app:app`.

The canonical deployment commands are:
  Build: bash build.sh
  Start: gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
(configured in render.yaml).
"""
import fcntl
import os
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")


def _bootstrap_if_needed() -> None:
    """Ensure staticfiles and migrations exist when build.sh was skipped."""
    if not os.environ.get("RENDER"):
        return

    import django
    from django.core.management import call_command

    base_dir = Path(__file__).resolve().parent
    static_css = base_dir / "staticfiles" / "css" / "app.min.css"

    django.setup()
    lock_path = Path("/tmp/axiondatalab_boot.lock")
    with lock_path.open("w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        if not static_css.exists():
            call_command("collectstatic", interactive=False, verbosity=0)
        call_command("migrate", interactive=False, verbosity=0)


_bootstrap_if_needed()

from config.wsgi import application  # noqa: E402

app = application
