"""Admin configuration of the demo: every changelist and change form feature on a realistic domain."""

import json
import random
from datetime import timedelta

from django.contrib import admin, messages
from django.contrib.admin import ChoicesFieldListFilter, ShowFacets
from django.contrib.admin.filters import SimpleListFilter
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.core.validators import EMPTY_VALUES
from django.db.models import Count, DateField
from django.db.models.functions import TruncWeek
from django.http import HttpRequest
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.html import format_html, mark_safe
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext
from hijack.contrib.admin import HijackUserAdminMixin
from import_export.admin import ImportExportModelAdmin
from import_export.resources import ModelResource
from reversion.admin import VersionAdmin
from waffle.admin import SampleAdmin as BaseSampleAdmin
from waffle.admin import SwitchAdmin as BaseSwitchAdmin
from waffle.models import Flag, Sample, Switch

from shop.forms import ConfirmDialogForm, OrderForm, ProductForm, TicketForm
from shop.models import (
    Category,
    Customer,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    ProductStatus,
    Tag,
    TagType,
    Ticket,
    TicketStatus,
    User,
    UserProduct,
)
from tabler.admin import ModelAdmin, StackedInline, TabularInline
from tabler.contrib.filters.admin import (
    AllValuesCheckboxFilter,
    AutocompleteSelectFilter,
    BooleanRadioFilter,
    ChoicesDropdownFilter,
    FieldTextFilter,
    RangeDateFilter,
    RelatedDropdownFilter,
    SliderNumericFilter,
)
from tabler.contrib.forms.widgets import WysiwygWidget
from tabler.contrib.import_export.forms import (
    ExportForm,
    ImportForm,
    SelectableFieldsExportForm,
)
from tabler.contrib.waffle.admin import FlagAdmin as BaseFlagAdmin
from tabler.datasets import BaseDataset
from tabler.decorators import action, display
from tabler.enums import ActionVariant
from tabler.forms import (
    AdminPasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)
from tabler.paginator import InfinitePaginator
from tabler.templatetags.tabler import tabler_icon
from tabler.widgets import TablerAdminImageFieldWidget

admin.site.unregister(Group)
admin.site.unregister(Site)
admin.site.unregister(Flag)
admin.site.unregister(Switch)
admin.site.unregister(Sample)

WEEKS = 26
SPARKLINE_POINTS = 24
ORDER_STATUS_LABELS = {
    OrderStatus.PENDING: "warning",
    OrderStatus.PROCESSING: "info",
    OrderStatus.SHIPPED: "primary",
    OrderStatus.DELIVERED: "success",
    OrderStatus.CANCELLED: "secondary",
}
PRODUCT_STATUS_LABELS = {
    ProductStatus.ACTIVE: "success",
    ProductStatus.INACTIVE: "secondary",
    ProductStatus.OUT_OF_STOCK: "danger",
    ProductStatus.DISCONTINUED: "danger",
    ProductStatus.PREORDER: "warning",
}
TICKET_STATUS_LABELS = {
    TicketStatus.OPEN: "primary",
    TicketStatus.PENDING: "warning",
    TicketStatus.ON_HOLD: "secondary",
    TicketStatus.CLOSED: "success",
    TicketStatus.RESOLVED: "success",
    TicketStatus.CANCELLED: "secondary",
}
TAG_TYPE_LABELS = {
    TagType.LOCAL: "secondary",
    TagType.VISIBLE: "primary",
    TagType.LOW_PRIORITY: "secondary",
    TagType.CUSTOMER_FACING: "info",
    TagType.APPROVED: "success",
    TagType.UNENCRYPTED: "danger",
    TagType.ACTION_REQUIRED: "danger",
    TagType.INFORMATIONAL: "info",
    TagType.TERTIARY: "secondary",
    TagType.TRACKED: "primary",
    TagType.DELAYED: "warning",
    TagType.QUEUED: "warning",
    TagType.UNASSIGNED: "secondary",
    TagType.PERMANENT: "secondary",
}


