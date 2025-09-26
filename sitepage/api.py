from django.db import connection

from wagtail.api.v2.filters import FieldsFilter, OrderingFilter, SearchFilter
from wagtail.api.v2.views import BaseAPIViewSet

from rest_framework import viewsets
from rest_framework.response import Response
from api_key.permissions import HasAPIKey

from sitepage.models import SitePage


class SitePageAPIViewSet(BaseAPIViewSet):
    filter_backends = [FieldsFilter, OrderingFilter, SearchFilter]
    body_fields = BaseAPIViewSet.body_fields + ['title']
    listing_default_fields = BaseAPIViewSet.listing_default_fields + ['title']
    meta_fields = []
    name = 'sitepages'
    model = SitePage


class SitePageAPIHook(viewsets.ViewSet):
  permission_classes = [HasAPIKey]

  def list(self, request):
    slq_statements = "select wcs.hostname, lbk.keywords from sitepage_linkbuildingkeyword lbk\
                    left join wagtailcore_site wcs\
                    on lbk.site_id = wcs.id"
    with connection.cursor() as cursor:
      cursor.execute(slq_statements)
      result = cursor.fetchall()

    data = []
    for row in result:
      data.append({
          'domain': row[0],
          'keywords': row[1],
        })

    return Response(data)
