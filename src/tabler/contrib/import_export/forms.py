from typing import Any

from django.forms import Form, HiddenInput
from django.forms.fields import BooleanField
from django.utils.translation import gettext_lazy as _
from import_export.forms import ExportForm as BaseExportForm
from import_export.forms import ImportForm as BaseImportForm
from import_export.forms import (
    SelectableFieldsExportForm as BaseSelectableFieldsExportForm,
)

from tabler.widgets import (
    TablerAdminFileFieldWidget,
    TablerAdminSelectWidget,
    TablerBooleanWidget,
)


class ImportExportWidgetsMixin(Form):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        if not isinstance(self.fields["resource"].widget, HiddenInput):
            self.fields["resource"].widget = TablerAdminSelectWidget(
                choices=self.fields["resource"].choices  # ty:ignore[missing-attribute]
            )

        format_choices = self.fields["format"].choices  # ty:ignore[missing-attribute]

        # Provide better label for default choice
        if len(format_choices) > 1 and format_choices[0][1] == "---":
            format_choices[0] = ("", _("Select format"))

        self.fields["format"].widget = TablerAdminSelectWidget(
            choices=format_choices,
            attrs={
                "class": self.fields["format"].widget.attrs.get("class", ""),
                "readonly": True if len(format_choices) == 1 else False,
            },
        )


class ImportForm(ImportExportWidgetsMixin, BaseImportForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        self.fields["import_file"].widget = TablerAdminFileFieldWidget(
            attrs=self.fields["import_file"].widget.attrs
        )


class ExportForm(ImportExportWidgetsMixin, BaseExportForm):
    pass


class SelectableFieldsExportForm(
    ImportExportWidgetsMixin, BaseSelectableFieldsExportForm
):
    def __init__(self, formats: Any, resources: Any, **kwargs: Any) -> None:
        super().__init__(formats, resources, **kwargs)

        for _key, field in self.fields.items():
            if isinstance(field, BooleanField):
                field.widget = TablerBooleanWidget()
