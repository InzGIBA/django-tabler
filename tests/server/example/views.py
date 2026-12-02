from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import FormView, TemplateView

from example.forms import CrispyForm
from tabler.engine.backend import MinijinjaBackend
from tabler.views import TablerModelAdminViewMixin, TablerSiteViewMixin


class SiteExtraUrlView(TablerSiteViewMixin, TemplateView):
    title = "Site Extra URL"
    template_name = "site_extra_view.html"
    permission_required = (
        "example.view_user",
        "example.add_project",
    )


class ModelExtraUrlView(TablerModelAdminViewMixin, TemplateView):
    title = "Model Extra URL"
    template_name = "model_extra_view.html"
    permission_required = (
        "example.view_project",
        "example.add_project",
    )


class CrispyFormView(TablerModelAdminViewMixin, FormView):
    title = _("Crispy form")
    success_url = reverse_lazy("admin:crispy_form")
    permission_required = ("example.view_project",)
    template_name = "crispy_form.html"
    form_class = CrispyForm


def demo_dashboard(request):
    """Demo view to test the new Tabler + Minijinja UI."""
    import os

    # Use the Minijinja backend configured in TEMPLATES
    template_dir = os.path.join(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        ),
        "src",
        "tabler",
        "templates_v2",
    )
    params = {
        "NAME": "minijinja",
        "DIRS": [template_dir],
        "APP_DIRS": False,
        "OPTIONS": {"environment": {"auto_reload": True}},
    }
    backend = MinijinjaBackend(params)
    template = backend.get_template("pages/dashboard/ui/index.html")

    context = {
        "site_title": "Tabler Admin",
        "site_header": "Tabler Admin",
        "theme": "light",
        "lang": "en",
        "navigation": [
            {
                "title": "Main",
                "items": [
                    {
                        "title": "Dashboard",
                        "url": "/demo/",
                        "icon": "home",
                        "active": True,
                    },
                    {
                        "title": "Users",
                        "url": "/admin/auth/user/",
                        "icon": "users",
                        "active": False,
                    },
                    {
                        "title": "Settings",
                        "url": "#",
                        "icon": "settings",
                        "active": False,
                    },
                ],
            },
            {
                "title": "Content",
                "items": [
                    {"title": "Posts", "url": "#", "icon": "article", "active": False},
                    {
                        "title": "Categories",
                        "url": "#",
                        "icon": "category",
                        "active": False,
                    },
                ],
            },
        ],
        "breadcrumbs": [
            {"title": "Home", "url": "/demo/"},
            {"title": "Dashboard", "url": None},
        ],
        "app_list": [
            {
                "name": "Authentication",
                "models": [
                    {
                        "name": "Users",
                        "admin_url": "/admin/auth/user/",
                        "add_url": "/admin/auth/user/add/",
                    },
                    {
                        "name": "Groups",
                        "admin_url": "/admin/auth/group/",
                        "add_url": "/admin/auth/group/add/",
                    },
                ],
            },
            {
                "name": "Example App",
                "models": [
                    {"name": "Posts", "admin_url": "#", "add_url": "#"},
                    {"name": "Categories", "admin_url": "#", "add_url": None},
                ],
            },
        ],
    }

    html = template.render(context, request)
    return HttpResponse(html)
