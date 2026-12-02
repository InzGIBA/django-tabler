import json
from collections.abc import Callable
from typing import Any

from django import forms
from django.conf import settings
from django.contrib.admin.options import VERTICAL
from django.contrib.admin.sites import AdminSite
from django.contrib.admin.widgets import (
    AdminBigIntegerFieldWidget,
    AdminDateWidget,
    AdminEmailInputWidget,
    AdminFileWidget,
    AdminIntegerFieldWidget,
    AdminRadioSelect,
    AdminSplitDateTime,
    AdminTextareaWidget,
    AdminTextInputWidget,
    AdminTimeWidget,
    AdminURLFieldWidget,
    AdminUUIDInputWidget,
    ForeignKeyRawIdWidget,
    RelatedFieldWidgetWrapper,
)
from django.db.models import ManyToOneRel
from django.forms import (
    CheckboxInput,
    CheckboxSelectMultiple,
    ClearableFileInput,
    MultiWidget,
    NullBooleanSelect,
    NumberInput,
    PasswordInput,
    Select,
    SelectMultiple,
)
from django.forms.widgets import Input
from django.utils.translation import gettext_lazy as _

from tabler.exceptions import TablerException

BUTTON_CLASSES = ["btn", "btn-primary"]

LABEL_CLASSES = ["form-label"]

CHECKBOX_LABEL_CLASSES = ["form-check-label"]

BASE_CLASSES = ["form-control"]

BASE_INPUT_CLASSES = [*BASE_CLASSES]

# Maximum width of a single-line input, enforced by the widget wrapper
INPUT_CLASSES = [*BASE_INPUT_CLASSES, "form-widget-input"]

DATETIME_CLASSES = [*BASE_INPUT_CLASSES, "form-widget-datetime"]

COLOR_CLASSES = [*BASE_CLASSES]

INPUT_CLASSES_READONLY = [*BASE_INPUT_CLASSES, "form-control-readonly"]

TEXTAREA_CLASSES = [*BASE_INPUT_CLASSES, "form-widget-textarea"]

TEXTAREA_EXPANDABLE_CLASSES = ["form-widget-textarea-expandable"]

SELECT_CLASSES = ["form-select", "form-widget-input"]

PROSE_CLASSES = ["prose"]

CHECKBOX_CLASSES = ["form-check-input"]

RADIO_CLASSES = ["form-check-input"]

SWITCH_CLASSES = ["form-check-input"]

FILE_CLASSES = ["form-file"]


class TablerPrefixSuffixMixin(Input):
    def get_context(
        self, name: str, value: Any, attrs: dict[str, Any] | None
    ) -> dict[str, Any]:
        context = super().get_context(name, value, attrs)
        widget = context["widget"]

        if "prefix" in self.attrs:
            widget["prefix"] = self.attrs["prefix"]
            del self.attrs["prefix"]

        if "prefix_icon" in self.attrs:
            widget["prefix_icon"] = self.attrs["prefix_icon"]
            del self.attrs["prefix_icon"]

        if "suffix" in self.attrs:
            widget["suffix"] = self.attrs["suffix"]
            del self.attrs["suffix"]

        if "suffix_icon" in self.attrs:
            widget["suffix_icon"] = self.attrs["suffix_icon"]
            del self.attrs["suffix_icon"]

        widget.update(
            {
                "name": name,
                "is_hidden": self.is_hidden,
                "required": self.is_required,
                "value": self.format_value(value),
                "attrs": self.build_attrs(self.attrs, attrs),
                "template_name": self.template_name,
            }
        )

        return {
            "widget": widget,
        }


