from django import template

from sitepage.models import SitePage

register = template.Library()

query_params = {
        'postcode' : '',
        'register': '?register=1'
    }


@register.simple_tag(name='iframe_request_action_url', takes_context=True)
def iframe_request_action_url(context, key):
    request = context['request']
    full_url = request.build_absolute_uri()
    if key not in query_params.keys():
        raise Exception("Query parameter do not comply iframe rendering policy.")

    query = query_params.get(key, '')

    return full_url + query if query else full_url


@register.simple_tag(name='is_skipped_by_iframe', takes_context=True)
def is_skipped_by_iframe(context):
    request = context['request']
    for param in query_params:
        if request.GET.get(param, None):
            return True

    return False


@register.simple_tag(name='iframe_request_param', takes_context=True)
def iframe_request_param(context, key):
    request = context['request']
    if key not in query_params.keys():
        raise Exception("Query parameter do not comply iframe rendering policy.")

    return request.GET.get(key, None)
