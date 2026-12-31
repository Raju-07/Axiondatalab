# Axion Data Lab — Corporate B2B Market Research Website

Production-ready B2B market research and programmatic data collection website for **Axion Data Lab** (`axiondatalab.com`), built with **Django 5.2 LTS**, **PostgreSQL**, **Django Templates**, and **Tailwind CSS** (compiled to a single minified stylesheet).

---

## Key Features

- **Zero-Gradient Corporate B2B Design:** Flat, high-contrast aesthetic modeled on established research suppliers with Light Mode (default) and Dark Mode toggle persisted in `localStorage`.
- **Centralized Brand Configuration:** `SITE_NAME`, `SITE_DOMAIN`, and `CONTACT_EMAIL` loaded once from environment variables via `config/settings/base.py` and exposed globally by `core/context_processors.py`.
- **Core Pages & Legal Documentation:**
  - `/` — Home (hero, stats bar, 3-step methodology, ESOMAR/GDPR compliance strip)
  - `/services/` — Global Quantitative Sampling, B2B & Niche Audience Targeting, Survey Programming & Data Validation
  - `/coverage/` — Regional coverage table (North America, Europe, APAC) and 4 Quality Pillars
  - `/privacy-policy/` — GDPR & ESOMAR-aligned privacy policy with sticky desktop table of contents
  - `/terms-of-service/` — Standard B2B commercial terms with sticky desktop table of contents
  - `/contact/` — Validated B2B inquiry form saved to PostgreSQL with PRG pattern, hidden honeypot spam protection, and safe SMTP / Resend email alerts
- **Programmatic Survey Redirect Endpoints:**
  - `/status/complete?pid=<PID>`
  - `/status/terminate?pid=<PID>`
  - `/status/quotafull?pid=<PID>`
  - Handles requests both with and without trailing slashes directly (no 301 redirect hops).
  - Resolves real client IP (`CF-Connecting-IP` → first `X-Forwarded-For` → `REMOTE_ADDR`), validates IP syntax, truncates `pid` (128 chars) and `user_agent` (1024 chars), logs to PostgreSQL, and sends `X-Robots-Tag: noindex, nofollow`, `<meta name="robots" content="noindex, nofollow">`, and `Cache-Control: no-store`.
- **Admin Operations Portal:**
  - Served at a configurable non-standard path (`ADMIN_URL_PATH`, default `ops-portal/`).
  - Filters, search, read-only audit fields, and formula-safe **Export Selected to CSV** actions for both `SurveyRedirect` and `ContactInquiry`.
- **SEO & Hardening:**
  - Dynamic `/robots.txt` disallowing `/status/` and the configured admin path.
  - Auto-generated `/sitemap.xml` covering only public pages.
  - Branded `404.html` and `500.html` error pages.
  - Strict production settings (`DEBUG=False`, HSTS, SSL redirect, secure cookies, `X-Frame-Options: DENY`, `nosniff`, `WhiteNoise`).

---

## Project Structure

```text
Axiondatalab/
├── assets/css/input.css          # Tailwind CSS source
├── config/
│   ├── settings/
│   │   ├── base.py               # Shared settings & brand config
│   │   ├── dev.py                # Local development settings
│   │   └── prod.py               # Strict production settings
│   ├── asgi.py
│   ├── urls.py
│   └── wsgi.py
├── core/
│   ├── migrations/0001_initial.py
│   ├── admin.py                  # Admin + formula-safe CSV export
│   ├── context_processors.py     # SITE_NAME, SITE_DOMAIN, CONTACT_EMAIL
│   ├── forms.py                  # Contact form + honeypot
│   ├── models.py                 # SurveyRedirect, ContactInquiry
│   ├── sitemaps.py               # Public-only XML sitemap
│   ├── tests.py                  # Automated Django test suite
│   ├── urls.py
│   ├── utils.py                  # IP extraction, sanitization, SMTP/Resend
│   └── views.py
├── deploy/
│   ├── gunicorn.service          # Hardened systemd unit
│   └── nginx.conf                # Rate-limited Nginx + Cloudflare Real-IP
├── static/
│   ├── css/app.min.css           # Compiled minified Tailwind stylesheet
│   ├── img/favicon.svg
│   └── js/
│       ├── app.js                # Theme toggle & mobile nav
│       └── theme-init.js         # Pre-paint theme initialization
├── templates/
│   ├── base.html
│   ├── 404.html
│   ├── 500.html
│   ├── includes/
│   └── core/
├── .env.example
├── package.json
├── requirements.txt
└── tailwind.config.js
```

