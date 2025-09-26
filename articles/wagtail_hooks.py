from django.urls import include, path
from django.conf.urls import url

from wagtail.core import hooks

from . import admin_urls
from articles.views.prompt_template_viewset import PromptTemplateChooserViewSet
from articles.api import generate


# This is to intergrate django admin module
# For integratiing wagtail model admin module check admin.py
@hooks.register('register_admin_urls')
def register_admin_urls():
    return [
        path('articles/', include(admin_urls, namespace='articles')),
    ]

@hooks.register('register_admin_viewset')
def register_prompt_template_viewset():
    return PromptTemplateChooserViewSet('prompt_chooser', url_prefix='prompt-chooser')

@hooks.register("register_admin_urls")
def api_generate():
    """Register a new admin url."""
    return [url("api/askgpt", generate.use_gpt, name="api_generate")]

@hooks.register("register_admin_urls")
def apply_generated_content_log():
    """Register a new admin url."""
    return [url("api/apply-generated-content-log",
                generate.apply_generated_content_log,
                name="apply_generated_content_log",
                )]
