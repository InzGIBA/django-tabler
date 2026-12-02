"""Settings of the django-tabler demo project.

The demo mirrors the feature surface of the reference Django Unfold demo
(demo.unfoldadmin.com): dashboards built from the component library, commerce
and CRM models exercising every changelist / change form feature, UI element
pages, django-crispy-forms pages and third-party integrations.
"""

import importlib.metadata
import tomllib
from collections import OrderedDict
from datetime import date, datetime, time
from os import environ
from pathlib import Path

from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from tabler.contrib.constance.settings import TABLER_CONSTANCE_ADDITIONAL_FIELDS

DEMO_DIR = Path(__file__).resolve().parent.parent


def _library_version() -> str:
    try:
        return importlib.metadata.version("django-tabler")
    except importlib.metadata.PackageNotFoundError:
        with (DEMO_DIR.parent / "pyproject.toml").open("rb") as pyproject:
            return tomllib.load(pyproject)["project"]["version"]


SECRET_KEY = environ.get(
    "SECRET_KEY", "django-tabler-demo-insecure-secret-key-do-not-use-in-production"
)

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

AUTH_USER_MODEL = "shop.User"

TIME_ZONE = "UTC"
USE_TZ = True

SITE_ID = 1

LOGIN_REDIRECT_URL = "/admin/"

INSTALLED_APPS = [
    "tabler",
    "tabler.contrib.filters",
    "tabler.contrib.forms",
    "tabler.contrib.inlines",
    "tabler.contrib.import_export",
    "tabler.contrib.hijack",
    "tabler.contrib.constance",
    "tabler.contrib.waffle",
    "tabler.contrib.reversion",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "constance",
    "waffle",
    "import_export",
    "crispy_forms",
    "hijack",
    "hijack.contrib.admin",
    "reversion",
    "shop",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "hijack.middleware.HijackUserMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [DEMO_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DEMO_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

CURRENCY_CHOICES = [
    ("EUR", "Euro"),
    ("USD", "US Dollar"),
    ("GBP", "Pound Sterling"),
    ("CHF", "Swiss Franc"),
]

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    DEMO_DIR / "static",
    DEMO_DIR.parent / "src" / "tabler" / "static",
]

MEDIA_URL = "/media/"

MEDIA_ROOT = DEMO_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CRISPY_TEMPLATE_PACK = "tabler_crispy"

CRISPY_ALLOWED_TEMPLATE_PACKS = ["tabler_crispy"]

REVISION_MANAGEMENT = True

CONSTANCE_BACKEND = "constance.backends.database.DatabaseBackend"

CONSTANCE_ADDITIONAL_FIELDS = {
    **TABLER_CONSTANCE_ADDITIONAL_FIELDS,
    "date_field": [
        "django.forms.fields.DateField",
        {
            "widget": "tabler.widgets.TablerAdminDateWidget",
            "input_formats": ["%Y-%m-%d"],
        },
    ],
    "datetime_field": [
        "django.forms.fields.SplitDateTimeField",
        {"widget": "tabler.widgets.TablerAdminSplitDateTimeWidget"},
    ],
    "time_field": [
        "django.forms.fields.TimeField",
        {"widget": "tabler.widgets.TablerAdminTimeWidget"},
    ],
    "choice_field": [
        "django.forms.fields.ChoiceField",
        {
            "widget": "tabler.widgets.TablerAdminSelectWidget",
            "choices": (
                ("light-blue", _("Light blue")),
                ("dark-blue", _("Dark blue")),
            ),
        },
    ],
}

CONSTANCE_CONFIG = {
    "SITE_NAME": ("My Title", _("Website title")),
    "SITE_DESCRIPTION": ("", _("Website description")),
    "SITE_URL": ("", _("Website URL")),
    "SITE_DATE": (date(2026, 12, 1), _("Website date"), "date_field"),
    "SITE_DATETIME": (
        datetime(2026, 12, 1, 16, 14, 22),
        _("Website datetime"),
        "datetime_field",
    ),
    "SITE_TIME": (time(12, 0), _("Website time"), "time_field"),
    "THEME": ("light-blue", _("Website theme"), "choice_field"),
    "SITE_FONT_SIZE": (16, _("Base font size in pixels")),
    "SITE_BACKGROUND_COLOR": ("#FFFFFF", _("Website background color")),
    "SITE_BACKGROUND_IMAGE": ("", _("Website background image"), "image_field"),
    "SITE_LOGO": ("", _("Website logo"), "image_field"),
    "SITE_FAVICON": ("", _("Website favicon"), "file_field"),
    "SITE_FOOTER_TEXT": ("", _("Footer text")),
    "SITE_META_KEYWORDS": ("", _("Meta keywords")),
    "SITE_SOCIAL_LINKS": ("", _("Social media links")),
    "IN_CONSTRUCTION": (False, _("Website in construction")),
    "SITE_MAINTENANCE_MODE": (False, _("Enable maintenance mode")),
    "SITE_MAINTENANCE_MESSAGE": ("", _("Maintenance mode message")),
    "SITE_CACHE_TTL": (3600, _("Cache TTL in seconds")),
    "SITE_DATE_FORMAT": ("%Y-%m-%d", _("Date format")),
    "SITE_TIME_ZONE": ("UTC", _("Time zone")),
    "SITE_ANALYTICS_ID": ("", _("Google Analytics ID")),
}

