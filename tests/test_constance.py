import re
from http import HTTPStatus

import pytest
from constance import config
from django.urls import reverse_lazy


@pytest.fixture
def constance_url():
    return reverse_lazy("admin:constance_config_changelist")


@pytest.mark.django_db
def test_constance_page_renders(admin_client, constance_url):
    response = admin_client.get(constance_url)

    content = response.content.decode()
    assert response.status_code == HTTPStatus.OK
    assert 'name="SITE_NAME"' in content
    assert "General Settings" in content


@pytest.mark.django_db
def test_constance_saves_without_uploading_files(admin_client, constance_url):
    """The upload fields are optional, the rest of the settings can always be saved."""

    content = admin_client.get(constance_url).content.decode()
    version = re.search(r'name="version" value="([^"]*)"', content).group(1)

    response = admin_client.post(
        constance_url,
        {
            "version": version,
            "SITE_NAME": "Updated title",
            "SITE_DESCRIPTION": "",
            "THEME": "dark-blue",
            "SITE_URL": "",
            "SITE_BACKGROUND_COLOR": "#FFFFFF",
            "SITE_FONT_SIZE": 16,
            "SITE_ANALYTICS_ID": "",
            "SITE_MAINTENANCE_MESSAGE": "",
            "SITE_SOCIAL_LINKS": "",
            "SITE_FOOTER_TEXT": "",
            "SITE_META_KEYWORDS": "",
            "SITE_CACHE_TTL": 3600,
            "SITE_DATE_FORMAT": "%Y-%m-%d",
            "SITE_TIME_ZONE": "UTC",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    assert "Live settings updated successfully." in response.content.decode()
    assert config.SITE_NAME == "Updated title"
    assert config.THEME == "dark-blue"
