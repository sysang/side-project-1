from django import template
from django.utils.html import format_html, strip_tags

register = template.Library()


@register.simple_tag(name='conditional_class', takes_context=True)
def conditional_class(context, tested_prop: str):
    self = context.get('self', None)
    if not self:
        return ''

    value = self.get(tested_prop, None)

    return f"{tested_prop}_true" if value else f"{tested_prop}_none"
