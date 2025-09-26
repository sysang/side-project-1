from wagtail.core.models import Page
from wagtail.core.fields import StreamField
from wagtail.admin.edit_handlers import FieldPanel, StreamFieldPanel

from .sitepage import page_body_definition
from .sitepage import SitePage
from .sitepage import CustomStreamBlock


class SubPage(Page):
    extra_data_types = []
    body = StreamField(CustomStreamBlock(page_body_definition + extra_data_types), null=True, blank=True)

    parent_page_types = [SitePage]

    content_panels = [
        FieldPanel('title'),
        StreamFieldPanel('body')
    ]

    def get_analytics_id(self, type='gtag_id'):
        return self.rootpage.get_analytics_id(type)

    @property
    def rootpage(self):
        return self.get_parent().specific

    def get_template(self, request):
        return self.rootpage.thematic_template('subpage.html')

    @property
    def favicon_image(self):
        return self.rootpage.favicon_image

    @property
    def thematic_palette_to_css(self):
        return self.rootpage.thematic_palette_to_css

    def thematic_template(self, template):
        return self.rootpage.thematic_template(template)
