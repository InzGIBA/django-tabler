"""Custom pages of the demo: dashboards, UI element pages and django-crispy-forms pages.

Every view is registered in ``TABLER["SITE_VIEWS"]`` and receives the full admin layout
through ``TablerSiteViewMixin``.
"""

from typing import Any

from django.contrib import messages
from django.db import transaction
from django.db.models import ProtectedError
from django.forms import modelformset_factory
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import FormView, TemplateView

from shop import dashboards
from shop.dashboards import header_cell
from shop.forms import (
    CategoryForm,
    ContactForm,
    ContactFormHelper,
    ContactFormsetHelper,
)
from shop.models import Category
from tabler.views import TablerSiteViewMixin

DASHBOARDS = {
    "system": (
        _("System dashboard"),
        "shop/dashboards/system.html",
        dashboards.system_context,
    ),
    "retention": (
        _("Retention dashboard"),
        "shop/dashboards/retention.html",
        lambda: dashboards.retention_context(2),
    ),
    "commerce": (
        _("Commerce dashboard"),
        "shop/dashboards/commerce.html",
        dashboards.commerce_context,
    ),
    "spending": (
        _("Spending dashboard"),
        "shop/dashboards/spending.html",
        dashboards.spending_context,
    ),
}


class DemoPageView(TablerSiteViewMixin):
    """Base of the custom pages: any active staff member may open them."""

    permission_required = ()


class DashboardView(DemoPageView, TemplateView):
    """Dashboards reachable at /admin/dashboard/<slug>/."""

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        slug = kwargs["slug"]

        if slug not in DASHBOARDS:
            from django.http import Http404

            raise Http404(f"Unknown dashboard {slug!r}.")

        title, template_name, provider = DASHBOARDS[slug]
        self.title = str(title)
        self.template_name = template_name
        self.provider = provider

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(self.provider())
        return context


class ButtonsView(DemoPageView, TemplateView):
    """Every variant and size of the button component, as form buttons and as links."""

    title = _("Button styles")
    template_name = "shop/pages/buttons.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        variants = [
            {"title": _("Primary button"), "variant": "primary"},
            {"title": _("Danger button"), "variant": "danger"},
            {"title": _("Secondary button"), "variant": "secondary"},
            {"title": _("Default button"), "variant": "default"},
            {"title": _("Ghost button"), "variant": "ghost"},
        ]
        sizes = [
            {"title": _("Medium"), "size": "lg"},
            {"title": _("Default")},
            {"title": _("Small"), "size": "sm"},
            {"title": _("Disabled"), "disabled": True},
        ]

        return {
            **super().get_context_data(**kwargs),
            "sections": [
                {"title": _("Form button styles"), "variants": variants, "href": False},
                {"title": _("Link button styles"), "variants": variants, "href": True},
            ],
            "sizes": sizes,
            "disabled_attrs": {"aria-disabled": "true", "tabindex": "-1"},
            "button_disabled_attrs": {"disabled": "disabled"},
        }


def tables_context() -> dict[str, Any]:
    def link(value: str) -> dict:
        from django.utils.safestring import mark_safe

        return {"content": mark_safe(f'<a href="#" class="text-link">{value}</a>')}

    products = [
        [
            link("Gizmo Turbo"),
            "A speedy and versatile gadget for daily use.",
            "189.99",
            "76",
            "GZM-7842",
        ],
        [
            link("UltraWidget X"),
            "The next-gen widget with smart features.",
            "279.50",
            "42",
            "UWX-0021",
        ],
        [
            link("NanoDevice Mini"),
            "Compact device for mobile professionals.",
            "99.00",
            "150",
            "NDM-9987",
        ],
        [
            link("MegaWidget Pro"),
            "Robust professional widget for heavy-duty tasks.",
            "499.99",
            "11",
            "MWP-5500",
        ],
    ]

    def product_table(first: str = "Name") -> dict:
        return {
            "headers": [
                first,
                "Description",
                {"content": "Price", "class": "text-end"},
                "Stock",
                "SKU",
            ],
            "rows": [{"cols": row} for row in products],
        }

    def rating(value: str) -> dict:
        return {"content": value, "class": "text-end"}

    collapsible = {
        "headers": ["ID", "Color", "Status", header_cell("Rating", "text-end")],
        "rows": [
            {
                "cols": ["101", "Red", "Active", rating("4.7")],
                "table": {
                    "headers": ["ID", "Color", "Status", "Rating"],
                    "rows": [
                        ["205", "Blue", "Pending", rating("3.9")],
                        ["333", "Green", "Inactive", rating("5.0")],
                    ],
                    "collapsible": True,
                    "striped": 1,
                },
            },
            ["205", "Blue", "Pending", rating("3.9")],
            ["333", "Green", "Inactive", rating("5.0")],
            ["501", "Yellow", "Active", rating("4.3")],
        ],
    }

    return {
        "products": product_table(),
        "products_md": product_table(),
        "products_card": product_table(),
        "collapsible": collapsible,
    }


class TablesView(DemoPageView, TemplateView):
    title = _("Tables")
    template_name = "shop/pages/tables.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        return {**super().get_context_data(**kwargs), **tables_context()}


class VerticalFormView(DemoPageView, FormView):
    title = _("Crispy vertical form")
    template_name = "shop/pages/crispy_form.html"
    form_class = ContactForm
    success_url = reverse_lazy("admin:crispy_vertical")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        return {**super().get_context_data(**kwargs), "orientation": "vertical"}


class HorizontalFormView(DemoPageView, FormView):
    title = _("Crispy horizontal form")
    template_name = "shop/pages/crispy_form.html"
    form_class = ContactForm
    success_url = reverse_lazy("admin:crispy_horizontal")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        return {**super().get_context_data(**kwargs), "orientation": "horizontal"}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.helper = ContactFormHelper(orientation="horizontal")
        return form


class FormsetView(DemoPageView, FormView):
    title = _("Crispy form with formset")
    template_name = "shop/pages/crispy_formset.html"
    success_url = reverse_lazy("admin:crispy_formset")

    def get_form_class(self):
        return modelformset_factory(
            Category,
            form=CategoryForm,
            fields=["name", "slug", "is_active"],
            extra=1,
            can_delete=True,
        )

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.helper = ContactFormsetHelper()
        return form

    def form_valid(self, form) -> HttpResponse:
        try:
            with transaction.atomic():
                form.save()
        except ProtectedError:
            # Categories with products keep them: the whole formset stays as it was.
            messages.error(
                self.request,
                _("Categories that still contain products cannot be deleted."),
            )
            return redirect(self.get_success_url())

        return super().form_valid(form)
