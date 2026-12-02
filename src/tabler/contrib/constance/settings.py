from datetime import date, datetime, time

TABLER_CONSTANCE_ADDITIONAL_FIELDS = {
    str: [
        "django.forms.CharField",
        {
            "widget": "tabler.widgets.TablerAdminTextInputWidget",
            "required": False,
        },
    ],
    int: [
        "django.forms.IntegerField",
        {
            "widget": "tabler.widgets.TablerAdminIntegerFieldWidget",
        },
    ],
    float: [
        "django.forms.FloatField",
        {
            "widget": "tabler.widgets.TablerAdminDecimalFieldWidget",
        },
    ],
    bool: [
        "django.forms.BooleanField",
        {
            "widget": "tabler.widgets.TablerBooleanSwitchWidget",
            "required": False,
        },
    ],
    date: [
        "django.forms.DateField",
        {
            "widget": "tabler.widgets.TablerAdminDateWidget",
        },
    ],
    datetime: [
        "django.forms.DateTimeField",
        {
            "widget": "tabler.widgets.TablerAdminSplitDateTimeWidget",
        },
    ],
    time: [
        "django.forms.TimeField",
        {
            "widget": "tabler.widgets.TablerAdminTimeWidget",
        },
    ],
    "file_field": [
        "django.forms.fields.FileField",
        {
            "widget": "tabler.widgets.TablerAdminFileFieldWidget",
        },
    ],
    "image_field": [
        "django.forms.fields.ImageField",
        {
            "widget": "tabler.widgets.TablerAdminImageFieldWidget",
        },
    ],
}