class TablerAdminTextInputWidget(TablerPrefixSuffixMixin, AdminTextInputWidget):
    template_name = "tabler/widgets/text.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class TablerAdminURLInputWidget(AdminURLFieldWidget):
    template_name = "tabler/widgets/url.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class TablerAdminColorInputWidget(AdminTextInputWidget):
    template_name = "tabler/widgets/color.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "type": "color",
                "class": " ".join(
                    [*COLOR_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )

    def get_context(
        self, name: str, value: Any, attrs: dict[str, Any] | None
    ) -> dict[str, Any]:
        context = super().get_context(name, value, attrs)
        context.update(
            {
                "text_classes": " ".join(INPUT_CLASSES),
            }
        )
        return context


class TablerAdminUUIDInputWidget(AdminUUIDInputWidget):
    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class TablerAdminIntegerRangeWidget(MultiWidget):
    template_name = "tabler/widgets/range.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        attrs = attrs or {}

        attrs["class"] = " ".join(
            [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
        )

        _widgets = (NumberInput(attrs=attrs), NumberInput(attrs=attrs))

        super().__init__(_widgets, attrs)

    def decompress(self, value: str | None) -> tuple[Callable | None, ...]:
        return (value.lower, value.upper) if value else (None, None)


class TablerAdminEmailInputWidget(AdminEmailInputWidget):
    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class FileFieldMixin(ClearableFileInput):
    def get_context(
        self, name: str, value: Any, attrs: dict[str, Any] | None
    ) -> dict[str, Any]:
        widget = super().get_context(name, value, attrs)

        widget["widget"].update(
            {
                "class": " ".join(CHECKBOX_CLASSES),
                "file_wrapper_class": " ".join(FILE_CLASSES),
                "file_input_class": " ".join(
                    [
                        "form-file-input",
                        widget["widget"]["attrs"].pop("class", ""),
                    ]
                ),
            }
        )

        return widget


class TablerAdminImageFieldWidget(FileFieldMixin, AdminFileWidget):
    template_name = "tabler/widgets/clearable_file_input.html"


class TablerAdminFileFieldWidget(FileFieldMixin, AdminFileWidget):
    template_name = "tabler/widgets/clearable_file_input_small.html"


class TablerAdminImageSmallFieldWidget(FileFieldMixin, AdminFileWidget):
    template_name = "tabler/widgets/clearable_file_input_small.html"


class TablerAdminDateWidget(AdminDateWidget):
    template_name = "tabler/widgets/date.html"

    def __init__(
        self, attrs: dict[str, Any] | None = None, format: str | None = None
    ) -> None:
        attrs = {
            **(attrs or {}),
            "class": " ".join(
                [
                    "vDateField",
                    *DATETIME_CLASSES,
                    attrs.get("class", "") if attrs else "",
                ]
            ),
            "size": "10",
        }
        super().__init__(attrs=attrs, format=format)

    class Media:  # ty: ignore[incompatible-attribute-override]
        js = [
            "admin/js/core.js",
            "admin/js/calendar.js",
            "admin/js/admin/DateTimeShortcuts.js",
        ]


class TablerAdminSingleDateWidget(AdminDateWidget):
    template_name = "tabler/widgets/date.html"

    def __init__(
        self, attrs: dict[str, Any] | None = None, format: str | None = None
    ) -> None:
        attrs = {
            **(attrs or {}),
            "class": " ".join(
                [
                    "vDateField",
                    *DATETIME_CLASSES,
                    attrs.get("class", "") if attrs else "",
                ]
            ),
            "size": "10",
        }
        super().__init__(attrs=attrs, format=format)


class TablerAdminTimeWidget(AdminTimeWidget):
    template_name = "tabler/widgets/time.html"

    def __init__(
        self, attrs: dict[str, Any] | None = None, format: str | None = None
    ) -> None:
        attrs = {
            **(attrs or {}),
            "class": " ".join(
                [
                    "vTimeField",
                    *DATETIME_CLASSES,
                    attrs.get("class", "") if attrs else "",
                ]
            ),
            "size": "8",
        }
        super().__init__(attrs=attrs, format=format)

    class Media:  # ty: ignore[incompatible-attribute-override]
        js = [
            "admin/js/core.js",
            "admin/js/calendar.js",
            "admin/js/admin/DateTimeShortcuts.js",
        ]


class TablerAdminSingleTimeWidget(AdminTimeWidget):
    template_name = "tabler/widgets/time.html"

    def __init__(
        self, attrs: dict[str, Any] | None = None, format: str | None = None
    ) -> None:
        attrs = {
            **(attrs or {}),
            "class": " ".join(
                [
                    "vTimeField",
                    *DATETIME_CLASSES,
                    attrs.get("class", "") if attrs else "",
                ]
            ),
            "size": "8",
        }
        super().__init__(attrs=attrs, format=format)


class TablerAdminTextareaWidget(AdminTextareaWidget):
    template_name = "tabler/widgets/textarea.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        attrs = attrs or {}

        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [
                        "vLargeTextField",
                        *TEXTAREA_CLASSES,
                        attrs.get("class", "") if attrs else "",
                    ]
                ),
            }
        )


