"""Populate the demo database with a realistic data set: ``python demo/manage.py seed_demo``."""

import random
from datetime import timedelta
from decimal import Decimal

from constance.models import Constance
from django.contrib.admin.models import ADDITION, CHANGE, LogEntry
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.utils import timezone
from djmoney.money import Money
from reversion import create_revision
from reversion.models import Revision
from waffle.models import Flag, Sample, Switch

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

FIRST_NAMES = [
    "Jasmine",
    "Caitlin",
    "Nathaniel",
    "Scott",
    "Adam",
    "Amy",
    "John",
    "Nancy",
    "Jennifer",
    "James",
    "Kathleen",
    "Robin",
    "Kevin",
    "James",
    "Michael",
    "Mark",
    "Anthony",
    "Marcus",
    "Sarah",
    "Brenda",
    "Robert",
    "Gabriela",
    "Jeremy",
    "Heather",
    "Brenda",
    "Nathaniel",
    "Maureen",
    "Brian",
    "Sheila",
    "Brandon",
    "Rebecca",
    "Jessica",
    "Cassandra",
    "Douglas",
    "Matthew",
    "Crystal",
    "Steve",
    "David",
    "Ben",
    "Kimberly",
    "Timothy",
    "Bryan",
    "Stephanie",
    "Coleman",
    "Emily",
    "Emma",
    "Sheila",
    "Debra",
    "Eric",
    "Alexander",
    "Connor",
    "Alice",
    "Karen",
    "Virginia",
    "Diana",
    "Michael",
    "Kenneth",
    "David",
    "Pedro",
    "Maria",
    "Peter",
    "Lucas",
    "Elena",
    "Sofia",
    "Mateo",
    "Valentina",
    "Oliver",
    "Charlotte",
    "Henry",
    "Amelia",
]
LAST_NAMES = [
    "Taylor",
    "Ortiz",
    "Cox",
    "Fernandez",
    "Schmidt",
    "Daugherty",
    "Smith",
    "Ellison",
    "Watson",
    "Mcclure",
    "Peck",
    "Davidson",
    "Malone",
    "Fleming",
    "Miller",
    "Edwards",
    "Rodriguez",
    "Coleman",
    "Schwartz",
    "Wood",
    "Wagner",
    "Shah",
    "Bundy",
    "Thomas",
    "Vaughn",
    "Franco",
    "Rivera",
    "Bernstein",
    "Sloan",
    "Parker",
    "Mueller",
    "Vasquez",
    "Daniels",
    "Lloyd",
    "Alvarez",
    "Perkins",
    "Wolfe",
    "Boward",
    "Hess",
    "Bentley",
    "Mccormick",
    "Johnson",
    "Pearson",
    "Simpson",
    "Houston",
    "Burns",
    "Quinn",
    "King",
    "Wilson",
    "Crosby",
    "Webb",
    "Watts",
    "Rojas",
    "Luna",
    "Reyes",
    "Herrera",
    "Chapman",
    "Cole",
    "Bowen",
    "Sutton",
    "Mendoza",
    "Garner",
    "Ellis",
    "Freeman",
    "Wells",
]
COUNTRIES = [
    ("Mali", "Bamako"),
    ("Jamaica", "Kingston"),
    ("Somalia", "Mogadishu"),
    ("Peru", "Lima"),
    ("Sudan", "Khartoum"),
    ("Guernsey", "St Peter Port"),
    ("Belize", "Belmopan"),
    ("Guinea", "Conakry"),
    ("French Southern Territories", "Port-aux-Francais"),
    ("Germany", "Berlin"),
    ("Saint Kitts and Nevis", "Basseterre"),
    ("South Georgia and the South Sandwich Islands", "Grytviken"),
    ("Israel", "Jerusalem"),
    ("Saint Helena", "Jamestown"),
    ("Madagascar", "Antananarivo"),
    ("Sao Tome and Principe", "Sao Tome"),
    ("Paraguay", "Asuncion"),
    ("Aruba", "Oranjestad"),
    ("Guadeloupe", "Basse-Terre"),
    ("Austria", "Vienna"),
    ("Norway", "Oslo"),
    ("Sweden", "Stockholm"),
    ("France", "Paris"),
    ("Spain", "Madrid"),
]
CATEGORIES = [
    "Reference",
    "Template",
    "Backup",
    "Flagged",
    "Review",
    "Inactive",
    "Active",
    "Archived",
    "Draft",
    "Default",
    "Custom",
    "System",
    "Public",
    "Priority",
    "Standard",
    "Seasonal",
    "Hidden",
    "Shared",
    "Private",
    "Limited",
    "Experimental",
    "Optional",
    "Published",
    "Internal",
]
TAGS = [
    "Local",
    "Visible",
    "Low priority",
    "Customer facing",
    "Approved",
    "Unencrypted",
    "Action required",
    "Informational",
    "Minor",
    "Completed",
    "Tracked",
    "Delayed",
    "Automated",
    "Queued",
    "Unassigned",
    "Permanent",
    "Long term",
    "Synced",
    "Blocked",
    "Recurring",
    "Pinned",
    "Archived",
    "Draft",
    "Beta",
    "Stable",
    "Deprecated",
    "Review",
    "Internal",
    "External",
]
PRODUCT_ADJECTIVES = [
    "Titan",
    "Bridge",
    "Ion",
    "Harbor",
    "Forge",
    "Catalyst",
    "Orion",
    "Keystone",
    "Circuit",
    "Junction",
    "Waypoint",
    "Quartz",
    "Apex",
    "Lumen",
    "Nova",
    "Vertex",
    "Pulse",
    "Signal",
    "Quantum",
    "Ember",
    "Echo",
    "Delta",
    "Nimbus",
    "Falcon",
    "Zephyr",
    "Solstice",
    "Aurora",
]
PRODUCT_NOUNS = [
    "Operator",
    "Cluster",
    "Console",
    "Studio",
    "Scheduler",
    "Router",
    "Ledger",
    "Composer",
    "Blueprint",
    "Registry",
    "Control",
    "Assistant",
    "Terminal",
    "Planner",
    "Navigator",
    "Archive",
    "Toolkit",
    "Gateway",
    "Tracker",
    "Engine",
    "Analyzer",
    "Directory",
    "Monitor",
    "Canvas",
    "Beacon",
    "Module",
    "Compass",
    "Sensor",
    "Matrix",
]
TICKET_SUBJECTS = [
    "Refund request",
    "Broken checkout",
    "Missing invoice",
    "Delivery delay",
    "Wrong size",
    "Account access",
    "Payment declined",
    "Cancel subscription",
    "Damaged package",
    "VAT question",
    "Password reset",
    "Feature request",
    "Duplicate charge",
    "Address change",
    "Preorder question",
    "Coupon not applied",
    "Integration issue",
    "Data export",
    "Trial extension",
    "Security concern",
]
# Probabilities of the generated data
INACTIVE_CATEGORY_RATE = 0.15
LABEL_RATE = 0.6
UNLINKED_TICKET_RATE = 0.3

