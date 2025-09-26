from rest_framework.routers import DefaultRouter

from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.images.api.v2.views import ImagesAPIViewSet

from articles.api import ParagraphAPIViewSet
from articles.api import KeywordAPIViewSet
from articles.api import ArticleAPIViewSet
from articles.api import CategoryAPIViewSet
from articles.api import GptContentLogAPIViewSet

from sitepage.api import SitePageAPIViewSet, SitePageAPIHook

# Create the router. "wagtailapi" is the URL namespace
wagtailapi_router = WagtailAPIRouter('wagtailapi')

# wagtailapi_router.register_endpoint('paragraphs', ParagraphAPIViewSet)
# wagtailapi_router.register_endpoint('keywords', KeywordAPIViewSet)
# wagtailapi_router.register_endpoint('sitepages', SitePageAPIViewSet)
# wagtailapi_router.register_endpoint('categories', CategoryAPIViewSet)
# wagtailapi_router.register_endpoint('images', ImagesAPIViewSet)

wagtailapi_router.register_endpoint('gptcontentlog', GptContentLogAPIViewSet)

rest_router = DefaultRouter()
rest_router.include_root_view = False  # do not want root url is occupied by REAST Framework api-root

# rest_router.register(r'api/rest/articles', ArticleAPIViewSet, basename='rest-articles')
rest_router.register(r'api/rest/sitepagehook', SitePageAPIHook, basename='sitepage-hook')
