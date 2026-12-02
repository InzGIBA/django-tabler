import re
from http import HTTPStatus
from pathlib import Path

import pytest
from django.template import Context, RequestContext, Template
from django.template.base import Lexer, TokenType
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
    assert 'data-bs-toggle="sidebar-folded"' not in content
    assert "Return to site" in content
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


# Regression tests for the issues found while checking the package against the
# unfoldadmin/turbo reference site.


TEMPLATE_ROOT = Path(__file__).resolve().parent.parent / "src" / "tabler" / "templates"
ALL_TEMPLATES = sorted(
    path
    for directory in (
        TEMPLATES_DIR,
        CONTRIB_DIR,
        TEMPLATE_ROOT / "admin",
        TEMPLATE_ROOT / "registration",
        TEMPLATE_ROOT / "auth",
    )
    for path in directory.rglob("*.html")
)


@pytest.mark.parametrize("path", ALL_TEMPLATES, ids=lambda path: path.name)
def test_templates_have_no_malformed_tags(path):
    """A typo like `{{ header.url_remove}` is rendered literally by Django, so every
    template is tokenized with Django's own lexer: stray delimiters end up in TEXT tokens."""
    verbatim = False
    leftovers = []

    for token in Lexer(path.read_text()).tokenize():
        if token.token_type == TokenType.BLOCK and token.contents.strip() in (
            "verbatim",
            "endverbatim",
        ):
            verbatim = not verbatim
        elif (
            token.token_type == TokenType.TEXT
            and not verbatim
            and re.search(r"\{\{|\{%|\}\}|%\}", token.contents)
        ):
            leftovers.append(token.contents.strip()[:80])

    assert not leftovers, f"{path.name}: {leftovers}"


def test_changelist_sort_remove_link_is_valid(admin_client):
    response = admin_client.get("/admin/example/user/?o=1")

    content = response.content.decode()

    assert 'class="sortremove' in content
    assert 'href="?o="' in content
    assert "{{" not in content


def test_change_form_renders_field_errors_as_markup(admin_client, user_factory):
    user = user_factory(username="errors@example.com")

    response = admin_client.post(
        f"/admin/example/user/{user.pk}/change/", {"username": ""}
    )

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert "This field is required" in content
    assert 'class="errorlist"' in content
    # AdminField.errors is already rendered HTML: it must not be iterated as text
    assert "&lt;ul" not in content
    assert 'aria-invalid="true"' in content
    assert 'class="invalid-feedback d-block"><ul class="errorlist"' in content


def test_read_only_password_widget_is_an_input_group(admin_client, user_factory):
    user = user_factory(username="hash@example.com")

    response = admin_client.get(f"/admin/example/user/{user.pk}/change/")

    content = response.content.decode()
    assert 'class="form-widget input-group"' in content
    # "Set password" when the account has no usable password, "Reset password" otherwise
    assert re.search(
        r'<a role="button" class="btn" href="[^"]*password/">\s*(Reset|Set) password\s*</a>',
        content,
    )


def test_boolean_widget_markup():
    response = render("{% include 'tabler/helpers/boolean.html' with value=True %}")

    assert 'shape-boolean shape-green" role="img" aria-label="True"' in response
    assert "visually-hidden" not in response


def test_selector_has_responsive_layout():
    css = (
        Path(__file__).resolve().parent.parent / "src" / "tabler" / "styles.css"
    ).read_text()

    assert re.search(
        r"@media \(min-width: 768px\) \{\s*\.selector \{\s*flex-direction: row;", css
    )


def test_skeleton_ships_tabler_theme_script_and_no_flash(client):
    content = client.get("/admin/login/").content.decode()

    assert "tabler/js/tabler-theme.min.js" in content
    # `x-cloak` on <html> hides the whole page until Alpine loads
    assert not re.search(r"<html[^>]*x-cloak", content)
    assert "visually-hidden-focusable skip-link" in content
    assert 'data-bs-navbar-position="combined"' in content


@override_settings(TABLER={**CONFIG_DEFAULTS, "NAVBAR_THEME": "dark", "THEME": "dark"})
def test_layout_attributes_follow_settings(admin_client):
    response = admin_client.get("/admin/")

    html = re.search(r"<html[^>]*>", response.content.decode()).group(0)

    assert 'data-bs-navbar-theme="dark"' in html
    assert 'data-bs-theme="dark"' in html
    # a locked theme is forced after Tabler's theme script runs
    assert 'setAttribute("data-bs-theme", "dark")' in response.content.decode()


def test_sidebar_uses_tabler_fold_toggle_and_footer(admin_client):
    content = admin_client.get("/admin/").content.decode()

    assert 'data-bs-toggle="sidebar-folded"' in content
    assert 'class="navbar-footer"' in content
    assert "navbar-brand-mark" in content
    # the brand link must not nest the site name link (browsers split nested <a>)
    brand = re.search(r'<div class="navbar-brand[^"]*">(.*?)</a>', content, re.S).group(
        1
    )
    assert brand.count("<a ") == 1


def test_changelist_bars_are_outside_the_results_card(admin_client):
    content = admin_client.get("/admin/example/user/").content.decode()

    assert 'class="bottom-bar bottom-bar-pagination' in content
    assert 'class="bottom-bar bottom-bar-floating bottom-bar-actions' in content
    assert content.index('class="card result-list-wrapper') < content.index(
        "bottom-bar-pagination"
    )
    assert content.index('class="card result-list-wrapper') < content.index(
        "bottom-bar-actions"
    )


def test_submit_row_is_a_sticky_bottom_bar(admin_client, user_factory):
    user = user_factory(username="submit@example.com")

    content = admin_client.get(
        f"/admin/example/user/{user.pk}/change/"
    ).content.decode()

    assert 'id="submit-row" class="bottom-bar"' in content
    assert content.index('<main id="content"') < content.index('id="submit-row"')


def test_no_tailwind_and_no_dark_sidebar_leftovers():
    css = (
        Path(__file__).resolve().parent.parent / "src" / "tabler" / "styles.css"
    ).read_text()

    for leftover in (
        "sidebar-fold-toggle",
        "nav-group-title",
        "changelist-actions-bar",
    ):
        assert leftover not in css, leftover


def test_dashboard_components_render_inside_tabler_cards(admin_client):
    content = admin_client.get("/admin/example/user/").content.decode()

    assert "table table-vcenter" in content
    assert "card-table" in content
