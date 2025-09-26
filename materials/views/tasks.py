from django.utils.translation import gettext as _
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse

from wagtail.admin import messages
from wagtail.admin.auth import PermissionPolicyChecker

from .. import get_document_model
from ..permissions import permission_policy
# from ..admin import url_helper

permission_checker = PermissionPolicyChecker(permission_policy)


@permission_checker.require('change')
def import_text(request, document_id):
    Material = get_document_model()
    mtl = get_object_or_404(Material, id=document_id)
    index_url = url_helper.get_action_url('index')

    if not permission_policy.user_has_permission_for_instance(request.user, 'change', mtl):
        raise PermissionDenied

    if request.method == 'POST':
        mtl.extract_keywords()
        messages.success(request, _("Imported material '{0}' .").format(mtl.title))
        return redirect(index_url)

    return TemplateResponse(request, "documents/confirm_import.html", {
        'document': mtl,
        'index_url': index_url
    })
