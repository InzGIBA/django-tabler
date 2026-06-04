"""
FSD-aware Template Loader for Minijinja.
Discovers templates following Feature-Sliced Design directory structure.
"""
import os
from pathlib import Path
from django.apps import apps


# FSD layer order (for resolution priority)
FSD_LAYERS = ['app', 'pages', 'widgets', 'features', 'entities', 'shared']


class FSDTemplateLoader:
    """
    Loads templates from filesystem following FSD structure.
    Searches through configured DIRS and app template directories.
    """

    def __init__(self, dirs, app_dirs=True):
        self.dirs = list(dirs) if dirs else []
        self.app_dirs = app_dirs
        self._template_dirs = None

    @property
    def template_dirs(self):
        """Collect all template directories."""
        if self._template_dirs is None:
            dirs = list(self.dirs)
            if self.app_dirs:
                for app_config in apps.get_app_configs():
                    template_dir = os.path.join(app_config.path, 'templates')
                    if os.path.isdir(template_dir):
                        dirs.append(template_dir)
            self._template_dirs = dirs
        return self._template_dirs

    def get_template_source(self, template_name):
        """
        Find and read a template by name.
        Returns the template source string or None if not found.
        """
        for template_dir in self.template_dirs:
            filepath = os.path.join(template_dir, template_name)
            if os.path.isfile(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    return f.read()
        return None

    def iter_templates(self):
        """
        Iterate over all templates in all directories.
        Yields (template_name, source) tuples.
        """
        seen = set()
        for template_dir in self.template_dirs:
            template_dir = Path(template_dir)
            if not template_dir.exists():
                continue
            for filepath in template_dir.rglob('*.html'):
                # Template name is relative to the template directory
                name = str(filepath.relative_to(template_dir))
                # Normalize path separators
                name = name.replace(os.sep, '/')
                if name not in seen:
                    seen.add(name)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        yield name, f.read()

    def validate_fsd_import(self, from_template, to_template):
        """
        Validate that a template import follows FSD rules.
        Lower layers cannot import from higher layers.
        """
        from_layer = self._get_layer(from_template)
        to_layer = self._get_layer(to_template)

        if from_layer is None or to_layer is None:
            return True  # Can't validate, allow

        from_idx = FSD_LAYERS.index(from_layer) if from_layer in FSD_LAYERS else -1
        to_idx = FSD_LAYERS.index(to_layer) if to_layer in FSD_LAYERS else -1

        # Higher index = lower layer. Lower layers can only import from same or lower.
        return to_idx >= from_idx

    def _get_layer(self, template_name):
        """Extract FSD layer from template path."""
        parts = template_name.split('/')
        if parts and parts[0] in FSD_LAYERS:
            return parts[0]
        return None
