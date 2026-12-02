import copy
from typing import Any

from django import forms
from django.db import models

from tabler import widgets
from tabler.models.fields import JSONSchemaField
from tabler.widgets import TablerAdminJSONSchemaWidget

FORMFIELD_OVERRIDES: dict[Any, Any] = {
    models.DateTimeField: {
        "form_class": forms.SplitDateTimeField,
        "widget": widgets.TablerAdminSplitDateTimeWidget,
    },
    models.DateField: {"widget": widgets.TablerAdminSingleDateWidget},
    models.TimeField: {"widget": widgets.TablerAdminSingleTimeWidget},
    models.EmailField: {"widget": widgets.TablerAdminEmailInputWidget},
    models.CharField: {"widget": widgets.TablerAdminTextInputWidget},
    models.URLField: {"widget": widgets.TablerAdminURLInputWidget},
    models.GenericIPAddressField: {"widget": widgets.TablerAdminTextInputWidget},
    models.UUIDField: {"widget": widgets.TablerAdminUUIDInputWidget},
    models.TextField: {"widget": widgets.TablerAdminTextareaWidget},
    models.NullBooleanField: {"widget": widgets.TablerAdminNullBooleanSelectWidget},
    models.BooleanField: {"widget": widgets.TablerBooleanSwitchWidget},
    models.IntegerField: {"widget": widgets.TablerAdminIntegerFieldWidget},
    models.BigIntegerField: {"widget": widgets.TablerAdminBigIntegerFieldWidget},
    models.DecimalField: {"widget": widgets.TablerAdminDecimalFieldWidget},
    models.FloatField: {"widget": widgets.TablerAdminDecimalFieldWidget},
    models.FileField: {"widget": widgets.TablerAdminFileFieldWidget},
    models.ImageField: {"widget": widgets.TablerAdminImageFieldWidget},
    models.DurationField: {"widget": widgets.TablerAdminTextInputWidget},
    models.JSONField: {"widget": widgets.TablerAdminTextareaWidget},
    JSONSchemaField: {"widget": TablerAdminJSONSchemaWidget},
}

######################################################################
# Postgres
######################################################################
try:
    from django.contrib.postgres.fields import ArrayField, IntegerRangeField
    from django.contrib.postgres.search import SearchVectorField

    FORMFIELD_OVERRIDES.update(
        {
            ArrayField: {"widget": widgets.TablerAdminTextareaWidget},
            SearchVectorField: {"widget": widgets.TablerAdminTextareaWidget},
            IntegerRangeField: {"widget": widgets.TablerAdminIntegerRangeWidget},
        }
    )
except ImportError:  # pragma: no cover
    pass

######################################################################
# Django Money
######################################################################
try:
    from djmoney.models.fields import MoneyField

    FORMFIELD_OVERRIDES.update(
        {
            MoneyField: {"widget": widgets.TablerAdminMoneyWidget},
        }
    )
except ImportError:  # pragma: no cover
    pass

######################################################################
# Inlines
######################################################################
FORMFIELD_OVERRIDES_INLINE = copy.deepcopy(FORMFIELD_OVERRIDES)

FORMFIELD_OVERRIDES_INLINE.update(
    {
        models.ImageField: {"widget": widgets.TablerAdminImageSmallFieldWidget},
    }
)
