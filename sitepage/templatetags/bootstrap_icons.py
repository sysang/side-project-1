import os
from pathlib import Path

from django import template
from django.utils.html import format_html

register = template.Library()


@register.simple_tag(name='bootstrap_icons', takes_context=False)
def bootstrap_icons(name):
    current_dir = Path(__file__).resolve().parent
    f_name = "%s.svg" % (name)
    f_path = os.path.join(current_dir, 'inc/bootstrap-icons/icons/' + f_name)

    try:
        f = open(f_path, 'r')
        return format_html(f.read())
    except Exception as e:
        return format_html('<span class="not_existing_file"></span>')
