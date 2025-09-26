from django import template
from django.template import Context

register = template.Library()


@register.simple_tag(name='amp_analytics', takes_context=True)
def amp_analytics(context):
    page = context['page']

    gtag_id = page.get_analytics_id()
    if not gtag_id:
        return ''

    t = context.template.engine.get_template('sitepage/inc/amp_analytics_tag_tpl.html')
    c = Context({'gtag_id': page.get_analytics_id()}, autoescape=context.autoescape)

    return t.render(c)
