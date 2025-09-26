from urllib.parse import urlparse

from django import template

register = template.Library()


@register.simple_tag(name='first_list_item', takes_context=False)
def first_list_item(list):
    return list[0]

@register.simple_tag(name='assign_variable', takes_context=False)
def first_list_item(value):
    return value
