from django.apps import AppConfig
from django.contrib import admin
from django.contrib.admin import sites

from tabler.sites import TablerAdminSite


class DefaultAppConfig(AppConfig):
    name = "tabler"
    default = True

    def ready(self) -> None:
        site = TablerAdminSite()

        admin.site = site
        sites.site = site


class BasicAppConfig(AppConfig):
    name = "tabler"
