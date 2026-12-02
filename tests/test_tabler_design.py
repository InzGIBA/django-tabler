import re
from http import HTTPStatus
from pathlib import Path

import pytest
from django.template import Context, RequestContext, Template
from django.test import override_settings

from tabler.enums import ActionVariant
from tabler.icons import TABLER_ICONS
from tabler.settings import CONFIG_DEFAULTS

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "src" / "tabler" / "templates"
CONTRIB_DIR = Path(__file__).resolve().parent.parent / "src" / "tabler" / "contrib"

TAILWIND_UTILITY = re.compile(
    r"(?:^|[\"' ])(?:"
    r"bg-base-\d+|text-base-\d+|text-font-[\w-]+|border-base-\d+|rounded-default|"
    r"shadow-xs(?:[\"' ]|$)|dark:[\w-]+|\w+-\[[^\]]+\]|"
    r"max-w-\d?xl|max-w-2xl|group-\[|group/[a-z]+|\*:[\w-]+|\[&[^\]]+\]"
    r")"
)


def render(template: str, context: dict | None = None) -> str:
    return Template("{% load tabler %}" + template).render(Context(context or {}))


def render_request(template: str, request, context: dict | None = None) -> str:
    return Template("{% load tabler %}" + template).render(
        RequestContext(request, context or {})
    )


def test_tabler_icon_inline_svg():
    response = render('{% tabler_icon "search" css_class="me-1" %}')

    assert response.count("<svg") == 1
    assert 'class="icon icon-tabler icon-tabler-search me-1"' in response
    assert 'stroke="currentColor"' in response
    assert 'aria-hidden="true"' in response
    assert TABLER_ICONS["search"] in response


def test_tabler_icon_unknown_name_renders_nothing():
    assert render('{% tabler_icon "not-an-icon" %}') == ""


def test_app_icon_material_ligature():
    response = render('{% app_icon "dashboard" %}')

    assert response == '<span class="material-symbols-outlined">dashboard</span>'


def test_app_icon_tabler_prefix():
    response = render('{% app_icon "tabler:home" css_class="me-1" %}')

    assert "icon-tabler-home me-1" in response
    assert "material-symbols" not in response


def test_app_icon_empty():
    assert render("{% app_icon icon %}") == ""
    assert render("{% app_icon '' %}") == ""


def test_app_icon_escapes_value():
    assert "<script>" not in render("{% app_icon value %}", {"value": "<script>"})


@pytest.mark.parametrize(
    "value, expected",
    [
        (ActionVariant.PRIMARY, "primary"),
        ("danger", "danger"),
        (None, "default"),
        ("", "default"),
    ],
)
def test_variant_name(value, expected):
    assert render("{{ value|variant_name }}", {"value": value}) == expected


@pytest.mark.parametrize(
    "variant, style, expected",
    [
        ("info", "light", "bg-blue-lt text-blue"),
        ("success", "light", "bg-green-lt text-green"),
        ("warning", "light", "bg-orange-lt text-orange"),
        ("primary", "light", "bg-primary-lt text-primary"),
        ("danger", "light", "bg-red-lt text-red"),
        ("default", "light", "bg-secondary-lt text-secondary"),
        ("success", "solid", "bg-green text-green-fg"),
        (None, "light", "bg-secondary-lt text-secondary"),
    ],
)
def test_badge_classes(variant, style, expected):
    assert (
        render(
            "{% badge_classes variant style %}", {"variant": variant, "style": style}
        )
        == expected
    )


def test_badge_classes_tolerates_missing_arguments(rf):
    response = render_request("{% badge_classes variant style %}", rf.get("/"))

    assert response == "bg-secondary-lt text-secondary"


def test_theme_variables_default_palette_keeps_tabler_colors(rf):
    response = render_request(
        "{% theme_variables %}",
        rf.get("/"),
        {"colors_customized": False, "border_radius": None},
    )

    assert response == ""


def test_theme_variables_border_radius(rf):
    response = render_request(
        "{% theme_variables %}",
        rf.get("/"),
        {"colors_customized": False, "border_radius": "0"},
    )

    assert '<style id="tabler-theme-colors">' in response
    assert "--tblr-border-radius:0;" in response
    assert "calc(0 * .67)" in response


def test_theme_variables_custom_colors(rf):
    colors = {
        "primary": {"500": "#aa00ff", "600": "#9900ee"},
        "base": {
            "50": "#fafafa",
            "100": "#f5f5f5",
            "200": "#eeeeee",
            "400": "#bbbbbb",
            "500": "#aaaaaa",
            "800": "#333333",
            "900": "#222222",
            "1000": "#111111",
        },
        "font": {
            "subtle-light": "#777777",
            "subtle-dark": "#999999",
            "default-light": "#333333",
            "default-dark": "#dddddd",
            "important-light": "#111111",
            "important-dark": "#eeeeee",
        },
    }
    response = render_request(
        "{% theme_variables %}",
        rf.get("/"),
        {"colors_customized": True, "colors": colors},
    )

    assert "[data-bs-theme=light]{" in response
    assert "--tblr-primary:#9900ee;" in response
    assert "--tblr-body-bg:#fafafa;" in response
    assert "[data-bs-theme=dark]{--tblr-primary:#aa00ff;" in response
    assert "--tblr-border-color:#333333" in response
    assert "--color-primary-500:#aa00ff;" in response


