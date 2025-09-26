from django import template
from django.core.paginator import Paginator

register = template.Library()


@register.simple_tag(name='paginator', takes_context=True)
def paginator(context, num_per_page=6):
    request = context['request']
    page = context['page']

    paginator = Paginator(page.articles, num_per_page) # Show 6 contacts per page.

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return page_obj
