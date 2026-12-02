import re

import pytest
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from django.forms import BooleanField, Form, formset_factory, modelformset_factory
from django.template import RequestContext, Template
from django.test import RequestFactory
from example.models import Tag

from tabler.widgets import TablerBooleanSwitchWidget


class SwitchForm(Form):
    is_active = BooleanField(required=False, widget=TablerBooleanSwitchWidget())


def render(template: str, form, helper, request, name: str = "form") -> str:
    form.helper = helper

    return Template("{% load crispy_forms_tags %}" + template).render(
        RequestContext(request, {name: form, "helper": helper})
    )


def delete_control(html: str) -> str:
    """The markup wrapping the DELETE checkbox of the first form."""

    wrapper = re.search(
        r'<div class="form-check([^"]*)">((?:(?!<div class="form-check).)*?)name="form-0-DELETE"',
        html,
        re.S,
    )

    assert wrapper, "the delete control is not rendered"
    return wrapper.group(0)


@pytest.fixture
def request_():
    return RequestFactory().get("/")


# --- the delete control of a formset is a switch


@pytest.mark.django_db
def test_formset_delete_control_is_a_switch_in_a_table(request_):
    # rows of stored objects carry the DELETE checkbox, new rows get a remove button instead
    formset = modelformset_factory(Tag, fields=["name"], can_delete=True, extra=1)(
        queryset=Tag.objects.none()
    )
    formset.forms[0].instance.pk = 1
    helper = FormHelper()
    helper.template = "tabler_crispy/layout/table_inline_formset.html"
    helper.form_tag = False
    helper.form_show_labels = False

    html = render("{% crispy formset helper %}", formset, helper, request_, "formset")
    control = delete_control(html)

    assert "form-switch" in control
    assert re.search(r'name="form-0-DELETE"[^>]*class="[^"]*form-check-input', html)


def test_formset_delete_control_is_a_switch_with_labels(request_):
    formset = formset_factory(SwitchForm, can_delete=True, extra=1)()
    helper = FormHelper()
    helper.form_tag = False

    html = render("{% crispy formset helper %}", formset, helper, request_, "formset")
    control = delete_control(html)

    assert "form-switch" in control


# --- a switch widget is rendered as a switch in every layout


def test_switch_widget_vertical(request_):
    helper = FormHelper()
    helper.form_tag = False
    helper.form_show_labels = True

    html = render("{% crispy form helper %}", SwitchForm(), helper, request_)

    assert re.search(r'<div class="form-check form-switch mb-0">', html)
    assert re.search(
        r'<input[^>]*name="is_active"[^>]*class="[^"]*form-check-input', html
    )


def test_switch_widget_horizontal(request_):
    helper = FormHelper()
    helper.form_tag = False
    helper.form_show_labels = True
    helper.form_class = "form-horizontal"

    html = render("{% crispy form helper %}", SwitchForm(), helper, request_)

    # the switch widget keeps its own wrapper inside the `form-switch` of the horizontal layout
    assert re.search(
        r'<span class="form-switch">\s*<span class="form-switch form-switch-standalone">\s*'
        r'<input[^>]*name="is_active"[^>]*class="[^"]*form-check-input',
        html,
    )


def test_checkbox_widget_stays_a_checkbox(request_):
    class CheckboxForm(Form):
        is_active = BooleanField(required=False)

    helper = FormHelper()
    helper.form_tag = False
    helper.form_show_labels = True

    html = render("{% crispy form helper %}", CheckboxForm(), helper, request_)

    assert "form-switch" not in html
    assert re.search(r'<div class="form-check mb-0">', html)


# --- the whole form template keeps the form tag and the buttons


def test_whole_form_renders_form_tag_and_buttons(request_):
    helper = FormHelper()
    helper.add_input(Submit("submit", "Save"))

    html = render("{% crispy form helper %}", SwitchForm(), helper, request_)

    assert re.search(r"<form[^>]*method=\"post\"", html)
    assert 'type="submit"' in html and "Save" in html
    assert "csrfmiddlewaretoken" in html
