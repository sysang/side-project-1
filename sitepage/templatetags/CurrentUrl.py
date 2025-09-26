from urllib.parse import urlparse

from django import template

from sitepage.models import SitePage

register = template.Library()


@register.simple_tag(name='current_url', takes_context=True)
def current_url(context, url):
    if not url:
        return ''

    request = context['request']
    o = urlparse(url)
    nav_item_path = o.path
    if not nav_item_path:
        return ''

    # Because our system automatically append trailing slash to url,
    # here is to make things consistent when comparing request's url with nav item
    if(nav_item_path[-1] != '/'):
        nav_item_path = nav_item_path + '/'

    return 'current' if request.path == nav_item_path else ''
