from wagtail.core.permission_policies.collections import CollectionOwnershipPermissionPolicy

from .models import Material
from . import get_document_model

permission_policy = CollectionOwnershipPermissionPolicy(
    get_document_model(),
    auth_model=Material,
    owner_field_name='uploaded_by_user'
)
