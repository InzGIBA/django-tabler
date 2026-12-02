import builtins
import importlib

import pytest
from django.http import QueryDict
from django.utils.datastructures import MultiValueDict
from django.utils.timezone import now
from example.models import Post
from moneyed import Money

from tabler.contrib.forms.widgets import ArrayWidget, WysiwygWidget
from tabler.sites import TablerAdminSite
from tabler.widgets import (
    TablerAdminAutocompleteWidget,
    TablerAdminBigIntegerFieldWidget,
    TablerAdminCheckboxSelectMultipleWidget,
    TablerAdminColorInputWidget,
    TablerAdminDateWidget,
    TablerAdminDecimalFieldWidget,
    TablerAdminEmailInputWidget,
    TablerAdminExpandableTextareaWidget,
    TablerAdminFileFieldWidget,
    TablerAdminImageFieldWidget,
    TablerAdminImageSmallFieldWidget,
    TablerAdminIntegerFieldWidget,
    TablerAdminIntegerRangeWidget,
    TablerAdminLocationWidget,
    TablerAdminMoneyWidget,
    TablerAdminMultipleAutocompleteWidget,
    TablerAdminNullBooleanSelectWidget,
    TablerAdminPasswordWidget,
    TablerAdminRadioSelectWidget,
    TablerAdminSelect2MultipleWidget,
    TablerAdminSelect2Widget,
    TablerAdminSelectMultipleWidget,
    TablerAdminSelectWidget,
    TablerAdminSingleDateWidget,
    TablerAdminSingleTimeWidget,
    TablerAdminSplitDateTimeVerticalWidget,
    TablerAdminSplitDateTimeWidget,
    TablerAdminTextareaWidget,
    TablerAdminTextInputWidget,
    TablerAdminTimeWidget,
    TablerAdminURLInputWidget,
    TablerAdminUUIDInputWidget,
    TablerBooleanSwitchWidget,
    TablerBooleanWidget,
    TablerForeignKeyRawIdWidget,
)


@pytest.mark.parametrize(
    "widget_class",
    [
        ArrayWidget,
        WysiwygWidget,
        TablerAdminTextInputWidget,
        TablerAdminURLInputWidget,
        TablerAdminColorInputWidget,
        TablerAdminUUIDInputWidget,
        TablerAdminIntegerRangeWidget,
        TablerAdminEmailInputWidget,
        TablerAdminImageFieldWidget,
        TablerAdminFileFieldWidget,
        TablerAdminImageSmallFieldWidget,
        TablerAdminDateWidget,
        TablerAdminSingleDateWidget,
        TablerAdminTimeWidget,
        TablerAdminSingleTimeWidget,
        TablerAdminTextareaWidget,
        TablerAdminExpandableTextareaWidget,
        TablerAdminIntegerFieldWidget,
        TablerAdminDecimalFieldWidget,
        TablerAdminBigIntegerFieldWidget,
        TablerAdminNullBooleanSelectWidget,
        TablerAdminSelectWidget,
        TablerAdminSelectMultipleWidget,
        TablerBooleanWidget,
        TablerBooleanSwitchWidget,
        TablerAdminPasswordWidget,
        TablerAdminRadioSelectWidget,
        TablerAdminAutocompleteWidget,
        TablerAdminMultipleAutocompleteWidget,
        TablerAdminSelect2Widget,
        TablerAdminSelect2MultipleWidget,
        TablerAdminCheckboxSelectMultipleWidget,
        TablerAdminLocationWidget,
    ],
)
def test_widgets_custom_css_class(widget_class):
    CUSTOM_CSS_CLASS = "my-custom-class"

    widget = widget_class(
        attrs={
            "class": CUSTOM_CSS_CLASS,
        }
    )

    # Render the widget
    if widget_class in (
        TablerAdminRadioSelectWidget,
        TablerAdminCheckboxSelectMultipleWidget,
    ):
        widget = widget_class(
            attrs={
                "class": CUSTOM_CSS_CLASS,
            },
            choices=(("aaa", "bbb"), ("ccc", "ddd")),
        )

        rendered = widget.render("test_field", "aaa")
    else:
        widget = widget_class(
            attrs={
                "class": CUSTOM_CSS_CLASS,
            }
        )
        rendered = widget.render("test_field", "test value")

    # Default Tailwind classes are still present
    if widget_class == TablerBooleanSwitchWidget:
        assert "appearance-none" in rendered
        assert "bg-base-300" in rendered
        assert "cursor-pointer" in rendered
    elif widget_class == TablerAdminTextInputWidget:
        assert "border" in rendered
        assert "border-base-" in rendered
        assert "bg-white" in rendered

    # Custom class is added to the widget
    assert CUSTOM_CSS_CLASS in rendered


@pytest.mark.parametrize(
    "widget_class",
    [
        TablerBooleanWidget,
        TablerBooleanSwitchWidget,
    ],
)
def test_widgets_boolean_check_test(widget_class):
    always_unchecked = widget_class(check_test=lambda value: False)
    assert (
        "checked"
        not in always_unchecked.get_context("test_field", True, {})["widget"]["attrs"]
    )

    always_checked = widget_class(check_test=lambda value: True)
    assert always_checked.get_context("test_field", False, {})["widget"]["attrs"][
        "checked"
    ]

    default = widget_class()
    assert default.get_context("test_field", True, {})["widget"]["attrs"]["checked"]
    assert (
        "checked" not in default.get_context("test_field", False, {})["widget"]["attrs"]
    )