DESCRIPTIONS = [
    "structures usage tracking while keeping records easy to scan.",
    "keeps teams aligned with a shared, searchable timeline.",
    "turns raw events into clear weekly summaries.",
    "handles approvals without losing the audit trail.",
    "syncs offline work as soon as the connection is back.",
]


class Command(BaseCommand):
    help = "Load the demo data set (users, catalogue, customers, orders, tickets)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fresh", action="store_true", help="Delete the existing data first."
        )

    def handle(self, *args, **options):
        if options["fresh"]:
            self.clear()

        if Category.objects.exists():
            self.stdout.write("Demo data is already present, use --fresh to reload it.")
            return

        rng = random.Random(42)
        now = timezone.now()
        style = self.style.SUCCESS

        users = self.create_users()
        groups = self.create_groups(users)
        categories = self.create_categories(rng)
        tags = self.create_tags(rng)
        products = self.create_products(rng, categories, tags)
        customers = self.create_customers(rng, now)
        orders = self.create_orders(rng, now, customers, products)
        self.create_tickets(rng, now, customers, orders)
        self.create_deleted_orders(orders)
        self.create_history(now, users, orders, products, customers)

        self.stdout.write(
            style(
                f"Created {len(users)} users, {len(groups)} groups, {len(categories)} categories, "
                f"{len(tags)} tags, {len(products)} products, {len(customers)} customers, "
                f"{len(orders)} orders and tickets.\n"
                "Sign in with username 'demo' and password 'demo' (superuser) or 'staff' / 'regular'."
            )
        )

    def clear(self):
        # Content first, then the users; the history of the versioned admin goes as well.
        for model in (
            Revision,
            OrderItem,
            Ticket,
            Order,
            Customer,
            UserProduct,
            Product,
            Tag,
            Category,
            Flag,
            Sample,
            Switch,
            Constance,
            Group,
            LogEntry,
            User,
        ):
            model.objects.all().delete()

        self.stdout.write("Cleared the existing data.")

    def create_users(self):
        users = [
            User.objects.create_superuser(
                "demo",
                "demo@example.com",
                "demo",
                first_name="Sample",
                last_name="Example",
            ),
            User.objects.create_user(
                "staff",
                "staff@example.com",
                "demo",
                is_staff=True,
                first_name="Staff",
                last_name="Member",
            ),
            User.objects.create_user(
                "regular",
                "regular@example.com",
                "demo",
                first_name="Regular",
                last_name="Customer",
            ),
        ]

        for user in users:
            user.bio = (
                f"{user.first_name} {user.last_name} works with the demo catalogue."
            )
            user.phone = "+1 555 0100"
            user.address = "6607 Justin Street"
            user.city = "Fishersborough"
            user.country = "AT"
            user.save()

        return users

    def create_groups(self, users):
        permissions = list(Permission.objects.filter(content_type__app_label="shop"))
        managers = Group.objects.create(name="Managers")
        managers.permissions.add(*permissions)
        support = Group.objects.create(name="Support")
        support.permissions.add(
            *[p for p in permissions if "view" in p.codename or "change" in p.codename]
        )
        users[1].groups.add(support)

        return [managers, support]

    def create_categories(self, rng):
        categories = []

        for index, name in enumerate(CATEGORIES):
            categories.append(
                Category.objects.create(
                    name=name,
                    slug=name.lower().replace(" ", "-"),
                    is_active=rng.random() > INACTIVE_CATEGORY_RATE,
                    weight=index,
                )
            )

        return categories

    def create_tags(self, rng):
        types = [
            TagType.LOCAL,
            TagType.VISIBLE,
            TagType.LOW_PRIORITY,
            TagType.CUSTOMER_FACING,
            TagType.APPROVED,
            TagType.UNENCRYPTED,
            TagType.ACTION_REQUIRED,
            TagType.INFORMATIONAL,
            TagType.TERTIARY,
            TagType.TRACKED,
            TagType.DELAYED,
            TagType.QUEUED,
        ]

        return [
            Tag.objects.create(name=name, type=types[index % len(types)], weight=index)
            for index, name in enumerate(TAGS)
        ]

    def create_products(self, rng, categories, tags):
        products = []

        for index in range(160):
            name = f"{rng.choice(PRODUCT_ADJECTIVES)} {rng.choice(PRODUCT_NOUNS)}"

            if Product.objects.filter(name=name).exists():
                name = f"{name} {index}"

            status = rng.choices(list(ProductStatus), weights=[60, 5, 7, 4, 3], k=1)[0]
            product = Product.objects.create(
                name=name,
                slug=f"{name.lower().replace(' ', '-')}-{index}",
                status=status,
                category=rng.choice(categories),
                color=f"#{rng.randint(0, 0xFFFFFF):06x}",
                price=Money(
                    Decimal(
                        rng.choice(
                            [
                                "9.99",
                                "19.99",
                                "29.50",
                                "49.00",
                                "125.00",
                                "499.99",
                                "2999.00",
                            ]
                        )
                    ),
                    "EUR",
                ),
                description=f"{name} {rng.choice(DESCRIPTIONS)}",
                labels=[
                    label
                    for label in ["Local", "Visible", "Tracked", "Synced"]
                    if rng.random() > LABEL_RATE
                ],
                released_at=timezone.localdate() - timedelta(days=rng.randint(1, 900)),
                is_active=status not in [ProductStatus.DISCONTINUED],
                weight=index,
            )
            product.tags.set(rng.sample(tags, k=rng.randint(0, 4)))
            products.append(product)

        return products

    def create_customers(self, rng, now):
        customers = []

        for index in range(220):
            first_name = rng.choice(FIRST_NAMES)
            last_name = rng.choice(LAST_NAMES)
            country, city = rng.choice(COUNTRIES)
            customers.append(
                Customer(
                    first_name=first_name,
                    last_name=last_name,
                    email=f"{first_name.lower()}.{last_name.lower()}{index}@example.com",
                    phone=f"+1-{rng.randint(200, 989)}-{rng.randint(100, 999)}-{rng.randint(1000, 9999)}",
                    address=f"{rng.randint(1, 9999)} {rng.choice(['Main', 'Oak', 'Cedar', 'Lake', 'Hill'])} Street",
                    city=city,
                    state=country,
                    zip_code=f"{rng.randint(10000, 99999)}",
                    country=country,
                    weight=index,
                )
            )

        return Customer.objects.bulk_create(customers)

    def create_orders(self, rng, now, customers, products):
        orders = []
        items = []
        created = []
        statuses = list(OrderStatus)

        for index in range(420):
            customer = rng.choice(customers)
            created_at = now - timedelta(
                days=rng.randint(0, 400), minutes=rng.randint(0, 1439)
            )
            order = Order(
                number=f"ORD-{1000 + index}",
                status=rng.choices(statuses, weights=[20, 19, 19, 19, 20], k=1)[0],
                customer=customer,
            )
            orders.append(order)
            created.append(created_at)

        # ``auto_now_add`` overwrites the value on insert, the dates are restored afterwards.
        orders = Order.objects.bulk_create(orders)

        for order, created_at in zip(orders, created):
            order.created_at = created_at

        for order in orders:
            order_total = Decimal("0")

            for product in rng.sample(products, k=rng.randint(1, 10)):
                quantity = rng.randint(1, 10)
                order_total += product.price.amount * quantity
                items.append(
                    OrderItem(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=product.price,
                        weight=len(items),
                    )
                )

            order.total = Money(order_total, "EUR")

        OrderItem.objects.bulk_create(items)
        Order.objects.bulk_update(orders, ["total", "created_at"])

        return orders

    def create_deleted_orders(self, orders):
        """Orders deleted through the versioned admin, so "Recover deleted Orders" has content."""

        victims = orders[-3:]

        with create_revision():
            for order in victims:
                order.save()

                for item in order.items.all():
                    item.save()

        with create_revision():
            for order in victims:
                order.delete()

    def create_tickets(self, rng, now, customers, orders):
        statuses = list(TicketStatus)
        tickets = []
        created = []

        for index in range(90):
            order = rng.choice(orders) if rng.random() > UNLINKED_TICKET_RATE else None
            customer = order.customer if order else rng.choice(customers)
            created.append(
                now - timedelta(days=rng.randint(0, 3000), minutes=rng.randint(0, 1439))
            )
            tickets.append(
                Ticket(
                    name=f"{rng.choice(TICKET_SUBJECTS)} #{400 + index}",
                    customer=customer,
                    order=order,
                    status=statuses[index % len(statuses)],
                    note="Follow up with the customer once the carrier confirms the delivery.",
                    weight=index,
                )
            )

        # ``auto_now_add`` overwrites the value on insert, the dates are restored afterwards.
        tickets = Ticket.objects.bulk_create(tickets)

        for ticket, created_at in zip(tickets, created):
            ticket.created_at = created_at

        Ticket.objects.bulk_update(tickets, ["created_at"])

    def create_history(self, now, users, orders, products, customers):
        """A few entries for the "Recent actions" block of the Django dashboard."""

        admin = users[0]
        entries = []

        for index, obj in enumerate(products[:10] + orders[:10] + customers[:5]):
            entries.append(
                LogEntry(
                    user=admin,
                    content_type=ContentType.objects.get_for_model(obj),
                    object_id=obj.pk,
                    object_repr=str(obj),
                    action_flag=ADDITION if index % 3 else CHANGE,
                    change_message="[]"
                    if index % 3
                    else '[{"changed": {"fields": ["Status"]}}]',
                )
            )

        LogEntry.objects.bulk_create(entries)

        for offset, entry in enumerate(entries):
            entry.action_time = now - timedelta(hours=offset * 7 + 1)

        LogEntry.objects.bulk_update(entries, ["action_time"])
