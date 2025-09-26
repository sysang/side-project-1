from django.utils.translation import gettext as _
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse

from wagtail.admin import messages

from articles.admin import BlogContentGeneratorAdmin
from articles.models import BlogContentGenerator


def execute_generating_content(request, generator_id):
  generator = get_object_or_404(BlogContentGenerator, id=generator_id)
  url_helper = BlogContentGeneratorAdmin().url_helper
  index_url = url_helper.get_action_url('index')

  if request.method == 'POST':
    generator.execute()
    messages.success(request, _("generator '{}' was executed, status: {}").format(generator.id, generator.status))
    return redirect(index_url)

  return TemplateResponse(request, "generator/confirm_executing.html", {
    'generator': generator,
    'index_url': index_url,
  })
