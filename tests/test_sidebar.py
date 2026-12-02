from django.contrib.auth.models import AnonymousUser
from django.test.client import RequestFactory
from django.test.utils import override_settings

from tabler.settings import CONFIG_DEFAULTS
from tabler.sites import TablerAdminSite


def test_sidebar_defaults():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)
    assert context["sidebar_show_all_applications"] is False
    assert context["sidebar_show_search"] is False
    assert context["sidebar_navigation"] == []


@override_settings(TABLER={**CONFIG_DEFAULTS, **{"SITE_VERSION": "v1.0.0"}})
def test_sidebar_with_site_version():
    admin_site = TablerAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)
    assert context["site_version"] == "v1.0.0"
