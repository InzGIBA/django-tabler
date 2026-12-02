"""Sidebar badges and changelist tabs of the demo."""

from typing import Any

from django.http import HttpRequest
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

from shop.models import Order, OrderStatus, Product, ProductStatus, Ticket, TicketStatus


def _count(queryset, limit: int) -> str:
    count = queryset.count()
    return f"{limit}+" if count > limit else str(count)


def pending_orders(request: HttpRequest) -> str:
    return _count(Order.objects.filter(status=OrderStatus.PENDING), 9)


def out_of_stock_products(request: HttpRequest) -> str:
    return _count(Product.objects.filter(status=ProductStatus.OUT_OF_STOCK), 9)


def open_tickets(request: HttpRequest) -> str:
    return _count(
        Ticket.objects.filter(status__in=[TicketStatus.OPEN, TicketStatus.PENDING]), 9
    )


def tabs_callback(request: HttpRequest) -> list[dict[str, Any]]:
    """Tabs shared by the commerce changelists and change forms."""

    def models(*names: str) -> list[dict[str, Any]]:
        return [{"name": f"shop.{name}"} for name in names]

    items = [
        {"title": _("Orders"), "link": reverse_lazy("admin:shop_order_changelist")},
        {"title": _("Products"), "link": reverse_lazy("admin:shop_product_changelist")},
        {
            "title": _("Categories"),
            "link": reverse_lazy("admin:shop_category_changelist"),
        },
        {"title": _("Tags"), "link": reverse_lazy("admin:shop_tag_changelist")},
    ]

    return [{"models": models("order", "product", "category", "tag"), "items": items}]