def sparkline(values, width=140, height=40) -> str:
    """A small line chart for changelist rows and stat cards."""

    return render_to_string(
        "tabler/components/chart/line.html",
        {
            "data": json.dumps(
                {
                    "labels": [str(index) for index in range(len(values))],
                    "datasets": [
                        {
                            "label": "Dataset 1",
                            "data": values,
                            "borderColor": "var(--tblr-primary)",
                            "displayXAxis": False,
                            "displayYAxis": False,
                        }
                    ],
                }
            ),
            "width": width,
            "height": height,
            "tooltip": "false",
            "responsive": "false",
        },
    )


def thumbnail(image, size: int = 32) -> dict | None:
    """Image descriptor accepted as the fourth element of a ``@display(header=True)`` value."""

    if not image:
        return None

    return {"path": image.url, "width": size, "height": size}


######################################################################
# Inlines and datasets
######################################################################


class TagRelationInline(StackedInline):
    model = Product.tags.through
    tab = True
    extra = 0
    fields = ["tag"]

    def get_queryset(self, request, *args, **kwargs):
        return super().get_queryset(request, *args, **kwargs).order_by("pk")


class OrderItemInline(TabularInline):
    model = OrderItem
    fields = ["product", "quantity", "price", "file"]
    show_title = False
    autocomplete_fields = ["product"]
    ordering_field = "weight"
    hide_ordering_field = True
    extra = 0


class OrderTicketInline(StackedInline):
    model = Ticket
    fields = ["name", "status", "note"]
    ordering_field = "weight"
    hide_ordering_field = True
    extra = 0


class CustomerOrderInline(StackedInline):
    model = Order
    fields = ["number", "status"]
    ordering_field = "id"
    hide_ordering_field = True
    extra = 0
    inlines = [OrderItemInline]


class UserProductInline(TabularInline):
    model = UserProduct
    fields = ["name", "price"]
    show_title = False
    ordering_field = "id"
    hide_ordering_field = True
    extra = 0
    per_page = 10


class OrderDatasetAdmin(ModelAdmin):
    search_fields = ["number", "customer__first_name", "customer__last_name"]


class OrderDataset(BaseDataset):
    model = Order
    model_admin = OrderDatasetAdmin
    tab = True
    title = _("Orders")


######################################################################
# Orders
######################################################################


class OrderResource(ModelResource):
    class Meta:
        model = Order
        fields = ("id", "number", "status", "customer__email", "created_at")