def test_widgets_prefix_suffix():
    widget = TablerAdminTextInputWidget(
        attrs={
            "prefix": "prefix",
            "prefix_icon": "dashboard",
            "suffix": "suffix",
            "suffix_icon": "search",
        }
    )
    rendered = widget.render("test_field", "test value")
    assert "prefix" in rendered
    assert "dashboard" in rendered
    assert "suffix" in rendered
    assert "search" in rendered
    assert "material-symbols-outlined" in rendered


def test_widgets_money():
    widget = TablerAdminMoneyWidget(
        attrs={
            "class": "my-custom-class",
        }
    )
    rendered = widget.render("test_field", Money(100, "USD"))
    assert "my-custom-class" in rendered


def test_widgets_foreign_key_raw_id():
    widget = TablerForeignKeyRawIdWidget(
        rel=Post._meta.get_field("user").remote_field,
        admin_site=TablerAdminSite(),
        attrs={
            "class": "my-custom-class",
        },
    )
    rendered = widget.render("test_field", "test value")
    assert "my-custom-class" in rendered


@pytest.mark.parametrize(
    "widget_class",
    [
        TablerAdminSplitDateTimeWidget,
        TablerAdminSplitDateTimeVerticalWidget,
    ],
)
def test_widgets_split_datetime(widget_class):
    widget = widget_class(
        attrs={
            "class": "my-custom-class",
        }
    )
    rendered = widget.render("test_field", now())
    assert "my-custom-class" in rendered


def test_widgets_split_datetime_vertical_labels():
    widget = TablerAdminSplitDateTimeVerticalWidget(
        date_label="Custom date label",
        time_label="Custom time label",
        attrs={
            "class": "my-custom-class",
        },
    )
    rendered = widget.render("test_field", now())
    assert "Custom date label" in rendered
    assert "Custom time label" in rendered


def test_tabler_admin_money_widget_when_moneywidget_not_available(monkeypatch):
    import tabler.widgets as widgets_modified

    real_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name == "djmoney" or name.startswith("djmoney."):
            raise ImportError("No module named djmoney")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked_import)

    importlib.reload(widgets_modified)

    with pytest.raises(
        widgets_modified.TablerException, match="django-money not installed"
    ):
        widgets_modified.TablerAdminMoneyWidget()


def test_tabler_admin_location_widget_when_locationwidget_not_available(monkeypatch):
    import tabler.widgets as widgets_modified

    real_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name == "location_field" or name.startswith("location_field."):
            raise ImportError("No module named location_field")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked_import)

    importlib.reload(widgets_modified)

    with pytest.raises(
        widgets_modified.TablerException, match="django-location-field not installed"
    ):
        widgets_modified.TablerAdminLocationWidget()


def test_widgets_array():
    widget = ArrayWidget(
        widget_class=TablerAdminTextInputWidget,
        attrs={
            "class": "my-custom-class",
        },
    )
    rendered = widget.render("test_field", "test value")

    assert "test_field" in rendered
    assert "my-custom-class" in rendered


def test_widgets_array_no_value():
    widget = ArrayWidget(
        widget_class=TablerAdminTextInputWidget,
        attrs={
            "class": "my-custom-class",
        },
    )
    rendered = widget.render("test_field", None)

    assert "test_field" in rendered
    assert "my-custom-class" in rendered


def test_widgets_array_with_choices():
    widget = ArrayWidget(
        choices=(
            ("key1", "value1"),
            ("key2", "value2"),
        ),
    )
    rendered = widget.render("test_field", [])
    assert "key1" in rendered
    assert "value1" in rendered
    assert "key2" in rendered
    assert "value2" in rendered
    assert "select" in rendered


def test_widgets_array_value_from_datadict():
    widget = ArrayWidget(
        choices=(
            ("key1", "value1"),
            ("key2", "value2"),
        ),
    )
    values = widget.value_from_datadict(
        data=QueryDict("test_field=key1&test_field=key2"),
        files=MultiValueDict({"test_field": []}),
        name="test_field",
    )
    assert values == ["key1", "key2"]


def test_widgets_array_value_omitted_from_data():
    widget = ArrayWidget(
        choices=(
            ("key1", "value1"),
            ("key2", "value2"),
        ),
    )
    assert widget.value_omitted_from_data(
        data=QueryDict("test_field=key1&test_field=key2"),
        files=MultiValueDict({"test_field": []}),
        name="test_field",
    )

    assert not widget.value_omitted_from_data(
        data=QueryDict("test_field="),
        files=MultiValueDict({"test_field": []}),
        name="test_field",
    )


def test_widgets_array_decompress():
    widget = ArrayWidget()
    assert widget.decompress(None) == []
    assert widget.decompress("test value") == ["test value"]
    assert widget.decompress("test value1,test value2") == [
        "test value1",
        "test value2",
    ]
    assert widget.decompress(["test value1", "test value2"]) == [
        "test value1",
        "test value2",
    ]
