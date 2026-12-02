"""Models of the demo shop: a small commerce / CRM domain exercising every admin feature."""

from decimal import Decimal

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from djmoney.models.fields import MoneyField
from djmoney.money import Money

from tabler.models.fields import JSONSchemaField


class ProductStatus(models.TextChoices):
    ACTIVE = "active", _("Active")
    INACTIVE = "inactive", _("Inactive")
    OUT_OF_STOCK = "out_of_stock", _("Out of stock")
    DISCONTINUED = "discontinued", _("Discontinued")
    PREORDER = "preorder", _("Preorder")


class OrderStatus(models.TextChoices):
    PENDING = "pending", _("Pending")
    PROCESSING = "processing", _("Processing")
    SHIPPED = "shipped", _("Shipped")
    DELIVERED = "delivered", _("Delivered")
    CANCELLED = "cancelled", _("Cancelled")


class TicketStatus(models.TextChoices):
    OPEN = "open", _("Open")
    PENDING = "pending", _("Pending")
    ON_HOLD = "on_hold", _("On hold")
    CLOSED = "closed", _("Closed")
    RESOLVED = "resolved", _("Resolved")
    CANCELLED = "cancelled", _("Cancelled")


class TagType(models.TextChoices):
    LOCAL = "local", _("Local")
    VISIBLE = "visible", _("Visible")
    LOW_PRIORITY = "low_priority", _("Low priority")
    CUSTOMER_FACING = "customer_facing", _("Customer facing")
    APPROVED = "approved", _("Approved")
    UNENCRYPTED = "unencrypted", _("Unencrypted")
    ACTION_REQUIRED = "action_required", _("Action required")
    INFORMATIONAL = "informational", _("Informational")
    TERTIARY = "tertiary", _("Minor")
    TRACKED = "tracked", _("Tracked")
    QUEUED = "queued", _("Queued")
    DELAYED = "delayed", _("Delayed")
    SYNCED = "synced", _("Synced")
    BLOCKED = "blocked", _("Blocked")
    UNASSIGNED = "unassigned", _("Unassigned")
    PERMANENT = "permanent", _("Permanent")


class Country(models.TextChoices):
    """A subset of countries, enough for the demo data."""

    AUSTRIA = "AT", _("Austria")
    BELGIUM = "BE", _("Belgium")
    BRAZIL = "BR", _("Brazil")
    CANADA = "CA", _("Canada")
    DENMARK = "DK", _("Denmark")
    FRANCE = "FR", _("France")
    GERMANY = "DE", _("Germany")
    ITALY = "IT", _("Italy")
    JAPAN = "JP", _("Japan")
    NETHERLANDS = "NL", _("Netherlands")
    NORWAY = "NO", _("Norway")
    POLAND = "PL", _("Poland")
    PORTUGAL = "PT", _("Portugal")
    SPAIN = "ES", _("Spain")
    SWEDEN = "SE", _("Sweden")
    SWITZERLAND = "CH", _("Switzerland")
    UNITED_KINGDOM = "GB", _("United Kingdom")
    UNITED_STATES = "US", _("United States")


class User(AbstractUser):
    """Custom user shown with the Unfold-flavoured user admin: tabs, WYSIWYG and a paginated inline."""

    avatar = models.ImageField(_("Avatar"), upload_to="avatars/", blank=True, null=True)
    phone = models.CharField(_("Phone"), max_length=32, blank=True)
    address = models.CharField(_("Address"), max_length=255, blank=True)
    city = models.CharField(_("City"), max_length=255, blank=True)
    country = models.CharField(_("Country"), max_length=2, choices=Country, blank=True)
    bio = models.TextField(_("Biography"), blank=True)