@admin.register(Order)
class OrderAdmin(VersionAdmin, ImportExportModelAdmin, ModelAdmin):
    form = OrderForm
    import_form_class = ImportForm
    export_form_class = ExportForm
    resource_classes = [OrderResource]
    list_before_template = "shop/changelist/orders_stats.html"
    list_display = [
        "number",
        "customer",
        "display_products",
        "display_total",
        "display_status",
    ]
    list_display_links = ["number"]
    show_facets = ShowFacets.ALWAYS
    list_filter = [
        ("status", ChoicesFieldListFilter),
        ("customer", AutocompleteSelectFilter),
        ("created_at", RangeDateFilter),
    ]
    list_filter_options = {"status": {"horizontal": True, "label": _("Status")}}
    search_fields = [
        "number",
        "customer__first_name",
        "customer__last_name",
        "customer__email",
    ]
    list_per_page = 100
    readonly_fields = ["total"]
    inlines = [OrderItemInline, OrderTicketInline]
    actions_row = [
        "check_status",
        "duplicate",
        {"title": _("More"), "items": ["cancel"]},
    ]
    actions_detail = ["send_invoice", {"title": _("More"), "items": ["cancel"]}]
    actions_submit_line = ["mark_as_shipped"]
    # Changelist actions: the selected rows are handled in bulk (delete_selected stays available).
    actions = ["ship_selected"]

    def get_queryset(self, request: HttpRequest):
        return (
            super()
            .get_queryset(request)
            .select_related("customer")
            .annotate(items_count=Count("items"))
        )

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        form.instance.recalculate_total()

    def changelist_view(self, request, extra_context=None):
        """Status counters above the list: the total per status, the trend and weekly orders."""

        counters = dict(Order.objects.values_list("status").annotate(total=Count("pk")))
        weekly = {
            (week, status): total
            for week, status, total in Order.objects.annotate(
                week=TruncWeek("created_at", output_field=DateField())
            )
            .values_list("week", "status")
            .annotate(total=Count("pk"))
        }
        # Weeks start on Monday, like the dates produced by TruncWeek.
        monday = timezone.localdate() - timedelta(days=timezone.localdate().weekday())
        weeks = [
            monday - timedelta(weeks=offset) for offset in range(WEEKS - 1, -1, -1)
        ]
        stats = []

        for status in OrderStatus:
            counts = [weekly.get((week, status), 0) for week in weeks]
            previous, recent = sum(counts[:4]), sum(counts[-4:])
            stats.append(
                {
                    "title": status.label,
                    "value": counters.get(status, 0),
                    "trend": round((recent - previous) / previous * 100)
                    if previous
                    else 0,
                    "sparkline": mark_safe(sparkline(counts)),
                }
            )

        extra_context = {**(extra_context or {}), "order_stats": stats}

        return super().changelist_view(request, extra_context)

    @display(description=_("Products"), ordering="items_count")
    def display_products(self, obj):
        count = getattr(obj, "items_count", None)
        count = obj.items.count() if count is None else count

        return format_html(
            '<span class="d-inline-flex align-items-center gap-2">{}{}</span>',
            tabler_icon("stack", "icon-inline text-secondary"),
            ngettext("%(count)d product", "%(count)d products", count)
            % {"count": count},
        )

    @display(description=_("Total price"), ordering="total")
    def display_total(self, obj):
        return obj.total

    @display(description=_("Status"), label=ORDER_STATUS_LABELS)
    def display_status(self, obj):
        return obj.status, obj.get_status_display()

    @action(
        description=_("Check status"),
        icon="tabler:external-link",
        extra_options={"display_in_dropdown": False},
    )
    def check_status(self, request, object_id):
        order = self.get_object(request, object_id)
        messages.success(
            request,
            _("Order %(order)s is %(status)s.")
            % {"order": order, "status": order.get_status_display()},
        )
        return redirect(reverse_lazy("admin:shop_order_changelist"))

    @action(description=_("Duplicate order"), icon="tabler:copy")
    def duplicate(self, request, object_id):
        order = self.get_object(request, object_id)
        clone = Order.objects.create(
            number=f"{order.number}-COPY",
            customer=order.customer,
            status=OrderStatus.PENDING,
        )
        OrderItem.objects.bulk_create(
            OrderItem(
                order=clone,
                product=item.product,
                quantity=item.quantity,
                price=item.price,
                weight=item.weight,
            )
            for item in order.items.all()
        )
        clone.recalculate_total()
        messages.success(
            request,
            _("Order %(order)s duplicated as %(clone)s.")
            % {"order": order, "clone": clone},
        )
        return redirect(reverse_lazy("admin:shop_order_changelist"))

    @action(description=_("Cancel order"), variant=ActionVariant.DANGER)
    def cancel(self, request, object_id):
        order = self.get_object(request, object_id)
        order.status = OrderStatus.CANCELLED
        order.save(update_fields=["status"])
        messages.success(request, _("Order %(order)s cancelled.") % {"order": order})
        return redirect(reverse_lazy("admin:shop_order_changelist"))

    @action(
        description=_("Send invoice"),
        icon="tabler:file-invoice",
        dialog={
            "title": _("Send invoice"),
            "description": _(
                "The invoice is sent to the customer connected to the order."
            ),
            "form_class": ConfirmDialogForm,
        },
    )
    def send_invoice(self, request, form, object_id):
        messages.success(
            request,
            _("Invoice sent. Notification: %(notify)s")
            % {"notify": form.cleaned_data["notify_customer"]},
        )
        return redirect(reverse_lazy("admin:shop_order_change", args=[object_id]))

    @action(description=_("Mark as shipped"), variant=ActionVariant.WARNING)
    def mark_as_shipped(self, request, obj):
        obj.status = OrderStatus.SHIPPED
        obj.save(update_fields=["status"])
        messages.success(
            request, _("Order %(order)s marked as shipped.") % {"order": obj}
        )

    @action(description=_("Ship selected orders"))
    def ship_selected(self, request, queryset):
        shipped = queryset.update(status=OrderStatus.SHIPPED)
        self.message_user(
            request,
            ngettext(
                "%(count)d order was marked as shipped.",
                "%(count)d orders were marked as shipped.",
                shipped,
            )
            % {"count": shipped},
            level=messages.SUCCESS,
        )


