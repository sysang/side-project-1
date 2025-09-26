import os
from pathlib import Path

from django import template
from django.utils.html import format_html

register = template.Library()


@register.simple_tag(name='bootstrap_rating_icon', takes_context=False)
def bootstrap_rating_icon(score):
    current_dir = Path(__file__).resolve().parent
    f_name = "star-fill.svg"
    f_path = os.path.join(current_dir, 'inc/bootstrap-icons/icons/' + f_name)

    try:
        f = open(f_path, 'r')
        content = f.read()
        html = ''
        for i in range(score):
            html += '<span>%s</span>' % content

        return format_html(html)

    except Exception as e:
        return format_html('<span class="not_existing_file"></span>')