class UserProduct(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(_("Name"), max_length=255)
    price = MoneyField(
        _("Price"),
        max_digits=12,
        decimal_places=2,
        default_currency="EUR",
        default=Decimal("0"),
    )

    class Meta:
        verbose_name = _("product")
        verbose_name_plural = _("products")

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(_("Name"), max_length=255, unique=True)
    slug = models.SlugField(_("Slug"), max_length=255, unique=True)
    is_active = models.BooleanField(_("Active"), default=True)
    weight = models.PositiveIntegerField(_("weight"), default=0, db_index=True)

    class Meta:
        ordering = ["weight", "name"]
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(_("Name"), max_length=255, unique=True)
    type = models.CharField(
        _("Type"), max_length=32, choices=TagType, default=TagType.LOCAL
    )
    weight = models.PositiveIntegerField(_("weight"), default=0, db_index=True)

    class Meta:
        ordering = ["weight", "name"]
        verbose_name = _("Tag")
        verbose_name_plural = _("Tags")

    def __str__(self):
        return self.name


class Product(models.Model):
    slug = models.SlugField(_("Slug"), max_length=255, unique=True)
    name = models.CharField(_("Name"), max_length=255)
    status = models.CharField(
        _("Status"),
        max_length=32,
        choices=ProductStatus,
        default=ProductStatus.ACTIVE,
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name=_("Category"),
    )
    color = models.CharField(_("Color"), max_length=7, default="#206bc4")
    price = MoneyField(
        _("Price"),
        max_digits=12,
        decimal_places=2,
        default_currency="EUR",
        default=Decimal("0"),
    )
    image = models.ImageField(_("Image"), upload_to="products/", blank=True, null=True)
    instructions = models.FileField(
        _("Instructions"), upload_to="documents/", blank=True, null=True
    )
    description = models.TextField(_("Description"), blank=True)
    tags = models.ManyToManyField(
        "Tag", blank=True, related_name="products", verbose_name=_("Tags")
    )
    labels = models.JSONField(_("Labels"), blank=True, default=list)
    metadata = JSONSchemaField(
        _("Metadata"),
        blank=True,
        null=True,
        schema={
            "type": "object",
            "title": gettext("Metadata"),
            "additionalProperties": False,
            "properties": {
                "sku": {"title": gettext("SKU"), "type": "string"},
                "stock": {"title": gettext("Stock"), "type": "number"},
                "rating": {"title": gettext("Rating"), "type": "number"},
                "featured": {"title": gettext("Featured"), "type": "boolean"},
            },
        },
    )
    restock_note = models.CharField(_("Restock note"), max_length=255, blank=True)
    released_at = models.DateField(_("Released at"), blank=True, null=True)
    discontinued_at = models.DateTimeField(_("Discontinued at"), blank=True, null=True)
    is_active = models.BooleanField(_("Active"), default=True)
    weight = models.PositiveIntegerField(_("weight"), default=0, db_index=True)

    class Meta:
        ordering = ["weight", "-pk"]
        verbose_name = _("Product")
        verbose_name_plural = _("Products")

    def __str__(self):
        return self.name


class Customer(models.Model):
    first_name = models.CharField(_("First name"), max_length=255)
    last_name = models.CharField(_("Last name"), max_length=255)
    email = models.EmailField(_("Email"), unique=True)
    phone = models.CharField(_("Phone"), max_length=32, blank=True)
    address = models.CharField(_("Address"), max_length=255, blank=True)
    city = models.CharField(_("City"), max_length=255, blank=True)
    state = models.CharField(_("State"), max_length=255, blank=True)
    zip_code = models.CharField(_("Zip code"), max_length=16, blank=True)
    country = models.CharField(_("Country"), max_length=64, blank=True)
    weight = models.PositiveIntegerField(_("weight"), default=0, db_index=True)

    class Meta:
        ordering = ["weight", "first_name", "last_name"]
        verbose_name = _("Customer")
        verbose_name_plural = _("Customers")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Order(models.Model):
    number = models.CharField(_("Number"), max_length=16, unique=True)
    status = models.CharField(
        _("Status"),
        max_length=32,
        choices=OrderStatus,
        default=OrderStatus.PENDING,
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name=_("Customer"),
    )
    total = MoneyField(
        _("Total price"),
        max_digits=12,
        decimal_places=2,
        default_currency="EUR",
        default=Decimal("0"),
    )
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)

    def recalculate_total(self) -> None:
        """Keep the order total in sync with its items (single currency in the demo)."""

        total = sum(
            (item.price.amount * item.quantity for item in self.items.all()),
            Decimal("0"),
        )
        self.total = Money(total, "EUR")
        self.save(update_fields=["total"])

    class Meta:
        ordering = ["-pk"]
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")

    def __str__(self):
        return self.number


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name=_("Order")
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name=_("Product"),
    )
    quantity = models.PositiveSmallIntegerField(_("Quantity"), default=1)
    price = MoneyField(
        _("Price"),
        max_digits=12,
        decimal_places=2,
        default_currency="EUR",
        default=Decimal("0"),
    )
    file = models.FileField(_("File"), upload_to="orders/", blank=True, null=True)
    weight = models.PositiveIntegerField(_("weight"), default=0, db_index=True)

    class Meta:
        ordering = ["weight", "pk"]
        verbose_name = _("Order item")
        verbose_name_plural = _("Order items")

    def __str__(self):
        return f"{self.product} x{self.quantity}"


class Ticket(models.Model):
    name = models.CharField(_("Name"), max_length=255)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="tickets",
        verbose_name=_("Customer"),
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        related_name="tickets",
        blank=True,
        null=True,
        verbose_name=_("Order"),
    )
    status = models.CharField(
        _("Status"),
        max_length=32,
        choices=TicketStatus,
        default=TicketStatus.OPEN,
    )
    note = models.TextField(_("Note"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    weight = models.PositiveIntegerField(_("weight"), default=0, db_index=True)

    class Meta:
        ordering = ["weight", "-pk"]
        verbose_name = _("Ticket")
        verbose_name_plural = _("Tickets")

    def __str__(self):
        return self.name