class TablerAdminExpandableTextareaWidget(TablerAdminTextareaWidget):
    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        attrs = attrs or {}

        attrs.update({"rows": 2})

        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [
                        "vLargeTextField",
                        *TEXTAREA_CLASSES,
                        *TEXTAREA_EXPANDABLE_CLASSES,
                        attrs.get("class", "") if attrs else "",
                    ]
                ),
            }
        )


class TablerAdminSplitDateTimeWidget(AdminSplitDateTime):
    template_name = "tabler/widgets/split_datetime.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        widgets = [
            TablerAdminDateWidget(attrs={"placeholder": _("Date")}),
            TablerAdminTimeWidget(attrs={"placeholder": _("Time")}),
        ]
        MultiWidget.__init__(self, widgets, attrs)

    class Media:
        js = [
            "admin/js/core.js",
            "admin/js/calendar.js",
            "admin/js/admin/DateTimeShortcuts.js",
        ]


class TablerAdminSplitDateTimeVerticalWidget(AdminSplitDateTime):
    template_name = "tabler/widgets/split_datetime_vertical.html"

    def __init__(
        self,
        attrs: dict[str, Any] | None = None,
        date_attrs: dict[str, Any] | None = None,
        time_attrs: dict[str, Any] | None = None,
        date_label: str | None = None,
        time_label: str | None = None,
    ) -> None:
        self.date_label = date_label
        self.time_label = time_label

        widgets = [
            TablerAdminDateWidget(attrs=date_attrs),
            TablerAdminTimeWidget(attrs=time_attrs),
        ]
        MultiWidget.__init__(self, widgets, attrs)

    def get_context(
        self, name: str, value: Any, attrs: dict[str, Any] | None
    ) -> dict[str, Any]:
        context = super().get_context(name, value, attrs)

        if self.date_label is not None:
            context["date_label"] = self.date_label
        else:
            context["date_label"] = _("Date")

        if self.time_label is not None:
            context["time_label"] = self.time_label
        else:
            context["time_label"] = _("Time")

        return context


class TablerAdminIntegerFieldWidget(AdminIntegerFieldWidget):
    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class TablerAdminDecimalFieldWidget(AdminIntegerFieldWidget):
    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class TablerAdminBigIntegerFieldWidget(AdminBigIntegerFieldWidget):
    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(
            attrs={
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            }
        )


class TablerAdminNullBooleanSelectWidget(NullBooleanSelect):
    template_name = "tabler/widgets/select.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        attrs = attrs or {}

        attrs["class"] = " ".join(
            [*SELECT_CLASSES, attrs.get("class", "") if attrs else ""]
        )
        super().__init__(attrs)


class TablerAdminSelectWidget(Select):
    template_name = "tabler/widgets/select.html"

    def __init__(
        self, attrs: dict[str, Any] | None = None, choices: tuple | list = ()
    ) -> None:
        attrs = attrs or {}

        attrs["class"] = " ".join(
            [*SELECT_CLASSES, attrs.get("class", "") if attrs else ""]
        )
        super().__init__(attrs, choices)


class TablerAdminSelect2Widget(Select):
    def __init__(
        self, attrs: dict[str, Any] | None = None, choices: tuple | list = ()
    ) -> None:
        attrs = attrs or {}

        attrs["data-theme"] = "admin-autocomplete"
        attrs["class"] = " ".join(
            ["tabler-admin-autocomplete", attrs.get("class", "") if attrs else ""]
        )

        super().__init__(attrs, choices)

    class Media:
        extra = "" if settings.DEBUG else ".min"
        js = (
            f"admin/js/vendor/jquery/jquery{extra}.js",
            "admin/js/vendor/select2/select2.full.js",
            "admin/js/jquery.init.js",
            "tabler/js/select2.init.js",
        )
        css = {
            "screen": (
                "admin/css/vendor/select2/select2.css",
                "admin/css/autocomplete.css",
            ),
        }


