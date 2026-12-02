"""Content of the demo dashboards.

Dashboards are composed from the library components (cards, charts, cohort table,
tracker, progress, table) in ``shop/templates/shop/dashboards/``. All numbers are
generated with a fixed seed so that the pages stay stable between reloads.
"""

import json
import math
import random
from datetime import date, timedelta
from typing import Any

from django.http import HttpRequest
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

WEEK_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def chart(labels: list[str], *datasets: dict) -> str:
    """JSON payload for the chart components (``data-value`` of the canvas)."""

    return json.dumps({"labels": labels, "datasets": list(datasets)})


def series(
    values: list[float], color: str = "var(--tblr-primary)", **extra: Any
) -> dict:
    return {"label": "Dataset 1", "data": values, "borderColor": color, **extra}


def random_values(rng: random.Random, count: int, low: int, high: int) -> list[int]:
    return [rng.randint(low, high) for _ in range(count)]


def number(value: float, decimals: int = 2) -> str:
    return f"${value:,.{decimals}f}"


def numeric_cell(value: str, align: str = "text-end") -> dict:
    return {
        "content": mark_safe(f'<span class="tabular-nums">{value}</span>'),
        "class": align,
    }


def header_cell(value: str, align: str = "") -> dict:
    return {
        "content": mark_safe(f'<span class="text-nowrap">{value}</span>'),
        "class": align,
    }


