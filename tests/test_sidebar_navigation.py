from collections.abc import Callable
from http import HTTPStatus

import pytest
from django.test.client import RequestFactory
from django.test.utils import override_settings
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _

from tabler.settings import CONFIG_DEFAULTS
from tabler.sites import TablerAdminSite


def badge_callback(request):
    return "badge callback"


def badge_callback_none(request):
    return None


def badge_callback_empty(request):
    return ""


def sidebar_callback(request):
    return {
        "navigation": [
            {
                "items": [
                    {
                        "title": _("Link title"),
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ]
            }
        ]
    }


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "TABS": [],
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": _("Dashboard"),
                                "icon": "dashboard",
                                "link": reverse_lazy("admin:index"),
                            },
                        ],
                    }
                ]
            },
        },
    }
)
@pytest.mark.django_db
def test_sidebar_navigation(admin_user):
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    request.user = admin_user
    context = admin_site.each_context(request)
    assert context["sidebar_navigation"][0]["items"][0]["title"] == "Dashboard"


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": "tests.test_sidebar_navigation.sidebar_callback",
        },
    }
)
@pytest.mark.django_db
def test_sidebar_navigation_as_import_string(admin_user):
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    request.user = admin_user
    context = admin_site.each_context(request)

    assert context["sidebar_navigation"][0]["items"][0]["title"] == "Link title"


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": _("Dashboard"),
                                "icon": "dashboard",
                                "link": lambda request: "/lambda/link",
                            },
                        ],
                    }
                ]
            },
        },
    }
)
@pytest.mark.django_db
def test_sidebar_navigation_with_lambda_link(admin_user):
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    request.user = admin_user
    context = admin_site.each_context(request)

    assert isinstance(context["sidebar_navigation"][0]["items"][0]["link"], Callable)
    assert (
        context["sidebar_navigation"][0]["items"][0]["link"](request) == "/lambda/link"
    )


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "https://example.com/1",
                            },
                            {
                                "title": "Example Title 2",
                                "link": "https://example.com/2",
                            },
                        ]
                    }
                ]
            }
        },
    }
)
def test_navigations_items():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    sidebar = admin_site.get_sidebar_list(request)
    assert sidebar[0]["items"][0]["title"] == "Example Title 1"
    assert sidebar[0]["items"][1]["title"] == "Example Title 2"


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "https://example.com/1",
                                "permission": lambda request: True,
                            },
                            {
                                "title": "Example Title 2",
                                "link": "https://example.com/2",
                                "permission": lambda request: False,
                            },
                        ]
                    }
                ]
            }
        },
    }
)
def test_navigations_items_with_permissions():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    sidebar = admin_site.get_sidebar_list(request)

    assert sidebar[0]["items"][0]["title"] == "Example Title 1"
    assert sidebar[0]["items"][0]["has_permission"] is True

    assert sidebar[0]["items"][1]["title"] == "Example Title 2"
    assert sidebar[0]["items"][1]["has_permission"] is False


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "https://example.com/1",
                                "active": lambda request: True,
                            },
                            {
                                "title": "Example Title 2",
                                "link": "https://example.com/2",
                                "active": lambda request: False,
                            },
                        ]
                    }
                ]
            }
        },
    }
)
def test_navigations_items_with_active():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    sidebar = admin_site.get_sidebar_list(request)
    assert sidebar[0]["items"][0]["active"] is True
    assert sidebar[0]["items"][1]["active"] is False


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": None,
                                "active": lambda request: True,
                            },
                            {
                                "title": "Example Title 2",
                                "active": lambda request: False,
                            },
                        ]
                    }
                ]
            }
        },
    }
)
def test_navigation_items_with_empty_link():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    sidebar = admin_site.get_sidebar_list(request)
    assert len(sidebar[0]["items"]) == 0


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "TABS": [
                {
                    "items": [
                        {
                            "title": "Tab Title 1",
                            "link": "/menu-link-1",
                        },
                        {
                            "title": "Tab Title 1",
                            "link": "/menu-link-1?sample=example",
                        },
                        {
                            "title": "Tab Title 1",
                            "link": "/menu-link-1/sample-1",
                        },
                    ],
                },
            ],
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "/menu-link-1",
                            },
                            {
                                "title": "Example Title 2",
                                "link": "/menu-link-2",
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_items_with_tabs():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/menu-link-1")
    sidebar = admin_site.get_sidebar_list(request)
    assert sidebar[0]["items"][0]["active"] is True
    assert sidebar[0]["items"][1]["active"] is False


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "/menu-link-1",
                                "badge": "hello badge",
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_badge_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    assert "hello badge" in response.content.decode()
    assert "nav-badge" in response.content.decode()


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "/menu-link-1",
                                "badge": "tests.test_sidebar_navigation.badge_callback",
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_badge_string_properly_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    assert "badge callback" in response.content.decode()
    assert "nav-badge" in response.content.decode()


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "/menu-link-1",
                                "badge": "tests.test_sidebar_navigation.badge_callback_empty",
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_badge_empty_string_not_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    assert "sidebar-badge" not in response.content.decode()


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Example Title 1",
                                "link": "/menu-link-1",
                                "badge": "tests.test_sidebar_navigation.badge_callback_none",
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_badge_none_not_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    assert "sidebar-badge" not in response.content.decode()


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Icon Template Title",
                                "link": "/menu-link-icon-template",
                                "icon_template": "icons/custom_icon.svg",
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_icon_template_path_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert "custom icon content" in content
    assert "Icon Template Title" in content


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Attrs Link",
                                "link": "/attrs-link",
                                "link_attrs": {
                                    "data-test": "42",
                                    "aria-label": "Custom Label",
                                },
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_link_attrs_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert 'data-test="42"' in content
    assert 'aria-label="Custom Label"' in content
    assert "Attrs Link" in content


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Parent Title",
                                "link": "/parent-link",
                                "items": [
                                    {
                                        "title": "Subitem Title 1",
                                        "link": "/subitem-link-1",
                                    },
                                    {
                                        "title": "Subitem Title 2",
                                        "link": "/subitem-link-2",
                                        "permission": lambda request: False,
                                    },
                                    {
                                        "title": "Subitem Title 3",
                                        "link": "/subitem-link-3",
                                        "active": lambda request: True,
                                    },
                                ],
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_items_with_subnavigation():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    sidebar = admin_site.get_sidebar_list(request)

    parent = sidebar[0]["items"][0]
    assert parent["title"] == "Parent Title"
    assert len(parent["items"]) == 3  # noqa: PLR2004

    assert parent["items"][0]["title"] == "Subitem Title 1"
    assert parent["items"][0]["has_permission"] is True
    assert parent["items"][0]["active"] is False

    assert parent["items"][1]["title"] == "Subitem Title 2"
    assert parent["items"][1]["has_permission"] is False

    assert parent["items"][2]["title"] == "Subitem Title 3"
    assert parent["items"][2]["has_permission"] is True
    assert parent["items"][2]["active"] is True


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "Parent Title",
                                "link": "/parent-link",
                                "items": [
                                    {
                                        "title": "Visible Subitem",
                                        "link": "/visible-subitem",
                                    },
                                    {
                                        "title": "Hidden Subitem",
                                        "link": "/hidden-subitem",
                                        "permission": lambda request: False,
                                    },
                                ],
                            },
                        ]
                    }
                ]
            },
        },
    }
)
def test_navigation_subnavigation_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()

    assert "Parent Title" in content
    assert "Visible Subitem" in content
    assert "Hidden Subitem" not in content
    assert 'data-bs-toggle="dropdown"' in content
    assert "nav-link-title" in content


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {"title": "URL name", "link": "admin:index"},
                            {"title": "Unknown name", "link": "admin:unknown"},
                            {
                                "title": "External",
                                "link": "https://example.com/admin:index",
                            },
                            {"title": "Path", "link": "/custom/path/"},
                            {
                                "title": "Callback",
                                "link": lambda request: reverse("admin:index"),
                            },
                        ],
                    }
                ]
            },
        },
    }
)
@pytest.mark.django_db
def test_navigation_links_given_as_url_names(admin_user):
    admin_site = TablerAdminSite()
    request = RequestFactory().get(reverse("admin:index"))
    request.user = admin_user
    sidebar = admin_site.get_sidebar_list(request)
    items = sidebar[0]["items"]

    assert [item["link"] for item in items[:4]] == [
        reverse("admin:index"),
        "admin:unknown",
        "https://example.com/admin:index",
        "/custom/path/",
    ]
    assert isinstance(items[4]["link"], Callable)
    assert items[4]["link_callback"] == reverse("admin:index")
    assert [item["active"] for item in items] == [True, False, False, False, True]


@override_settings(
    TABLER={
        **CONFIG_DEFAULTS,
        **{
            "SIDEBAR": {
                "navigation": [
                    {
                        "items": [
                            {
                                "title": "URL name link",
                                "icon": "dashboard",
                                "link": "admin:index",
                            },
                        ],
                    }
                ]
            },
        },
    }
)
def test_navigation_url_name_link_rendered(admin_client):
    response = admin_client.get(reverse("admin:index"))

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert f'href="{reverse("admin:index")}"' in content
    assert 'href="admin:index"' not in content
