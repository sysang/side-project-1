from django import template

from sitepage.models import SitePage

register = template.Library()


@register.simple_tag(name='guide_theming_stream_tpl', takes_context=True)
def guide_theming_stream_tpl(context, template):
    page = context['page']

    return page.thematic_template("streams/" + template)
