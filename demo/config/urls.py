"""URL configuration of the django-tabler demo project."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    # The admin site is replaced by ``tabler.admin.TablerAdminSite`` automatically
    # because ``tabler`` comes first in INSTALLED_APPS.
    path("admin/", admin.site.urls),
    path("hijack/", include("hijack.urls", namespace="hijack")),
    path("", TemplateView.as_view(template_name="homepage.html"), name="home"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