######################################################################
# Products
######################################################################


class ProductResource(ModelResource):
    class Meta:
        model = Product
        fields = ("id", "name", "slug", "status", "price", "category__name")


@admin.register(Product)
class ProductAdmin(VersionAdmin, ImportExportModelAdmin, ModelAdmin):
    form = ProductForm
    import_form_class = ImportForm
    export_form_class = SelectableFieldsExportForm
    resource_classes = [ProductResource]
    prepopulated_fields = {"slug": ("name",)}
    conditional_fields = {
        "restock_note": "status == 'out_of_stock'",
        "discontinued_at": "status == 'discontinued'",
    }
    list_display = [
        "display_name",
        "price",
        "display_status",
        "display_category",
        "display_tags",
    ]
    list_display_links = ["display_name"]
    show_facets = ShowFacets.ALWAYS
    list_filter = [
        ("status", ChoicesFieldListFilter),
        ("category", RelatedDropdownFilter),
        ("price", SliderNumericFilter),
        ("released_at", RangeDateFilter),
        ("is_active", BooleanRadioFilter),
        ("name", FieldTextFilter),
    ]
    list_filter_options = {"status": {"horizontal": True, "label": _("Status")}}
    search_fields = ["name", "slug"]
    ordering_field = "weight"
    hide_ordering_field = True
    paginator = InfinitePaginator
    list_per_page = 20
    inlines = [TagRelationInline]
    change_form_datasets = [OrderDataset]
    fieldsets = [
        (
            _("Product"),
            {
                "fields": (
                    "slug",
                    "name",
                    ("status", "category"),
                    # Conditional fields: shown right below the status they depend on, see conditional_fields.
                    "restock_note",
                    "discontinued_at",
                    "color",
                    ("price",),
                    ("image", "instructions"),
                    "description",
                ),
                "classes": ["tab"],
            },
        ),
        (
            _("JSON"),
            {
                "fields": ("labels",),
                "classes": ["tab"],
            },
        ),
        (
            _("Metadata"),
            {
                "fields": ("metadata",),
                "classes": ["tab"],
            },
        ),
        (
            _("Publishing"),
            {
                "fields": ("released_at", "is_active"),
                "classes": ["tab"],
            },
        ),
    ]
    actions_list = ["rebuild_search_index", "export_catalog_dialog"]
    actions_row = ["duplicate", {"title": _("More"), "items": ["archive"]}]
    actions_detail = [
        "export_catalog_dialog",
        {"title": _("More"), "items": ["archive"]},
    ]
    actions_submit_line = ["save_and_create_draft"]

    def get_queryset(self, request: HttpRequest):
        return (
            super()
            .get_queryset(request)
            .select_related("category")
            .prefetch_related("tags")
        )

    @display(description=_("Name"), header=True, ordering="name")
    def display_name(self, obj):
        return obj.name, obj.slug, None, thumbnail(obj.image, 40)

    @display(description=_("Status"), label=PRODUCT_STATUS_LABELS)
    def display_status(self, obj):
        return obj.status, obj.get_status_display()

    @display(description=_("Category"), label="primary")
    def display_category(self, obj):
        return obj.category.name if obj.category else None

    @display(description=_("Tags"), label=TAG_TYPE_LABELS)
    def display_tags(self, obj):
        return [(tag.type, tag.name) for tag in obj.tags.all()]

    @action(description=_("Rebuild search index"), icon="tabler:refresh")
    def rebuild_search_index(self, request):
        messages.success(
            request,
            _("Search index rebuilt for %(count)s products.")
            % {"count": Product.objects.count()},
        )
        return redirect(reverse_lazy("admin:shop_product_changelist"))

    @action(
        description=_("Catalog settings"),
        dialog={
            "title": _("Export catalog"),
            "description": _("Choose what is exported into the catalog file."),
            "form_class": ConfirmDialogForm,
        },
    )
    def export_catalog_dialog(self, request, form):
        messages.success(
            request,
            _("Catalog exported. Notification: %(notify)s")
            % {"notify": form.cleaned_data["notify_customer"]},
        )
        return redirect(reverse_lazy("admin:shop_product_changelist"))

    @action(
        description=_("Duplicate"),
        icon="tabler:copy",
        extra_options={"display_in_dropdown": False},
    )
    def duplicate(self, request, object_id):
        product = self.get_object(request, object_id)
        clone = Product.objects.get(pk=product.pk)
        clone.pk = None
        clone.slug = f"{product.slug}-copy"
        clone.name = f"{product.name} (copy)"
        clone.save()
        messages.success(
            request, _("Product %(product)s duplicated.") % {"product": product}
        )
        return redirect(reverse_lazy("admin:shop_product_changelist"))

    @action(description=_("Archive"), variant=ActionVariant.DANGER)
    def archive(self, request, object_id):
        product = self.get_object(request, object_id)
        product.status = ProductStatus.DISCONTINUED
        product.is_active = False
        product.save(update_fields=["status", "is_active"])
        messages.success(
            request, _("Product %(product)s archived.") % {"product": product}
        )
        return redirect(reverse_lazy("admin:shop_product_changelist"))

    @action(description=_("Save and create draft"), variant=ActionVariant.SUCCESS)
    def save_and_create_draft(self, request, obj):
        messages.success(
            request, _("Draft created for %(product)s.") % {"product": obj}
        )


