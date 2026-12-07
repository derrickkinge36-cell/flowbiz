"""FLOWBIZ settings. Local-first, single-user pilot. Secrets come from the
environment or a local .env file that is never committed."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(path: Path) -> None:
    """Tiny .env reader (KEY=VALUE lines) so no extra dependency is needed."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(BASE_DIR / ".env")

DEBUG = os.environ.get("FLOWBIZ_DEBUG", "false").lower() == "true"
# Prospect showcase: read-only, synthetic-only, on its own database file. Never the operational DB.
FLOWBIZ_DEMO_MODE = os.environ.get("FLOWBIZ_DEMO_MODE", "false").lower() == "true"
SECRET_KEY = os.environ.get("FLOWBIZ_SECRET_KEY", "")
if not SECRET_KEY:
    if FLOWBIZ_DEMO_MODE:
        import secrets as _secrets
        SECRET_KEY = _secrets.token_urlsafe(50)  # throwaway: the showcase has no logins or sessions
    elif DEBUG:
        SECRET_KEY = "dev-only-insecure-key-do-not-use-with-real-data"
    else:
        raise RuntimeError(
            "FLOWBIZ_SECRET_KEY is not set. Copy .env.example to .env and set it "
            "(see README)."
        )

ALLOWED_HOSTS = [h.strip() for h in os.environ.get("FLOWBIZ_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "crm",
    "clients",
    "delivery",
    "knowledge",
    "reports",
    "receivables",
    "imports",
    "agents",
    "governance",
    "services",
    "website",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "core.middleware.DemoModeMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "flowbiz.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "website.context.site",
            ],
        },
    },
]

WSGI_APPLICATION = "flowbiz.wsgi.application"

DATA_DIR = Path(os.environ.get("FLOWBIZ_DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

OPERATIONAL_DB_PATH = DATA_DIR / "flowbiz.sqlite3"
DEMO_DB_SUFFIX = "-demo.sqlite3"
if FLOWBIZ_DEMO_MODE:
    DEMO_DATA_DIR = Path(os.environ.get("FLOWBIZ_DEMO_DATA_DIR", BASE_DIR / "demo_data"))
    DEMO_DATA_DIR.mkdir(parents=True, exist_ok=True)
    _db_path = DEMO_DATA_DIR / f"flowbiz{DEMO_DB_SUFFIX}"
    if _db_path.resolve() == OPERATIONAL_DB_PATH.resolve() or not _db_path.name.endswith(DEMO_DB_SUFFIX):
        raise RuntimeError("Demo mode refuses to use the operational database.")
else:
    _db_path = OPERATIONAL_DB_PATH

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": _db_path,
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-gb"
# Stored in UTC, displayed in Nairobi time.
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "admin:login"

# Security defaults (local use). Tighten further before any deployment.
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 60 * 60 * 8
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

# Approval requests expire after this many hours unless set explicitly.
FLOWBIZ_APPROVAL_DEFAULT_HOURS = int(os.environ.get("FLOWBIZ_APPROVAL_DEFAULT_HOURS", "48"))

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    # 403/404 are expected (permission checks); log only real server errors.
    "loggers": {"django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False}},
}
