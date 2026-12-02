import datetime
import decimal
import json
from collections.abc import Callable, Iterable
from typing import Any

from django.conf import settings
from django.db import models
from django.db.models import Model
from django.template.loader import render_to_string
from django.utils import formats, timezone
from django.utils.hashable import make_hashable
from django.utils.html import format_html
from django.utils.module_loading import import_string
from django.utils.safestring import SafeString, SafeText, mark_safe

from tabler.exceptions import TablerException
from tabler.settings import get_config

try:
    from djmoney.models.fields import MoneyField
    from djmoney.money import Money
except ImportError:
    MoneyField = None
    Money = None


def _boolean_icon(field_val: Any) -> str:
    return render_to_string("tabler/helpers/boolean.html", {"value": field_val})


def display_for_header(value: Iterable, empty_value_display: str) -> SafeText:
    if not isinstance(value, list) and not isinstance(value, tuple):
        raise TablerException("Display header requires list or tuple")

    return mark_safe(
        render_to_string(
            "tabler/helpers/display_header.html",
            {
                "value": value,
            },
        )
    )


def display_for_dropdown(
    result: Model, field_name: Callable | str, value: Iterable, empty_value_display: str
) -> SafeText:
    return render_to_string(
        "tabler/helpers/display_dropdown.html",
        {
            "instance": result,
            "field_name": field_name,
            "value": value,
        },
    )


# A ``(key, text)`` pair carries the key of its label variant
LABEL_PAIR_LENGTH = 2


def _is_label_pair(item: Any) -> bool:
    return (
        isinstance(item, tuple | list)
        and len(item) == LABEL_PAIR_LENGTH
        and not isinstance(item[1], tuple | list)
    )


def display_for_label(value: Any, empty_value_display: str, label: Any) -> SafeText:
    """Render one badge, or several when ``value`` is a list or a tuple of items.

    With a dict ``label`` every badge looks up its own variant: an item is either
    a ``(key, text)`` pair or a plain value that is used as the key. A single
    ``(key, text)`` tuple keeps rendering one badge.
    """
    label_type = None
    multiple = False

    if isinstance(value, tuple | list) and not (
        isinstance(value, tuple) and _is_label_pair(value)
    ):
        multiple = True

        value = [
            {
                "text": item[1] if _is_label_pair(item) else item,
                "type": label.get(item[0] if _is_label_pair(item) else item)
                if isinstance(label, dict)
                else None,
            }
            for item in value
        ]
    elif isinstance(label, dict):
        if _is_label_pair(value):
            try:
                label_type = label[value[0]]
                value = value[1]
            except KeyError:
                value = value[0]
        elif value in label:
            label_type = label[value]

    return mark_safe(
        render_to_string(
            "tabler/helpers/display_label.html",
            {
                "label": value,
                "label_type": label_type,
                "multiple": multiple,
            },
        )
    )


def display_for_value(  # noqa: PLR0911
    value: Any,
    empty_value_display: str,
    boolean: bool = False,
) -> str:
    if boolean:
        return _boolean_icon(value)
    elif value is None:
        return empty_value_display
    elif isinstance(value, bool):
        return str(value)
    elif isinstance(value, datetime.datetime):
        return formats.localize(timezone.template_localtime(value))  # ty: ignore[missing-attribute]
    elif isinstance(value, datetime.date | datetime.time):
        return formats.localize(value)
    elif Money is not None and isinstance(value, Money):
        return str(value)
    elif isinstance(value, int | decimal.Decimal | float):
        return formats.number_format(value)
    elif isinstance(value, list | tuple):
        return ", ".join(str(v) for v in value)
    else:
        return str(value)


