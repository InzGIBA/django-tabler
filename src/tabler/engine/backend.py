"""
Minijinja Template Backend for Django.
"""
from django.template.backends.base import BaseEngine
from django.template import TemplateDoesNotExist
from minijinja import Environment
from .loader import FSDTemplateLoader
from .helpers import get_default_context


class MinijinjaBackend(BaseEngine):
    """
    Django template backend using minijinja for rendering.
    """
    app_dirname = 'templates'
    
    def __init__(self, params):
        params = params.copy()
        options = params.pop('OPTIONS', {})
        super().__init__(params)
        
        self.env = Environment()
        self.loader = FSDTemplateLoader(self.template_dirs, self.app_dirs)
        
        env_options = options.get('environment', {})
        self._auto_reload = env_options.get('auto_reload', False)
        
        # Track which templates are loaded
        self._loaded_templates = set()
        
        # Load all templates into environment
        self._load_templates()
    
    def _load_templates(self):
        """Load all discovered templates into the minijinja Environment."""
        for name, source in self.loader.iter_templates():
            self.env.add_template(name, source)
            self._loaded_templates.add(name)
    
    def from_string(self, template_code):
        """Create a template from a string."""
        return MinijinjaStringTemplate(template_code, self)
    
    def get_template(self, template_name):
        """Retrieve a template by name."""
        if self._auto_reload:
            # In dev mode, reload template from disk
            source = self.loader.get_template_source(template_name)
            if source is not None:
                self.env.add_template(template_name, source)
                self._loaded_templates.add(template_name)
        
        if template_name not in self._loaded_templates:
            # Try to load it on demand
            source = self.loader.get_template_source(template_name)
            if source is None:
                raise TemplateDoesNotExist(template_name)
            self.env.add_template(template_name, source)
            self._loaded_templates.add(template_name)
        
        return MinijinjaTemplate(template_name, self)


class MinijinjaTemplate:
    """Wrapper that uses env.render_template() since minijinja doesn't expose template objects."""
    
    def __init__(self, name, backend):
        self.name = name
        self.backend = backend
    
    def render(self, context=None, request=None):
        """Render the template with given context and request."""
        if context is None:
            context = {}
        
        # Merge default context (helpers) with provided context
        render_context = get_default_context(request)
        render_context.update(context)
        
        return self.backend.env.render_template(self.name, **render_context)


class MinijinjaStringTemplate:
    """Template created from a string source."""
    
    def __init__(self, source, backend):
        self.source = source
        self.backend = backend
    
    def render(self, context=None, request=None):
        """Render the string template."""
        if context is None:
            context = {}
        
        render_context = get_default_context(request)
        render_context.update(context)
        
        return self.backend.env.render_str(self.source, **render_context)
