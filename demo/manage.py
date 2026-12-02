#!/usr/bin/env python
"""Management entry point of the django-tabler demo project.

The demo always runs against the library sources in ``../src`` so that template
and stylesheet changes are picked up without reinstalling the package.
"""

import os
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent


def main():
    sys.path.insert(0, str(DEMO_DIR))
    sys.path.insert(0, str(DEMO_DIR.parent / "src"))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