######################################################################
# Categories and tags
######################################################################


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ["name", "slug", "display_products", "is_active"]
    list_display_links = ["name"]
    list_editable = ["is_active"]
    list_filter = [("is_active", BooleanRadioFilter)]
    search_fields = ["name", "slug"]
    exclude = ["weight"]
    ordering_field = "weight"
    hide_ordering_field = True
    list_per_page = 50

    def get_queryset(self, request: HttpRequest):
        return super().get_queryset(request).annotate(products_count=Count("products"))

    @display(description=_("Products"), ordering="products_count")
    def display_products(self, obj):
        return obj.products_count


@admin.register(Tag)
class TagAdmin(ModelAdmin):
    list_display = ["name", "display_type", "display_products"]
    list_display_links = ["name"]
    list_filter = [("type", ChoicesDropdownFilter)]
    search_fields = ["name"]
    exclude = ["weight"]
    ordering_field = "weight"
    hide_ordering_field = True
    list_filter_sheet = False
    actions_row = [{"title": _("More"), "items": ["make_visible"]}]

    def get_queryset(self, request: HttpRequest):
        return super().get_queryset(request).annotate(products_count=Count("products"))

    @display(description=_("Type"), label=TAG_TYPE_LABELS)
    def display_type(self, obj):
        return obj.type, obj.get_type_display()

    @display(description=_("Products"), ordering="products_count")
    def display_products(self, obj):
        return obj.products_count

    @action(description=_("Make visible"))
    def make_visible(self, request, object_id):
        tag = self.get_object(request, object_id)
        tag.type = TagType.VISIBLE
        tag.save(update_fields=["type"])
        messages.success(request, _("Tag %(tag)s is now visible.") % {"tag": tag})
        return redirect(reverse_lazy("admin:shop_tag_changelist"))


######################################################################
# Customers
######################################################################


