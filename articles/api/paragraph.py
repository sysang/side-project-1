from rest_framework.response import Response

from wagtail.api.v2.filters import FieldsFilter, OrderingFilter, SearchFilter
from wagtail.api.v2.views import BaseAPIViewSet

from articles.models import Paragraph
from articles.models import Keyword


class ParagraphAPIViewSet(BaseAPIViewSet):
    filter_backends = [FieldsFilter, OrderingFilter, SearchFilter]
    body_fields = BaseAPIViewSet.body_fields + ['text']
    listing_default_fields = BaseAPIViewSet.listing_default_fields + ['id', 'text', 'keywords', 'scores']
    name = 'paragraphs'
    meta_fields = []
    model = Paragraph

    def listing_view(self, request):
        info = {
            'keyword_db_table': Keyword.objects.model._meta.db_table,
            'paragraph_db_table': Paragraph.objects.model._meta.db_table,
        }

        sql_query = """
            SELECT ap.id, ap.text, ap.keywords
            FROM (
                SELECT tmp.paragraph_id, tmp.scores
                FROM (
                    SELECT
                        ak.relevance_of_id AS paragraph_id,
                        count(ak.relevance_of_id) AS scores
                    FROM {keyword_db_table} ak
                    WHERE ak.hashed IN %s
                    GROUP BY ak.relevance_of_id) tmp) ranking
            LEFT JOIN {paragraph_db_table} ap
            ON ranking.paragraph_id = ap.id
            ORDER BY ranking.scores DESC
            LIMIT 1000;
        """ . format(**info)

        kws = request.GET.getlist('kws', default=[])
        kws = tuple(kws)

        if len(kws):
            raw_query_set = self.model.objects.raw(sql_query, [kws])
        else:
            sql_query = "SELECT * FROM {} WHERE FALSE" . format(info['paragraph_db_table'])
            raw_query_set = self.model.objects.raw(sql_query)

        serializer = self.get_serializer(raw_query_set, many=True)

        return Response(serializer.data)