class TablerAdminSelectMultipleWidget(SelectMultiple):
    def __init__(
        self, attrs: dict[str, Any] | None = None, choices: tuple | list = ()
    ) -> None:
        attrs = attrs or {}

        attrs["class"] = " ".join(
            [*SELECT_CLASSES, attrs.get("class", "") if attrs else ""]
        )
        super().__init__(attrs, choices)


class TablerAdminSelect2MultipleWidget(SelectMultiple):
    def __init__(
        self, attrs: dict[str, Any] | None = None, choices: tuple | list = ()
    ) -> None:
        attrs = attrs or {}

        attrs["data-theme"] = "admin-autocomplete"
        attrs["class"] = " ".join(
            [
                "tabler-admin-autocomplete admin-autocomplete",
                attrs.get("class", "") if attrs else "",
            ]
        )

        super().__init__(attrs, choices)

    class Media:
        extra = "" if settings.DEBUG else ".min"
        js = (
            f"admin/js/vendor/jquery/jquery{extra}.js",
            "admin/js/vendor/select2/select2.full.js",
            "admin/js/jquery.init.js",
            "tabler/js/select2.init.js",
        )
        css = {
            "screen": (
                "admin/css/vendor/select2/select2.css",
                "admin/css/autocomplete.css",
            ),
        }