@admin.register(Customer)
class CustomerAdmin(VersionAdmin, ModelAdmin):
    list_display = [
        "display_name",
        "phone",
        "country",
        "display_orders",
        "display_trend",
    ]
    list_display_links = ["display_name"]
    list_filter = [
        ("country", AllValuesCheckboxFilter),
        ("email", FieldTextFilter),
    ]
    search_fields = ["first_name", "last_name", "email", "phone"]
    ordering_field = "weight"
    hide_ordering_field = True
    exclude = ["weight"]
    inlines = [CustomerOrderInline]
    actions_detail = [{"title": _("More"), "items": ["send_welcome"]}]

    def get_queryset(self, request: HttpRequest):
        return super().get_queryset(request).annotate(orders_count=Count("orders"))

    @display(description=_("Full Name"), header=True, ordering="first_name")
    def display_name(self, obj):
        initials = f"{obj.first_name[:1]}{obj.last_name[:1]}"
        return f"{obj.first_name} {obj.last_name}", obj.email, initials, None

    @display(description=_("Orders"), ordering="orders_count")
    def display_orders(self, obj):
        return obj.orders_count

    @display(description="")
    def display_trend(self, obj):
        rng = random.Random(obj.pk)
        values = []
        value = rng.randint(20, 60)

        for _step in range(SPARKLINE_POINTS):
            value = max(5, min(95, value + rng.randint(-12, 12)))
            values.append(value)

        return mark_safe(sparkline(values))

    @action(description=_("Send welcome e-mail"))
    def send_welcome(self, request, object_id):
        messages.success(request, _("Welcome e-mail sent."))
        return redirect(reverse_lazy("admin:shop_customer_change", args=[object_id]))


######################################################################
# Tickets
######################################################################


class CreatedYearFilter(SimpleListFilter):
    """Horizontal filter listing the years found in the tickets, as pills."""

    title = _("Year")
    parameter_name = "created_year"

    def lookups(self, request, model_admin):
        return [
            (date.year, str(date.year))
            for date in model_admin.get_queryset(request).dates("created_at", "year")
        ]

    def queryset(self, request, queryset):
        if self.value() in EMPTY_VALUES:
            return queryset

        return queryset.filter(created_at__year=self.value())


@admin.register(Ticket)
class TicketAdmin(VersionAdmin, ModelAdmin):
    form = TicketForm
    list_display = ["name", "customer", "order", "status", "created_at"]
    list_display_links = ["name"]
    list_editable = ["status"]
    list_filter = [
        CreatedYearFilter,
        ("customer", AutocompleteSelectFilter),
        ("status", ChoicesDropdownFilter),
    ]
    list_filter_options = {"created_year": {"horizontal": True, "label": _("Year")}}
    search_fields = ["name", "customer__first_name", "customer__last_name"]
    ordering_field = "weight"
    hide_ordering_field = True
    exclude = ["weight"]
    list_per_page = 15
    list_max_show_all = True


######################################################################
# Users, groups, sites
######################################################################


@admin.register(User)
class UserAdmin(HijackUserAdminMixin, BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm
    list_display = ["username", "is_active", "is_staff", "is_superuser"]
    list_filter = [
        ("is_active", BooleanRadioFilter),
        ("country", ChoicesFieldListFilter),
    ]
    search_fields = ["username", "first_name", "last_name", "email"]
    inlines = [UserProductInline]
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "username",
                    "password",
                )
            },
        ),
        (
            _("Personal info"),
            {
                "fields": (
                    ("first_name", "last_name"),
                    "email",
                    ("phone", "country"),
                    "bio",
                ),
                "classes": ["tab"],
            },
        ),
        (
            _("Location"),
            {
                "fields": ("address", "city", "avatar"),
                "classes": ["tab"],
            },
        ),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ["tab"],
            },
        ),
        (
            _("Important dates"),
            {
                "fields": (("last_login", "date_joined"),),
                "classes": ["tab"],
            },
        ),
    )
    readonly_fields = ["last_login"]

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "bio":
            kwargs["widget"] = WysiwygWidget()
        if db_field.name == "avatar":
            kwargs["widget"] = TablerAdminImageFieldWidget()
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def get_hijack_user(self, obj):
        return obj


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.register(Site)
class SiteAdmin(ModelAdmin):
    list_display = ["domain", "name"]
    search_fields = ["domain", "name"]


@admin.register(Flag)
class FlagAdmin(BaseFlagAdmin):
    pass


@admin.register(Switch)
class SwitchAdmin(ModelAdmin, BaseSwitchAdmin):
    pass


@admin.register(Sample)
class SampleAdmin(ModelAdmin, BaseSampleAdmin):
    pass
