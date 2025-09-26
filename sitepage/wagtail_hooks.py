from django.templatetags.static import static
from django.utils.html import format_html

from wagtail.core import hooks

@hooks.register('insert_editor_css')
def editor_css():
    return format_html(
        '<link rel="stylesheet" href="{}">',
        static('sitepage/css/custom.css')
    )

@hooks.register('insert_editor_css')
def bootstrap_css():
    return format_html(
        '<link rel="stylesheet" href="{}">',
        static('sitepage/css/bootstrap.min.css')
    )

@hooks.register('insert_editor_css')
def vue_final_modal_css():
    return format_html(
        '<link rel="stylesheet" href="{}">',
        static('sitepage/css/vue-final-modal.css')
    )