class TablerAdminRadioSelectWidget(AdminRadioSelect):
    template_name = "tabler/widgets/radio.html"
    option_template_name = "tabler/widgets/radio_option.html"

    def __init__(
        self, radio_style: int | None = None, *args: Any, **kwargs: Any
    ) -> None:
        super().__init__(*args, **kwargs)

        if radio_style is None:
            radio_style = VERTICAL

        self.radio_style = radio_style
        self.attrs["class"] = " ".join([*RADIO_CLASSES, self.attrs.get("class", "")])

    def get_context(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context(*args, **kwargs)
        context.update({"radio_style": self.radio_style})
        return context


class TablerAdminCheckboxSelectMultipleWidget(CheckboxSelectMultiple):
    template_name = "tabler/widgets/radio.html"
    option_template_name = "tabler/widgets/radio_option.html"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        self.attrs = {
            "class": " ".join(
                [*CHECKBOX_CLASSES, self.attrs.get("class", "") if self.attrs else ""]
            )
        }


class TablerBooleanWidget(CheckboxInput):
    def __init__(
        self, attrs: dict[str, Any] | None = None, check_test: Callable | None = None
    ) -> None:
        attrs = attrs or {}

        super().__init__(
            {
                **(attrs or {}),
                "class": " ".join(
                    [*CHECKBOX_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            },
            check_test,
        )


class TablerBooleanSwitchWidget(CheckboxInput):
    template_name = "tabler/widgets/switch.html"

    def __init__(
        self, attrs: dict[str, Any] | None = None, check_test: Callable | None = None
    ) -> None:
        attrs = attrs or {}

        super().__init__(
            {
                **(attrs or {}),
                "class": " ".join(
                    [*SWITCH_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            },
            check_test,
        )


class TablerForeignKeyRawIdWidget(ForeignKeyRawIdWidget):
    template_name = "tabler/widgets/foreign_key_raw_id.html"

    def __init__(
        self,
        rel: ManyToOneRel,
        admin_site: AdminSite,
        attrs: dict[str, Any] | None = None,
        using: Any | None = None,
    ) -> None:
        attrs = {
            **(attrs or {}),
            "class": " ".join(
                [
                    "vForeignKeyRawIdAdminField",
                    *INPUT_CLASSES,
                    attrs.get("class", "") if attrs else "",
                ]
            ),
        }
        super().__init__(rel, admin_site, attrs, using)


class TablerAdminPasswordWidget(PasswordInput):
    def __init__(
        self, attrs: dict[str, Any] | None = None, render_value: bool = False
    ) -> None:
        super().__init__(
            {
                **(attrs or {}),
                "class": " ".join(
                    [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                ),
            },
            render_value,
        )


class TablerAdminPasswordToggleWidget(TablerAdminPasswordWidget):
    template_name = "tabler/widgets/password_toggle.html"


class AutocompleteWidgetMixin(Select):
    is_required: bool

    def __init__(
        self, attrs: dict[str, Any] | None = None, choices: tuple | list = ()
    ) -> None:
        attrs = attrs or {}

        attrs.update(
            {
                "data-ajax--cache": "true",
                "data-ajax--delay": 250,
                "data-ajax--type": "GET",
                "data-theme": "admin-autocomplete",
                "data-allow-clear": json.dumps(not self.is_required),
                "data-placeholder": "",
                "class": " ".join(
                    [
                        "tabler-admin-autocomplete admin-autocomplete",
                        attrs.get("class", "") if attrs else "",
                    ]
                ),
            }
        )
        super().__init__(attrs, choices)

    class Media:
        extra = "" if settings.DEBUG else ".min"
        js = (
            f"admin/js/vendor/jquery/jquery{extra}.js",
            "admin/js/vendor/select2/select2.full.js",
            "admin/js/jquery.init.js",
            "tabler/js/select2.init.js",
        )
        css = {
            "screen": (
                "admin/css/vendor/select2/select2.css",
                "admin/css/autocomplete.css",
            ),
        }


class TablerAdminAutocompleteWidget(AutocompleteWidgetMixin, Select):
    option_template_name = "tabler/widgets/select_option_autocomplete.html"


class TablerAdminAutocompleteModelChoiceFieldWidget(AutocompleteWidgetMixin, Select):
    option_template_name = (
        "tabler/widgets/select_option_modelchoicefield_autocomplete.html"
    )


class TablerAdminMultipleAutocompleteWidget(AutocompleteWidgetMixin, SelectMultiple):
    option_template_name = "tabler/widgets/select_option_autocomplete.html"


class TablerAdminMultipleAutocompleteModelChoiceFieldWidget(
    AutocompleteWidgetMixin, SelectMultiple
):
    option_template_name = (
        "tabler/widgets/select_option_modelchoicefield_autocomplete.html"
    )


class TablerAdminRelatedFieldWrapperWidget(RelatedFieldWidgetWrapper):
    template_name = "tabler/widgets/related_widget_wrapper.html"


class TablerAdminJSONSchemaWidget(TablerAdminTextareaWidget):
    template_name = "tabler/widgets/json_schema.html"

    def __init__(self, attrs: dict[str, Any] | None = None) -> None:
        super().__init__(attrs)

        self.attrs["class"] += " hidden"

    def get_context(
        self, name: str, value: Any, attrs: dict[str, Any] | None
    ) -> dict[str, Any]:
        from tabler.utils import get_setting_value

        schema = self.attrs.pop("schema")

        context = super().get_context(name, value, attrs)
        forms = get_setting_value("FORMS")

        context.update(
            {
                "schema": schema,
                "schema_id": f"jsonschema-{context['widget']['attrs']['id']}",
                "form_classes": forms.get("classes", ""),
            }
        )

        return context

    class Media:
        js = [
            "tabler/js/jedison/jedison.js",
            "tabler/js/jedison/jedison.tabler.js",
        ]


try:
    from djmoney.forms.widgets import MoneyWidget
    from djmoney.settings import CURRENCY_CHOICES

    class TablerAdminMoneyWidget(MoneyWidget):
        template_name = "tabler/widgets/split_money.html"

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            attrs = {}

            if "attrs" in kwargs:
                attrs = kwargs.pop("attrs")

            super().__init__(
                amount_widget=TablerAdminTextInputWidget(attrs=attrs),
                currency_widget=TablerAdminSelectWidget(
                    choices=CURRENCY_CHOICES,
                    attrs={
                        "aria-label": _("Select currency"),
                    },
                ),
            )

except ImportError:

    class TablerAdminMoneyWidget(forms.Widget):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            raise TablerException("django-money not installed")


try:
    from location_field.widgets import LocationWidget

    class TablerAdminLocationWidget(LocationWidget):
        def __init__(self, attrs: dict[str, Any] | None = None, **kwargs: Any) -> None:
            based_fields = kwargs.pop("based_fields", [])
            super().__init__(
                attrs={
                    **(attrs or {}),
                    "class": " ".join(
                        [*INPUT_CLASSES, attrs.get("class", "") if attrs else ""]
                    ),
                },
                based_fields=based_fields,
                **kwargs,
            )
except ImportError:

    class TablerAdminLocationWidget:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            raise TablerException("django-location-field not installed")
