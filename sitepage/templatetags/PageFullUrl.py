from django import template

from sitepage.models import SitePage

register = template.Library()


@register.simple_tag(name='page_full_url', takes_context=True)
def page_full_url(context):
    page = context['page']

    return page.get_url()