def test_container_class_default(rf):
    assert render_request("{% container_class %}", rf.get("/")) == "container-xl"


def test_container_class_fullwidth_changelist(rf):
    class ModelAdmin:
        list_fullwidth = True

    class ChangeList:
        model_admin = ModelAdmin()

    context = {"cl": ChangeList()}
    assert (
        render_request("{% container_class %}", rf.get("/"), context)
        == "container-fluid"
    )


def test_container_class_popup_and_fullwidth_block(rf):
    request = rf.get("/")

    assert (
        render_request("{% container_class %}", request, {"is_popup": True})
        == "container-fluid"
    )
    assert (
        render_request("{% container_class %}", request, {"is_fullwidth": "1"})
        == "container-fluid"
    )


TABLER_PAGE_MARKERS = [
    'data-bs-navbar-position="combined"',
    "tabler/css/tabler.min.css",
    "tabler/js/tabler.min.js",
    'rel="icon"',
]


@pytest.mark.parametrize(
    "path",
    [
        "/admin/",
        "/admin/example/",
        "/admin/example/user/",
        "/admin/example/user/add/",
        "/admin/example/sectionuser/",
        "/admin/example/actionuser/",
        "/admin/auth/group/",
    ],
)
def test_pages_render_with_tabler(admin_client, path):
    response = admin_client.get(path)

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    for marker in TABLER_PAGE_MARKERS:
        assert marker in content, marker
    assert "tabler/css/tabler.rtl.min.css" not in content
    assert "fonts/inter" not in content
    assert "bg-base-50" not in content


@pytest.mark.django_db
@pytest.mark.parametrize(
    "suffix",
    ["change/", "delete/", "history/", "password/"],
)
def test_object_pages_render_with_tabler(admin_client, user_factory, suffix):
    user = user_factory(username="tabler@example.com")

    response = admin_client.get(f"/admin/example/user/{user.pk}/{suffix}")

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    for marker in TABLER_PAGE_MARKERS:
        assert marker in content, marker


def test_password_change_page_renders_with_tabler(admin_client):
    response = admin_client.get("/admin/password_change/")

    assert response.status_code == HTTPStatus.OK
    for marker in TABLER_PAGE_MARKERS:
        assert marker in response.content.decode(), marker


def test_login_page_renders_with_tabler(client):
    response = client.get("/admin/login/")

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert 'data-bs-navbar-position="combined"' in content
    assert "tabler/css/tabler.min.css" in content
    assert "Welcome back to" in content
    assert 'id="login-form"' in content


def test_rtl_page_loads_tabler_rtl_stylesheet(settings, admin_client):
    settings.LANGUAGE_CODE = "ar"

    response = admin_client.get("/admin/")

    content = response.content.decode()
    assert "tabler/css/tabler.rtl.min.css" in content
    assert 'dir="rtl"' in content


def test_no_tailwind_utilities_left_in_templates():
    offenders = []

    for directory in (TEMPLATES_DIR, CONTRIB_DIR):
        for path in directory.rglob("*.html"):
            for number, line in enumerate(path.read_text().splitlines(), start=1):
                if TAILWIND_UTILITY.search(line):
                    offenders.append(f"{path.name}:{number}: {line.strip()[:100]}")

    assert not offenders, "\n".join(offenders)


def test_all_tabler_icons_used_in_templates_exist():
    used = set()

    for directory in (TEMPLATES_DIR, CONTRIB_DIR):
        for path in directory.rglob("*.html"):
            used.update(re.findall(r'{% tabler_icon "([\w-]+)"', path.read_text()))

    missing = sorted(used - set(TABLER_ICONS))

    assert not missing, f"icons missing from tabler.icons: {missing}"
    assert used


@pytest.mark.django_db
@override_settings(
    TABLER={**CONFIG_DEFAULTS, "COLORS": {"primary": {"600": "#123456"}}}
)
def test_colors_setting_marks_palette_as_customized(rf, user_factory):
    from tabler.sites import TablerAdminSite

    request = rf.get("/")
    request.user = user_factory(is_superuser=True, is_staff=True)

    context = TablerAdminSite().each_context(request)

    assert context["colors_customized"] is True
    assert (
        context["colors"]["primary"]["600"] == "rgb(18, 52, 86)"
    )  # converted by tabler.utils.convert_color