CONSTANCE_CONFIG_FIELDSETS = OrderedDict(
    {
        "General Settings": {
            "fields": ("SITE_NAME", "SITE_DESCRIPTION", "SITE_URL"),
        },
        "Date & Time": {
            "fields": ("SITE_DATE", "SITE_DATETIME", "SITE_TIME"),
        },
        "Theme & Design": {
            "fields": (
                "THEME",
                "SITE_FONT_SIZE",
                "SITE_BACKGROUND_COLOR",
                "SITE_BACKGROUND_IMAGE",
            ),
        },
        "Assets": {
            "fields": ("SITE_LOGO", "SITE_FAVICON"),
        },
        "Content": {
            "fields": (
                "SITE_FOOTER_TEXT",
                "SITE_META_KEYWORDS",
                "SITE_SOCIAL_LINKS",
            ),
        },
        "System": {
            "fields": (
                "IN_CONSTRUCTION",
                "SITE_MAINTENANCE_MODE",
                "SITE_MAINTENANCE_MESSAGE",
                "SITE_CACHE_TTL",
                "SITE_DATE_FORMAT",
                "SITE_TIME_ZONE",
                "SITE_ANALYTICS_ID",
            ),
        },
    }
)


def dashboard(slug: str) -> dict:
    """Sidebar entry for one of the custom dashboards served by SITE_VIEWS.

    The link and the active state are callbacks: the URL needs the slug of the dashboard.
    """

    return {
        "icon": DASHBOARD_ICONS[slug],
        "link": lambda request: reverse("admin:dashboard", args=[slug]),
        "active": lambda request: (
            request.path == reverse("admin:dashboard", args=[slug])
        ),
    }


DASHBOARD_ICONS = {
    "system": "tabler:device-desktop",
    "retention": "tabler:chart-arrows-vertical",
    "commerce": "tabler:chart-bar",
    "spending": "tabler:wallet",
}

