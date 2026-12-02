from typing import TYPE_CHECKING, Any

from django.contrib import messages
from django.contrib.admin import AdminSite
from django.contrib.admin.filters import ListFilter
from django.contrib.admin.views.main import ChangeList as BaseChangeList
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views import View
from django.views.generic import ListView
from django.views.generic.base import ContextMixin

from tabler.exceptions import TablerException
from tabler.forms import DatasetChangeListSearchForm

if TYPE_CHECKING:
    from django.contrib.admin.options import ModelAdmin


def is_htmx_request(request: HttpRequest) -> bool:
    """Check if the request is an HTMX request."""
    return request.headers.get("HX-Request") == "true"


def get_htmx_target(request: HttpRequest) -> str:
    """Get the HTMX target element ID."""
    return request.headers.get("HX-Target", "")


def htmx_partial_response(
    request: HttpRequest,
    full_template: str,
    partial_template: str,
    context: dict[str, Any],
    backend: Any = None,
) -> HttpResponse:
    """
    Return either full page or partial based on HTMX request.

    If the request is an HTMX request, renders the partial_template.
    Otherwise, renders the full_template.

    When a minijinja backend is provided, it uses that for rendering.
    Otherwise, falls back to Django's standard render shortcut.
    """
    if is_htmx_request(request):
        template_name = partial_template
    else:
        template_name = full_template

    if backend:
        template = backend.get_template(template_name)
        return HttpResponse(template.render(context, request))

    from django.shortcuts import render

    return render(request, template_name, context)


class ChangeList(BaseChangeList):
    def __init__(self, request: HttpRequest, *args: Any, **kwargs: Any) -> None:
        super().__init__(request, *args, **kwargs)


class DatasetChangeList(ChangeList):
    is_dataset = True

    def __init__(self, request: HttpRequest, *args: Any, **kwargs: Any) -> None:
        self.search_var = f"{kwargs['model']._meta.model_name}-q"
        self.page_var = f"{kwargs['model']._meta.model_name}-p"

        _search_form = DatasetChangeListSearchForm(
            request.GET, search_var=self.search_var
        )

        if not _search_form.is_valid():
            for error in _search_form.errors.values():
                messages.error(request, ", ".join(error))  # ty: ignore[no-matching-overload]

        self.dataset_search_query = _search_form.cleaned_data.get(self.search_var) or ""

        super().__init__(request, *args, **kwargs)

    def get_results(self, request: HttpRequest) -> None:
        try:
            self.page_num = int(request.GET.get(self.page_var, 1))
        except ValueError:
            self.page_num = 1

        super().get_results(request)

    def get_queryset(
        self, request: HttpRequest, exclude_parameters: list[str | None] | None = None
    ) -> QuerySet:
        self.query = self.dataset_search_query
        return super().get_queryset(request, exclude_parameters)

    def get_filters(
        self, request: HttpRequest
    ) -> tuple[list[ListFilter], bool, dict[str, bool | str], bool, bool]:
        # Disable filters for dataset
        return ([], False, {}, False, False)


class TablerSiteViewMixin(PermissionRequiredMixin, ContextMixin, View):
    admin_site: AdminSite | None = None

    def __init__(self, admin_site: AdminSite | None = None, **kwargs: Any) -> None:
        self.admin_site = admin_site
        super().__init__(**kwargs)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        if self.admin_site is None:
            raise TablerException(
                "TablerSiteViewMixin was not provided with 'admin_site' argument"
            )

        if not hasattr(self, "title"):
            raise TablerException(
                "TablerSiteViewMixin was not provided with 'title' attribute"
            )

        self.request.current_app = self.admin_site.name

        context = super().get_context_data(**kwargs)
        context.update(
            **self.admin_site.each_context(self.request),
            **{
                "title": self.title,
            },
        )

        return context


class TablerModelAdminViewMixin(PermissionRequiredMixin, ContextMixin, View):
    model_admin: "ModelAdmin | None" = None

    def __init__(self, model_admin: "ModelAdmin | None" = None, **kwargs: Any) -> None:
        self.model_admin = model_admin
        super().__init__(**kwargs)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        if self.model_admin is None:
            raise TablerException(
                "TablerModelAdminViewMixin was not provided with 'model_admin' argument"
            )

        if not hasattr(self, "title"):
            raise TablerException(
                "TablerModelAdminViewMixin was not provided with 'title' attribute"
            )

        self.request.current_app = self.model_admin.admin_site.name

        context = super().get_context_data(**kwargs)
        context.update(
            {
                **self.model_admin.admin_site.each_context(self.request),
                "title": self.title,
                "model_admin": self.model_admin,
            }
        )

        return context


class BaseAutocompleteView(ListView):
    paginate_by = 20

    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:
        super().get(request, *args, **kwargs)
        context = self.get_context_data()

        return JsonResponse(
            {
                "results": [
                    {
                        "id": str(obj.pk),
                        "text": str(obj),
                    }
                    for obj in context["object_list"]
                ],
                "pagination": {
                    "more": context["page_obj"].has_next(),
                },
            }
        )
