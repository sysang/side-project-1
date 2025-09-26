from rest_framework.response import Response

from wagtail.api.v2.filters import FieldsFilter, OrderingFilter, SearchFilter
from wagtail.api.v2.views import BaseAPIViewSet

from articles.models import Keyword


class KeywordAPIViewSet(BaseAPIViewSet):
    filter_backends = [FieldsFilter, OrderingFilter, SearchFilter]
    body_fields = BaseAPIViewSet.body_fields + ['text', 'hashed']
    listing_default_fields = BaseAPIViewSet.listing_default_fields + ['text', 'hashed']
    meta_fields = []
    name = 'keywords'
    model = Keyword

    def listing_view(self, request):
        queryset = self.model.objects.distinct('hashed')
        serializer = self.get_serializer(queryset, many=True)

        return Response(serializer.data)