TABLER = {
    "SITE_TITLE": _("Tabler Admin"),
    "SITE_HEADER": _("Tabler Admin"),
    "SITE_SUBHEADER": _("Example demo project"),
    "SITE_VERSION": _library_version(),
    "SITE_URL": "/",
    # A logo per color mode: with both variants the brand image is not inverted in dark mode.
    "SITE_LOGO": {
        "light": "/static/demo/images/logo.svg",
        "dark": "/static/demo/images/logo-dark.svg",
    },
    "SITE_DROPDOWN": [
        {
            "title": _("Tabler design system"),
            "link": "https://tabler.io",
            "icon": "tabler:brand-tabler",
            "attrs": {"target": "_blank", "rel": "noopener noreferrer"},
        },
        {
            "title": _("django-tabler repository"),
            "link": "https://github.com/tableradmin/django-tabler",
            "icon": "tabler:brand-github",
            "attrs": {"target": "_blank", "rel": "noopener noreferrer"},
        },
        {
            "title": _("Technical documentation"),
            "link": "https://tableradmin.com/docs/",
            "icon": "tabler:book",
            "attrs": {"target": "_blank", "rel": "noopener noreferrer"},
        },
    ],
    "SITE_VIEWS": [
        ("dashboard/<str:slug>", "dashboard", "shop.views.DashboardView"),
        ("ui/buttons", "ui_buttons", "shop.views.ButtonsView"),
        ("ui/tables", "ui_tables", "shop.views.TablesView"),
        ("crispy/vertical", "crispy_vertical", "shop.views.VerticalFormView"),
        ("crispy/horizontal", "crispy_horizontal", "shop.views.HorizontalFormView"),
        ("crispy/formset", "crispy_formset", "shop.views.FormsetView"),
    ],
    "DASHBOARD_CALLBACK": "shop.dashboards.dashboard_callback",
    "ENVIRONMENT": ("demo", "info"),
    "STYLES": ["/static/demo/css/dashboard.css"],
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": _("Dashboards"),
                "separator": True,
                "items": [
                    {
                        "title": _("Default"),
                        "icon": "tabler:layout-dashboard",
                        "link": "admin:index",
                    },
                    {
                        "title": _("System"),
                        **dashboard("system"),
                    },
                    {
                        "title": _("Retention"),
                        **dashboard("retention"),
                    },
                    {
                        "title": _("Commerce"),
                        **dashboard("commerce"),
                    },
                    {
                        "title": _("Spending"),
                        **dashboard("spending"),
                    },
                    {
                        "title": _("Django"),
                        "icon": "tabler:database",
                        "link": "/admin/?dashboard=django",
                        "active": lambda request: (
                            request.GET.get("dashboard") == "django"
                        ),
                    },
                ],
            },
            {
                "title": _("Commerce"),
                "items": [
                    {
                        "title": _("Orders"),
                        "icon": "tabler:shopping-cart",
                        "link": "admin:shop_order_changelist",
                        "badge": "shop.navigation.pending_orders",
                        "badge_variant": "warning",
                    },
                    {
                        "title": _("Products"),
                        "icon": "tabler:package",
                        "link": "admin:shop_product_changelist",
                        "badge": "shop.navigation.out_of_stock_products",
                        "badge_variant": "primary",
                    },
                    {
                        "title": _("Categories"),
                        "icon": "tabler:category",
                        "link": "admin:shop_category_changelist",
                    },
                    {
                        "title": _("Tags"),
                        "icon": "tabler:tag",
                        "link": "admin:shop_tag_changelist",
                    },
                ],
            },
            {
                "title": _("CRM"),
                "items": [
                    {
                        "title": _("Customers"),
                        "icon": "tabler:users-group",
                        "link": "admin:shop_customer_changelist",
                    },
                    {
                        "title": _("Tickets"),
                        "icon": "tabler:ticket",
                        "link": "admin:shop_ticket_changelist",
                        "badge": "shop.navigation.open_tickets",
                        "badge_variant": "danger",
                    },
                ],
            },
            {
                "title": _("Auth & Groups"),
                "icon": "tabler:users",
                "link": "admin:shop_user_changelist",
                "items": [
                    {
                        "title": _("Users"),
                        "icon": "tabler:users",
                        "link": "admin:shop_user_changelist",
                    },
                    {
                        "title": _("Groups"),
                        "icon": "tabler:users-group",
                        "link": "admin:auth_group_changelist",
                    },
                    {
                        "title": _("Sites"),
                        "icon": "tabler:world",
                        "link": "admin:sites_site_changelist",
                    },
                ],
            },
            {
                "title": _("UI Elements"),
                "icon": "tabler:components",
                "link": "admin:ui_buttons",
                "items": [
                    {
                        "title": _("Buttons"),
                        "icon": "tabler:click",
                        "link": "admin:ui_buttons",
                    },
                    {
                        "title": _("Tables"),
                        "icon": "tabler:table",
                        "link": "admin:ui_tables",
                    },
                ],
            },
            {
                "title": _("Crispy Forms"),
                "icon": "tabler:forms",
                "link": "admin:crispy_vertical",
                "items": [
                    {
                        "title": _("Vertical Form"),
                        "icon": "tabler:layout-sidebar",
                        "link": "admin:crispy_vertical",
                    },
                    {
                        "title": _("Horizontal Form"),
                        "icon": "tabler:layout-sidebar-right",
                        "link": "admin:crispy_horizontal",
                    },
                    {
                        "title": _("Formset"),
                        "icon": "tabler:table",
                        "link": "admin:crispy_formset",
                    },
                ],
            },
            {
                "title": _("Waffle"),
                "icon": "tabler:flag",
                "link": "admin:waffle_flag_changelist",
                "badge": _("New"),
                "badge_variant": "primary",
                "items": [
                    {
                        "title": _("Flags"),
                        "icon": "tabler:flag",
                        "link": "admin:waffle_flag_changelist",
                    },
                    {
                        "title": _("Switches"),
                        "icon": "tabler:toggle-left",
                        "link": "admin:waffle_switch_changelist",
                    },
                    {
                        "title": _("Samples"),
                        "icon": "tabler:flask",
                        "link": "admin:waffle_sample_changelist",
                    },
                ],
            },
            {
                "title": _("Extensions"),
                "separator": True,
                "items": [
                    {
                        "title": _("Constance"),
                        "icon": "tabler:settings",
                        "link": "admin:constance_config_changelist",
                    },
                ],
            },
        ],
    },
    "TABS": "shop.navigation.tabs_callback",
}
