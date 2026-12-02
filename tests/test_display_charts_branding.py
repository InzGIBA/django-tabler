import json
import re
from http import HTTPStatus
from pathlib import Path

import pytest
from django.template import Context, Template
from django.test import override_settings

from tabler.settings import CONFIG_DEFAULTS
from tabler.utils import display_for_label

STYLES = Path(__file__).resolve().parent.parent / "src" / "tabler" / "styles.css"
CHART_TYPES = ["line", "bar", "doughnut", "radar", "pie"]


# --- display labels


def test_display_for_label_single_value():
    html = display_for_label("pending", "-", None)

    assert 'class="badge' in html
    assert ">pending</span>" in html or "pending" in html


def test_display_for_label_variant_lookup():
    html = display_for_label("pending", "-", {"pending": "primary"})

    assert 'class="badge bg-primary-lt text-primary"' in html
    assert "pending" in html


def test_display_for_label_pair_keeps_one_badge():
    html = display_for_label(("pending", "Pending"), "-", {"pending": "primary"})

    assert html.count('class="badge ') == 1
    assert "bg-primary-lt" in html
    assert "Pending" in html


def test_display_for_label_pair_with_unknown_key_falls_back_to_the_title():
    html = display_for_label(("unknown", "Pending"), "-", {"pending": "primary"})

    assert "bg-primary-lt" not in html
    assert "unknown" in html


def test_display_for_label_list_renders_one_badge_per_item_with_its_variant():
    html = display_for_label(
        [("Local", "Local"), "Tracked", ("Synced", "Synced")],
        "-",
        {"Local": "secondary", "Tracked": "primary", "Synced": "success"},
    )

    badges = re.findall(r'<span class="badge ([^"]*)">\s*([^<]*?)\s*</span>', html)

    assert [(text.strip(), classes.split()[0]) for classes, text in badges] == [
        ("Local", "bg-secondary-lt"),
        ("Tracked", "bg-primary-lt"),
        ("Synced", "bg-green-lt"),
    ]
    assert html.count('class="d-inline-flex flex-wrap gap-1"') == 1


def test_display_for_label_list_without_variants():
    html = display_for_label(["a", "b"], "-", None)

    badges = re.findall(r'<span class="badge ([^"]*)">\s*([^<]*?)\s*</span>', html)

    assert [text.strip() for _, text in badges] == ["a", "b"]
    assert all(classes.startswith("bg-secondary-lt") for classes, _ in badges)


# --- chart components


@pytest.mark.parametrize("chart_type", CHART_TYPES)
def test_chart_component_renders_canvas_with_type(chart_type):
    template = Template(
        '{% load tabler %}{% component "tabler/components/chart/'
        + chart_type
        + '.html" with data=data width=300 height=200 %}{% endcomponent %}'
    )
    data = json.dumps({"labels": ["a", "b"], "datasets": [{"data": [1, 2]}]})

    html = template.render(Context({"data": data}))

    assert re.search(r'<canvas class="chart"', html)
    assert f'data-type="{chart_type}"' in html
    assert 'width="300"' in html and 'height="200"' in html
    assert 'data-value="' in html


def test_chart_data_is_escaped_in_the_attribute():
    template = Template(
        '{% load tabler %}{% component "tabler/components/chart/line.html" with data=data %}{% endcomponent %}'
    )
    data = json.dumps({"labels": ['"quoted"'], "datasets": [{"data": [1]}]})

    html = template.render(Context({"data": data}))

    assert (
        'data-value="{&quot;labels&quot;: [&quot;\\&quot;quoted\\&quot;&quot;]' in html
    )


def test_chart_canvases_are_not_stretched_by_tabler_chart_rule():
    css = STYLES.read_text()

    assert re.search(r"canvas\.chart \{\s*min-height: 0;", css)


def test_all_chart_templates_shipped():
    charts_dir = (
        Path(__file__).resolve().parent.parent
        / "src"
        / "tabler"
        / "templates"
        / "tabler"
        / "components"
        / "chart"
    )

    for chart_type in CHART_TYPES:
        assert (charts_dir / f"{chart_type}.html").exists(), chart_type


