<p align="center">
    <a href="https://tabler.io">
        <img width="100" alt="Tabler" src="https://github.com/user-attachments/assets/32d2c3a3-8882-4ee7-9183-1059f7f006cc" />
    </a>
    <h1 align="center">django-tabler - Modern Django admin based on the Tabler design system</h1>
</p>

<p align="center">
    A Django admin theme built on <a href="https://tabler.io">Tabler</a> (Bootstrap 5) for building dashboards, internal tools, and business applications
</p>

<p align="center">
    <a href="https://github.com/tabler/tabler">Tabler</a> ·
    <a href="https://tabler.io/admin-template">Live demo of the design</a> ·
    <a href="https://pypi.org/project/django-tabler/">PyPI</a>
</p>

<p align="center">
    <a href="https://pypi.org/project/django-tabler/">
        <img src="https://img.shields.io/pypi/v/django-tabler.svg?style=for-the-badge" alt="PyPI - Version" />
    </a>
    <a href="https://pypi.org/project/django-tabler/">
        <img src="https://img.shields.io/pypi/dm/django-tabler?style=for-the-badge" alt="Monthly downloads" />
    </a>
</p>

## Quickstart

**Install the package**

```sh
pip install django-tabler
```

**Add Tabler to INSTALLED_APPS**

```python
INSTALLED_APPS = [
    "tabler",  # First in the list
    # ...
]
```

**Use Tabler's ModelAdmin**

```python
from django.contrib import admin
from tabler.admin import ModelAdmin


@admin.register(MyModel)
class MyModelAdmin(ModelAdmin):
    pass
```

Tabler works alongside the default Django admin and requires no migration of existing models or workflows.

## Why django-tabler?

- **Tabler design** - Every page follows the Tabler admin template: vertical dark sidebar, header, page header with breadcrumbs and actions, cards, tables, badges, statuses, alerts and modals.
- **Django native** - Built on `django.contrib.admin`, preserving familiar models, permissions, and conventions.
- **Incremental adoption** - Introduce Tabler gradually without rebuilding your existing admin.
- **Built for real applications** - Designed for dashboards, internal tools, backoffice systems, and workflows.
- **No frontend toolchain** - The compiled Tabler CSS/JS ship with the package; Node.js is only needed to upgrade the assets.

## Features

- **Tabler interface** - Responsive design based on Tabler 1.8 / Bootstrap 5 with light, dark and system themes, full color, border radius and layout customization.
- **Sidebar** - Dark vertical navbar with collapsible groups, nested menus, badges, icon rail mode, resizable width and an "All applications" offcanvas.
- **Header and command palette** - Global search (`Ctrl/⌘ + K`) over apps, models and custom data with history and favorites.
- **Dashboards and components** - Build custom dashboards and admin pages using reusable cards, charts, buttons, tables and other UI components.
- **Advanced filtering** - Dropdown, autocomplete, text, numeric, date range, checkbox, radio, and facet filters in a floating sheet or an inline panel.
- **Flexible actions** - Add global, row-level, detail, submit, dropdown and dialog actions with custom permissions, styles, and flexible placement options across the admin.
- **Navigation and tabs** - Customize the sidebar and organize models, fieldsets, and inlines using flexible tab navigation and layout options for complex interfaces.
- **Enhanced forms and inlines** - Conditional fields, sortable and paginated inlines, stacked, tabular and nested inlines, WYSIWYG editing, ArrayField widgets, and django-crispy-forms support.
- **Third-party integrations** - Built-in support for popular Django packages including django-import-export, django-guardian, django-simple-history, django-constance, and more.
- **Icons** - Inline Tabler Icons for the interface (`{% tabler_icon "name" %}`); icons configured from Python keep using Material Symbols and also accept `tabler:<name>`.

## Theming

Themes follow Tabler: light and dark palettes are switched with the `data-bs-theme` attribute on `<html>`, every color comes from Tabler's `--tblr-*` CSS variables.

```python
TABLER = {
    "THEME": None,  # None: user picks light / dark / system, "light" or "dark": locked
    "BORDER_RADIUS": "0.5rem",  # optional, scales every Tabler radius
    "COLORS": {  # optional, replaces the Tabler palette when present
        "primary": {"500": "#6366f1", "600": "#4f46e5"},
    },
}
```

Without `COLORS` the default Tabler palette is used. Extra stylesheets and scripts can be added with `"STYLES": [...]` and `"SCRIPTS": [...]`.

Color classes passed to components and decorators (`Progress(progress_class=…)`, `Tracker` items, `CohortChart` columns, `label_class`, `badge_class` …) are Tabler classes, for example `bg-green`, `bg-green-lt text-green` or `text-danger`.

## Third-party package support

- [django-celery-beat](https://github.com/celery/django-celery-beat)
- [django-constance](https://github.com/jazzband/django-constance)
- [django-guardian](https://github.com/django-guardian/django-guardian)
- [django-hijack](https://github.com/django-hijack/django-hijack)
- [django-import-export](https://github.com/django-import-export/django-import-export)
- [django-json-widget](https://github.com/jmrivas86/django-json-widget)
- [django-location-field](https://github.com/caioariede/django-location-field)
- [django-money](https://github.com/django-money/django-money)
- [django-reversion](https://github.com/etianen/django-reversion)
- [django-reversion-compare](https://codeberg.org/jedie/django-reversion-compare)
- [django-simple-history](https://github.com/jazzband/django-simple-history)
- [django-waffle](https://github.com/django-waffle/django-waffle)
- [djangoql](https://github.com/ivelum/djangoql)

## Design and assets

Prebuilt assets live in `src/tabler/static/tabler/`: `tabler.min.css`, `tabler.rtl.min.css` and `tabler.min.js` from `@tabler/core`, and `css/styles.css`, the project stylesheet compiled from `src/tabler/styles.css` (plain CSS on top of Tabler variables). The inline Tabler Icons are stored in `src/tabler/icons.py`.

```sh
npm install                                   # @tabler/core and @tabler/icons, versions pinned in package.json
npm run assets:copy                           # copy the Tabler distribution files into the package
npm run styles:build                          # compile src/tabler/styles.css -> static/tabler/css/styles.css
python scripts/generate_icons.py icon-name …  # regenerate src/tabler/icons.py
```

## Credits

- [Tabler](https://github.com/tabler/tabler) - Licensed under the [MIT License](https://github.com/tabler/tabler/blob/master/LICENSE).
- [Tabler Icons](https://github.com/tabler/icons) - Licensed under the [MIT License](https://github.com/tabler/tabler-icons/blob/main/LICENSE).
- [Bootstrap](https://github.com/twbs/bootstrap) - Licensed under the [MIT License](https://github.com/twbs/bootstrap/blob/main/LICENSE).
- [Material Symbols](https://github.com/google/material-design-icons) - Licensed under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
- [Chart.js](https://github.com/chartjs/Chart.js) - Licensed under the [MIT License](https://opensource.org/licenses/MIT).
- [Alpine.js](https://github.com/alpinejs/alpine) - Licensed under the [MIT License](https://opensource.org/licenses/MIT).
- [HTMX](https://htmx.org/) - Licensed under the [BSD 2-Clause License](https://opensource.org/licenses/BSD-2-Clause).
- [Trix](https://github.com/basecamp/trix) - Licensed under the [MIT License](https://opensource.org/licenses/MIT).
- [Jedison](https://github.com/germanbisurgi/jedison) - Licensed under the [MIT License](https://opensource.org/licenses/MIT).