def cohort(seed: int) -> dict:
    """Retention cohorts: one row per day and one column per group, the darker the higher the rate."""

    rng = random.Random(seed)
    today = date.today()
    rows = []

    for row_index in range(8):
        cells = []
        total = 0

        for column_index in range(9):
            rate = max(
                2, min(98, rng.randint(45, 95) - column_index * rng.randint(8, 14))
            )
            value = rng.randint(200, 5000)
            total += value
            step = min(90, rate // 20 * 20 + 10)
            cells.append(
                {"value": value, "subtitle": f"{rate}%", "color": f"bg-primary-{step}"}
            )

        rows.append(
            {
                "header": {
                    "title": (today - timedelta(days=row_index)).strftime("%B %d, %Y"),
                    "subtitle": f"Total {total:,}",
                },
                "cols": cells,
            }
        )

    headers = [
        {
            "title": f"Group #{index + 1}",
            "subtitle": f"Total {rng.randint(7_000, 37_000):,}",
        }
        for index in range(9)
    ]

    return {"headers": headers, "rows": rows}


def system_status_tracker() -> list[dict]:
    rng = random.Random(5)

    return [
        {
            "href": "#",
            "tooltip": f"{date.today() - timedelta(days=index)}: OK",
            "color": rng.choice(
                ["bg-primary", "bg-blue", "bg-secondary", "bg-azure-lt"]
            ),
            "class": "flex-grow-0 w-1",
        }
        for index in range(64)
    ]


def retention_tracker() -> list[dict]:
    return [
        {
            "href": "#",
            "tooltip": _("Marketing (44%)"),
            "color": "bg-primary",
            "class": "flex-grow-0 w-44",
        },
        {
            "href": "#",
            "tooltip": _("Analytics (40%)"),
            "color": "bg-secondary",
            "class": "flex-grow-0 w-40",
        },
        {
            "href": "#",
            "tooltip": _("Key account (16%)"),
            "color": "bg-azure-lt",
            "class": "flex-grow-0 w-16",
        },
    ]


def top_earnings() -> dict:
    rng = random.Random(3)
    today = date.today()
    rows = []

    for index in range(7):
        rows.append(
            {
                "cols": [
                    header_cell(
                        (today - timedelta(days=6 - index)).strftime("%b. %d, %Y")
                    ),
                    numeric_cell(number(rng.randint(120_000, 360_000) / 100)),
                    numeric_cell(number(rng.randint(90_000, 310_000) / 100)),
                ]
            }
        )

    return {
        "headers": [
            _("Day"),
            header_cell(_("Income"), "text-end"),
            header_cell(_("Expenses"), "text-end"),
        ],
        "rows": rows,
    }


def metrics() -> list[dict]:
    return [
        {"title": _("Total users"), "value": "12,847", "trend": 15},
        {"title": _("Active users"), "value": "8,932", "trend": 8},
        {"title": _("New signups"), "value": "1,456", "trend": 23},
        {"title": _("Churn rate"), "value": "234", "trend": -5},
        {"title": _("Monthly revenue"), "value": "$89,567", "trend": 12},
        {"title": _("Conversion rate"), "value": "3.4%", "trend": 0},
        {"title": _("Avg. session time"), "value": "4m 32s", "trend": 7},
        {"title": _("Bounce rate"), "value": "42.8%", "trend": -3},
        {"title": _("Page views"), "value": "156,789", "trend": 18},
        {"title": _("Support tickets"), "value": "89", "trend": -12},
        {"title": _("Satisfaction"), "value": "4.7/5", "trend": 2},
        {"title": _("Mobile users"), "value": "7,834", "trend": 25},
        {"title": _("Email opens"), "value": "23,456", "trend": 9},
        {"title": _("Social shares"), "value": "1,234", "trend": 14},
        {"title": _("API calls"), "value": "456,789", "trend": 6},
        {"title": _("Server uptime"), "value": "99.9%", "trend": 0},
    ]


def weekly_stats() -> list[dict]:
    return [
        {"title": _("Weekly logins"), "value": "20,134", "trend": 12},
        {"title": _("Active sessions"), "value": "8,541", "trend": 8},
        {"title": _("Emails sent"), "value": "38,971", "trend": 3},
        {"title": _("Feedback received"), "value": "1,268", "trend": 14},
        {"title": _("Bug reports"), "value": "42", "trend": -2},
    ]


def retention_context(seed: int) -> dict[str, Any]:
    return {
        "cohort": cohort(seed),
        "retention_tracker": retention_tracker(),
        "weekly_stats": weekly_stats(),
        "metrics": metrics(),
        "top_earnings": top_earnings(),
    }


def system_context() -> dict[str, Any]:
    rng = random.Random(11)
    labels = [f"{hour}:{minute:02d}" for hour in range(9, 17) for minute in range(60)]

    cpu = [
        round(
            max(
                8,
                min(
                    98,
                    55
                    + 30 * math.sin(index / 23) * math.cos(index / 61)
                    + rng.uniform(-14, 14),
                ),
            )
        )
        for index in range(len(labels))
    ]
    memory = [
        round(max(2, min(60, 12 + 18 * abs(math.sin(index / 37)) + rng.uniform(-6, 6))))
        for index in range(len(labels))
    ]

    functions = [
        (_("CPU usage"), "45.67 seconds", 78, number(89.23), "bg-red"),
        (_("Memory usage"), "89.12 seconds", 34, number(156.78), "bg-orange"),
        (_("Disk usage"), "156.89 seconds", 67, number(234.56), "bg-yellow"),
        (_("Network usage"), "23.45 seconds", 91, number(67.89), "bg-blue"),
        (_("Error rate"), "78.34 seconds", 2, number(45.12), "bg-green"),
    ]
    regions = [
        (
            "us-west-1",
            _("Online"),
            "99.99%",
            "3",
            "512 KB",
            "2024-05-22 15:30",
            "bg-green",
        ),
        (
            "eu-central-1",
            _("Degraded"),
            "98.02%",
            "6",
            "410 KB",
            "2024-06-12 11:10",
            "bg-yellow",
        ),
        (
            "ap-southeast-2",
            _("Offline"),
            "96.24%",
            "12",
            "238 KB",
            "2024-06-10 09:17",
            "bg-red",
        ),
        (
            "sa-east-1",
            _("Online"),
            "99.20%",
            "1",
            "390 KB",
            "2024-06-11 20:55",
            "bg-green",
        ),
        (
            "ca-central-1",
            _("Maintenance"),
            "97.50%",
            "9",
            "127 KB",
            "2024-06-08 17:42",
            "bg-blue",
        ),
        (
            "af-south-1",
            _("Unknown"),
            "94.78%",
            "17",
            "65 KB",
            "2024-06-12 08:06",
            "bg-secondary",
        ),
    ]

    def function_row(
        name: str, timing: str, usage: int, price: str, color: str
    ) -> dict:
        progress = mark_safe(
            f'<div class="progress flex-grow-1 progress-sm"><div class="progress-bar bg-primary" style="width: {usage}%"></div></div>'
        )
        return {
            "cols": [
                {
                    "content": mark_safe(
                        f'<span class="d-inline-flex align-items-center gap-3"><span class="shape shape-xs {color}"></span>{name}</span>'
                    )
                },
                timing,
                {
                    "content": mark_safe(
                        f'<div class="d-flex align-items-center gap-3">{progress}<span class="text-secondary">{usage}%</span></div>'
                    )
                },
                numeric_cell(price),
            ]
        }

    def region_row(
        name: str,
        status: str,
        uptime: str,
        checked: str,
        size: str,
        when: str,
        color: str,
    ) -> dict:
        return {
            "cols": [
                name,
                status,
                {
                    "content": mark_safe(
                        f'<span class="d-inline-flex align-items-center gap-3"><span class="shape shape-xs {color}"></span>{uptime}</span>'
                    )
                },
                when,
                checked,
                numeric_cell(size),
            ]
        }

    return {
        "system_chart": chart(
            labels,
            {
                "label": str(_("CPU usage")),
                "data": cpu,
                "borderColor": "var(--tblr-primary)",
            },
            {
                "label": str(_("Memory usage")),
                "data": memory,
                "borderColor": "var(--tblr-red)",
            },
        ),
        "system_tracker": system_status_tracker(),
        "function_table": {
            "headers": [
                _("Function"),
                _("Time"),
                _("Average usage"),
                header_cell(_("Total price"), "text-end"),
            ],
            "rows": [function_row(*row) for row in functions],
        },
        "region_table": {
            "headers": [
                _("Region"),
                _("Status"),
                _("Uptime"),
                _("Last Checked"),
                _("Error Count"),
                header_cell(_("Response Size"), "text-end"),
            ],
            "rows": [region_row(*row) for row in regions],
        },
    }


def commerce_context() -> dict[str, Any]:
    rng = random.Random(5)
    days = WEEK_DAYS * 5
    weeks = WEEK_DAYS * 2
    trending = [
        (_("Social marketing e-book"), number(1262.89), 14),
        (_("Freelancing tasks"), number(6778.28), 20),
        (_("Development coaching"), number(8290.54), 92),
        (_("Product consulting"), number(3974.63), 25),
        (_("Other income"), number(8076.5), 31),
        (_("Course sales"), number(7343.22), 81),
        (_("Ads revenue"), number(2252.34), 100),
    ]

    return {
        "product_performance": chart(
            days,
            series(random_values(rng, len(days), 20, 100), borderWidth=3),
        ),
        "revenue_chart": chart(weeks, series(random_values(rng, len(weeks), 200, 900))),
        "expenses_chart": chart(
            weeks, series(random_values(rng, len(weeks), 150, 800), "var(--tblr-red)")
        ),
        "trending": [
            {"title": title, "value": value, "percent": percent}
            for title, value, percent in trending
        ],
    }


def spending_context() -> dict[str, Any]:
    categories = [
        (
            "bg-blue",
            "34,231",
            _("Advertising"),
            "18,750",
            _("Google Ads"),
            "12,340",
            _("Meta Ads"),
            "3,141",
            _("Other"),
        ),
        (
            "bg-green",
            "12,340",
            _("Marketing"),
            "18,750",
            _("Social Media"),
            "12,340",
            _("Search Engines"),
            "3,141",
            _("Other"),
        ),
        (
            "bg-orange",
            "18,750",
            _("Travel"),
            "8,920",
            _("Hotels"),
            "6,340",
            _("Flights"),
            "3,490",
            _("Car Rentals"),
        ),
        (
            "bg-red",
            "8,750",
            _("Food & Drinks"),
            "4,250",
            _("Restaurants"),
            "2,890",
            _("Cafes"),
            "1,610",
            _("Supermarkets"),
        ),
    ]
    labels = [
        str(_("Marketing")),
        str(_("Sales")),
        str(_("Operations")),
        str(_("Technology")),
    ]
    radar_labels = [
        str(_(label))
        for label in (
            "Marketing",
            "Operations",
            "Technology",
            "Personnel",
            "Equipment",
            "Travel",
            "Utilities",
        )
    ]

    def donut(seed: int) -> str:
        rng = random.Random(seed)

        return chart(
            labels,
            {
                "label": "Dataset 1",
                "data": random_values(rng, len(labels), 18, 50),
                "backgroundColor": [
                    "var(--tblr-primary)",
                    "var(--tblr-blue)",
                    "var(--tblr-azure)",
                    "var(--tblr-secondary-lt)",
                ],
            },
        )

    spenders = [
        ("$22,500", "John Doe", "sample@example.com"),
        ("$18,500", "Jane Doe", "sample2@example.com"),
        ("$15,500", "Jim Doe", "sample3@example.com"),
    ]

    return {
        "spenders": [
            {"amount": amount, "name": name, "email": email}
            for amount, name, email in spenders
        ],
        "spending_categories": [
            {
                "color": color,
                "value": value,
                "title": title,
                "table": {
                    "rows": [
                        [label_a, numeric_cell(number_a)],
                        [label_b, numeric_cell(number_b)],
                        [label_c, numeric_cell(number_c)],
                    ]
                },
            }
            for color, value, title, number_a, label_a, number_b, label_b, number_c, label_c in categories
        ],
        "doughnut_chart": donut(21),
        "pie_chart": donut(21),
        "radar_chart": chart(
            radar_labels,
            {
                "label": "Dataset 1",
                "data": random_values(random.Random(9), len(radar_labels), 18, 92),
                "borderColor": "var(--tblr-primary)",
            },
        ),
    }


def dashboard_callback(request: HttpRequest, context: dict[str, Any]) -> dict[str, Any]:
    """``DASHBOARD_CALLBACK``: content of the default dashboard (the admin index page)."""

    context.update(retention_context(1))
    return context