# --- brand images per color mode


def brand_images(content: str) -> list[tuple[str, str]]:
    return re.findall(
        r'<img src="([^"]+)"[^>]*class="navbar-brand-image([^"]*)"', content
    )


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        "SITE_LOGO": {
            "light": "/static/logo-light.svg",
            "dark": "/static/logo-dark.svg",
        },
    }
)
@pytest.mark.django_db
def test_site_logo_per_color_mode_renders_both_images(admin_user, client):
    client.force_login(admin_user)
    content = client.get("/admin/").content.decode()

    images = dict(brand_images(content))

    assert images["/static/logo-light.svg"].strip() == "hide-theme-dark"
    assert images["/static/logo-dark.svg"].strip() == "hide-theme-light"
    # with a logo per color mode the brand image is not inverted in dark mode
    assert "navbar-brand-autodark" not in content


@override_settings(TABLER={**CONFIG_DEFAULTS, "SITE_LOGO": "/static/logo.svg"})
@pytest.mark.django_db
def test_site_single_logo_is_auto_inverted_in_dark_mode(admin_user, client):
    client.force_login(admin_user)
    content = client.get("/admin/").content.decode()

    assert [src for src, _ in brand_images(content)] == ["/static/logo.svg"]
    assert "navbar-brand-autodark" in content


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        "SITE_ICON": {
            "light": "/static/icon-light.svg",
            "dark": "/static/icon-dark.svg",
        },
    }
)
@pytest.mark.django_db
def test_site_icon_per_color_mode_renders_both_images(admin_user, client):
    client.force_login(admin_user)
    content = client.get("/admin/").content.decode()

    light = re.search(r'<img src="/static/icon-light.svg"[^>]*>', content).group(0)
    dark = re.search(r'<img src="/static/icon-dark.svg"[^>]*>', content).group(0)

    assert "hide-theme-dark" in light
    assert "hide-theme-light" in dark
    assert "navbar-brand-mark" in content


# --- translations catalog for the admin scripts


@pytest.mark.django_db
def test_jsi18n_loads_for_staff_members(admin_user, client):
    client.force_login(admin_user)
    content = client.get("/admin/").content.decode()

    assert '<script src="/admin/jsi18n/"></script>' in content


@pytest.mark.django_db
def test_jsi18n_is_not_loaded_for_signed_in_non_staff_members(regular_user, client):
    client.force_login(regular_user)

    response = client.get("/admin/login/")
    content = response.content.decode()

    assert response.status_code == HTTPStatus.OK
    assert "/admin/jsi18n/" not in content


def test_jsi18n_is_not_loaded_for_anonymous_visitors(client):
    content = client.get("/admin/login/").content.decode()

    assert "/admin/jsi18n/" not in content


@pytest.mark.django_db
def test_jsi18n_script_comes_before_the_form_media(admin_user, client):
    client.force_login(admin_user)
    content = client.get("/admin/example/user/add/").content.decode()

    # the catalog is placed in the head, before any script of the widget media
    head = content[: content.index("</head>")]

    assert '<script src="/admin/jsi18n/"></script>' in head
    assert content.count("/admin/jsi18n/") == 1


# --- related select: flat input group with the actions attached to the field


@pytest.mark.django_db
def test_related_select_is_a_flat_input_group_with_attached_actions(admin_user, client):
    client.force_login(admin_user)
    content = client.get("/admin/example/task/add/").content.decode()

    assert re.search(
        r'<div class="form-widget-related w-100">\s*'
        r'<div class="related-widget-wrapper input-group input-group-flat"',
        content,
    )
    assert re.search(
        r'<span class="input-group-text related-widget-actions">\s*<div class="dropdown">\s*'
        r'<button type="button" class="btn btn-ghost-secondary btn-icon" data-bs-toggle="dropdown"',
        content,
    )
    assert 'class="dropdown-item related-widget-wrapper-link add-related"' in content