def display_for_field(value: Any, field: Any, empty_value_display: str) -> str:  # noqa: PLR0911, PLR0912
    if getattr(field, "flatchoices", None):
        try:
            return dict(field.flatchoices).get(value, empty_value_display)
        except TypeError:
            # Allow list-like choices.
            flatchoices = make_hashable(field.flatchoices)
            value = make_hashable(value)
            return dict(flatchoices).get(value, empty_value_display)
    elif isinstance(field, models.BooleanField):
        return _boolean_icon(value)
    elif value is None or value == "":
        return empty_value_display
    elif isinstance(field, models.DateTimeField):
        return formats.localize(timezone.template_localtime(value))  # ty: ignore[missing-attribute]
    elif isinstance(field, models.DateField | models.TimeField):
        return formats.localize(value)
    elif MoneyField is not None and isinstance(field, MoneyField):
        return str(value)
    elif isinstance(field, models.DecimalField):
        return formats.number_format(value, field.decimal_places)
    elif isinstance(field, models.IntegerField | models.FloatField):
        return formats.number_format(value)
    elif isinstance(field, models.FileField) and value:
        return format_html('<a href="{}">{}</a>', value.url, value)
    elif isinstance(field, models.JSONField) and value:
        try:
            return json.dumps(value, ensure_ascii=False, cls=field.encoder)
        except TypeError:
            return display_for_value(value, empty_value_display)
    else:
        return display_for_value(value, empty_value_display)


def prettify_json(data: Any, encoder: Any) -> SafeString | None:
    try:
        from pygments import highlight
        from pygments.formatters.html import HtmlFormatter
        from pygments.lexers.data import JsonLexer
    except ImportError:
        return None

    def format_response(response: str, theme: str) -> str:
        formatter = HtmlFormatter(
            style=theme,
            noclasses=True,
            nobackground=True,
            prestyles="white-space: pre-wrap; word-wrap: break-word;",
        )
        return highlight(response, JsonLexer(), formatter)

    response = json.dumps(data, sort_keys=True, indent=4, cls=encoder)

    return mark_safe(
        f'<div class="d-block hide-theme-dark">{format_response(response, "colorful")}</div>'
        f'<div class="d-block hide-theme-light">{format_response(response, "monokai")}</div>'
    )


def prettify_traceback(traceback: str) -> SafeString | None:
    try:
        from pygments import highlight
        from pygments.formatters.html import HtmlFormatter
        from pygments.lexers.python import PythonTracebackLexer
    except ImportError:
        return None

    def format_response(response: str, theme: str) -> str:
        formatter = HtmlFormatter(
            style=theme,
            noclasses=True,
            nobackground=True,
            prestyles="white-space: pre-wrap; word-wrap: break-word;",
        )
        return highlight(response, PythonTracebackLexer(), formatter)

    return mark_safe(
        f'<div class="d-block hide-theme-dark">{format_response(traceback, "colorful")}</div>'
        f'<div class="d-block hide-theme-light">{format_response(traceback, "monokai")}</div>'
    )


def parse_date_str(value: str) -> datetime.date | None:
    for format in settings.DATE_INPUT_FORMATS:
        try:
            return datetime.datetime.strptime(value, format).date()
        except (ValueError, TypeError):
            continue


def parse_datetime_str(value: str) -> datetime.datetime | None:
    for format in settings.DATETIME_INPUT_FORMATS:
        try:
            return datetime.datetime.strptime(value, format)
        except (ValueError, TypeError):
            continue


def hex_to_rgb(hex_color: str) -> list[int]:
    hex_color = hex_color.lstrip("#")

    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)

    return [r, g, b]


def hex_to_values(value: str) -> str:
    return ", ".join(str(item) for item in hex_to_rgb(value))


def convert_color(value: str) -> str:
    if value[0] == "#":
        return f"rgb({hex_to_values(value)})"
    elif value.startswith("rgb") or value.startswith("oklch"):
        return value
    elif isinstance(value, str) and all(part.isdigit() for part in value.split()):
        return f"rgb({', '.join(value.split(' '))})"
    elif isinstance(value, str) and all(
        part.strip().isdigit() for part in value.split(",")
    ):
        return f"rgb({', '.join(part.strip() for part in value.split(','))})"

    return value


def get_setting_value(key: str, *args: Any, **kwargs: Any) -> Any:
    settings_name = kwargs.pop("settings_name", "TABLER")
    config = get_config(settings_name)

    if key in config:
        return resolve_setting_value(config[key], *args)


def resolve_setting_value(value: str | Callable | None, *args: Any) -> Any:
    if value is None:
        return None

    if isinstance(value, str):
        try:
            callback = import_string(value)
            return callback(*args)
        except (ImportError, ValueError):
            pass

        return value

    if isinstance(value, Callable):
        return value(*args)

    return value
