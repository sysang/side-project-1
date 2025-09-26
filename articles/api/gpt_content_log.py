from rest_framework.response import Response

from wagtail.api.v2.filters import FieldsFilter, OrderingFilter, SearchFilter
from wagtail.api.v2.views import BaseAPIViewSet

from articles.models import GptContentLog


class GptContentLogAPIViewSet(BaseAPIViewSet):
    filter_backends = [FieldsFilter, OrderingFilter, SearchFilter]
    body_fields = BaseAPIViewSet.body_fields + ['text', 'variables_json']
    listing_default_fields = BaseAPIViewSet.listing_default_fields + ['text', 'variables_json']
    meta_fields = []
    name = 'gptcontentlog'
    model = GptContentLog
