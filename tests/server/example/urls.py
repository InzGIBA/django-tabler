from django.contrib import admin
from django.urls import include, path

from example.views import demo_dashboard

urlpatterns = [
    path("demo/", demo_dashboard, name="demo-dashboard"),
    path("admin/", admin.site.urls),
    path("hijack/", include("hijack.urls")),
]