---

## Local Development Setup

### 1. Create a Python virtual environment and install dependencies

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

For local development with PostgreSQL, update `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and set:

```dotenv
DJANGO_SETTINGS_MODULE=config.settings.dev
DEBUG=True
```

To test quickly without a local PostgreSQL instance, set `USE_SQLITE=True` in `.env` (only respected by `config.settings.dev`).

### 3. Build minified Tailwind CSS

```bash
npm install
npm run build:css
```

During UI work, watch for changes with:

```bash
npm run watch:css
```

### 4. Apply migrations, create an admin user, and run the server

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Site: `http://127.0.0.1:8000/`
- Admin portal: `http://127.0.0.1:8000/ops-portal/` (or your custom `ADMIN_URL_PATH`)
- Test redirect endpoint: `http://127.0.0.1:8000/status/complete?pid=TEST-001`

### 5. Run automated tests

```bash
USE_SQLITE=True DJANGO_SETTINGS_MODULE=config.settings.dev python manage.py test
```

---

## Production VPS Deployment (Ubuntu + PostgreSQL + Gunicorn + Nginx)

### 1. Create PostgreSQL database and user

```bash
sudo -u postgres psql
```

```sql
CREATE DATABASE axiondatalab_prod;
CREATE USER axiondatalab_user WITH PASSWORD 'replace-with-strong-password';
ALTER ROLE axiondatalab_user SET client_encoding TO 'utf8';
ALTER ROLE axiondatalab_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE axiondatalab_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE axiondatalab_prod TO axiondatalab_user;
\q
```

### 2. Clone application to `/srv/axiondatalab` and install dependencies

```bash
sudo mkdir -p /srv/axiondatalab
sudo chown -R "$USER":www-data /srv/axiondatalab
# Copy or git clone repository into /srv/axiondatalab
cd /srv/axiondatalab

python3.12 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

npm ci
npm run build:css
```

### 3. Configure production `.env`

```bash
cp .env.example .env
chmod 600 .env
```

Generate a cryptographically random `SECRET_KEY`:

```bash
.venv/bin/python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Ensure `.env` includes:

```dotenv
DJANGO_SETTINGS_MODULE=config.settings.prod
DEBUG=False
ALLOWED_HOSTS=axiondatalab.com,www.axiondatalab.com
CSRF_TRUSTED_ORIGINS=https://axiondatalab.com,https://www.axiondatalab.com
ADMIN_URL_PATH=ops-portal/
SITE_NAME=Axion Data Lab
SITE_DOMAIN=axiondatalab.com
CONTACT_EMAIL=partners@axiondatalab.com
```

Configure **either** SMTP (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`) **or** set `RESEND_API_KEY` for contact form notifications.

### 4. Migrate database, collect static assets, and verify deployment checks

```bash
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py check --deploy
sudo chown -R www-data:www-data /srv/axiondatalab
```

### 5. Install Gunicorn systemd unit

```bash
sudo cp deploy/gunicorn.service /etc/systemd/system/axiondatalab.service
sudo systemctl daemon-reload
sudo systemctl enable --now axiondatalab.service
sudo systemctl status axiondatalab.service
```

### 6. Configure Nginx & TLS

```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/axiondatalab.conf
sudo ln -s /etc/nginx/sites-available/axiondatalab.conf /etc/nginx/sites-enabled/axiondatalab.conf
sudo nginx -t
sudo systemctl reload nginx
```

Obtain a TLS certificate with Certbot (or configure a Cloudflare Origin Certificate at the paths referenced in `deploy/nginx.conf`).

### 7. Verify live endpoints

- Confirm public pages return `200 OK` over HTTPS.
- Confirm `https://axiondatalab.com/robots.txt` disallows `/status/` and your `ADMIN_URL_PATH`.
- Confirm `https://axiondatalab.com/sitemap.xml` excludes `/status/` and the admin path.
- Confirm `curl -I "https://axiondatalab.com/status/complete?pid=VERIFY"` returns `X-Robots-Tag: noindex, nofollow` and `Cache-Control: no-store`.
