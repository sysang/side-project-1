from django import template

from sitepage.models import SitePage

register = template.Library()


@register.simple_tag(name='thematic', takes_context=True)
def thematic(context, asset_rel_path):
    page = context['page']
    parent = page.get_parent().specific
    if isinstance(parent, SitePage):
        return parent.thematic(asset_rel_path)

    return page.thematic(asset_rel_path)


@register.simple_tag(name='thematic_style', takes_context=True)
def thematic_style(context, asset_rel_path):
    page = context['page']
    parent = page.get_parent().specific
    if isinstance(parent, SitePage):
        f_path = parent.thematic(asset_rel_path)

    f_name = page.thematic(asset_rel_path)

    current_dir = Path(__file__).resolve().parent
    f_name = "%s.svg" % (name)
    f_path = os.path.join(current_dir, 'inc/bootstrap-icons/icons/' + f_name)

    try:
        f = open(f_path, 'r')
        return format_html(f.read())
    except Exception as e:
        return format_html('<span class="not_existing_file"></span>')
