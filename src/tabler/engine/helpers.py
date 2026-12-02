"""
Context helpers for Minijinja templates.
Since minijinja-py doesn't support custom Python filters,
all helpers are passed as callable functions in the template context.
"""

from django.contrib.staticfiles.storage import staticfiles_storage
from django.middleware.csrf import get_token
from django.urls import NoReverseMatch, reverse
from django.utils.translation import gettext as _


def get_default_context(request=None):
    """
    Build the default context with helper functions for minijinja templates.
    These replace Django template tags/filters.
    """
    context = {
        # URL helpers
        "url": _url_helper,
        "static": _static_helper,
        # i18n
        "trans": _,
        "gettext": _,
        # Utilities
        "range": range,
        "len": len,
        "str": str,
        "int": int,
        "isinstance": isinstance,
    }

    if request is not None:
        user = getattr(request, "user", None)
        context.update(
            {
                "request": request,
                "user": user,
                "csrf_token": get_token(request),
                "csrf_input": f'<input type="hidden" name="csrfmiddlewaretoken" value="{get_token(request)}">',
                "is_authenticated": getattr(user, "is_authenticated", False),
                "messages": _get_messages(request),
            }
        )

        # Pre-compute user display values for template safety
        if user and getattr(user, "is_authenticated", False):
            try:
                full_name = user.get_full_name()
            except (AttributeError, TypeError):
                full_name = ""
            try:
                short_name = user.get_short_name()
            except (AttributeError, TypeError):
                short_name = ""
            username = getattr(user, "username", "")
            email = getattr(user, "email", "")

            display_name = full_name or username or "User"
            initials_source = short_name or full_name or username or "?"
            initials = initials_source[:2].upper()

            context.update(
                {
                    "user_initials": initials,
                    "user_display_name": display_name,
                    "user_email": email,
                }
            )
        else:
            context.update(
                {
                    "user_initials": "",
                    "user_display_name": "",
                    "user_email": "",
                }
            )

    return context


def _url_helper(view_name, *args, **kwargs):
    """Reverse URL by view name. Equivalent to {% url %} tag."""
    try:
        return reverse(view_name, args=args, kwargs=kwargs)
    except NoReverseMatch:
        return ""


def _static_helper(path):
    """Get static file URL. Equivalent to {% static %} tag."""
    try:
        return staticfiles_storage.url(path)
    except Exception:
        return f"/static/{path}"


def _get_messages(request):
    """Get Django messages for the request.

    Returns the messages storage object directly instead of consuming it
    with list(). This prevents consuming messages that need to be available
    for Django's template context processors during rendering.
    """
    try:
        from django.contrib.messages import get_messages

        return get_messages(request)
    except Exception:
        return []
