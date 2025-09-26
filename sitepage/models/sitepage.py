import os
import json
import uuid

from django.db import models
from django.db import transaction
from django.http import Http404
from django.utils.translation import gettext_lazy as _
from django.core.serializers.json import DjangoJSONEncoder
from django.conf import settings

from wagtail.core.models import Page
from wagtail.core.fields import StreamField
from wagtail.core.blocks import StreamBlock
from wagtail.core.blocks import StreamValue
from wagtail.core.blocks.list_block import ListValue
from wagtail.core.blocks.struct_block import StructValue
from wagtail.core.url_routing import RouteResult
from wagtail.admin.edit_handlers import FieldPanel, StreamFieldPanel
from wagtail.images.edit_handlers import ImageChooserPanel
from wagtail.core.rich_text import RichText

from django_json_widget.widgets import JSONEditorWidget

from .blocks import (
        HeaderWithLogoAndNav,
        FooterWithTwoColumns,
        FooterWithThreeColumns,
        IntroductoryPanelWithLinkButton,
        FeatureListWithIcons,
        FeaturePanelWithIconsAndLinkButton,
        MediumContentWithLinkButton,
        MediumContentWithAsideImagesAndLinkButton,
        MediumContentWithPhotoCarouselTriggerButton,
        YoutubeContent,
        SitePageArticlesOverview,
        QaAWithLinkButton,
        BackgroundImageLayer,
        IntroductoryPanelWithInputField,
        IntroductoryPanelForLogoLinkButtonTextAnimation,
        CustomerReviewsPanelTextAnimation,
        IntroductoryPanelWithLinkButtonImageAnimation,
        WebsiteFeaturesPanel,
        AnimatedPoster,
        IntroductoryPanelWithTriggerButton,
        IframeContentPopup,
        PhotoPorfolioCarousel,
        IntroductoryPanelWithLinkButtonStyle3,
        LandmarkRecordsBar,
        IframeContent,
        MediumGptContent,
    )

from ..apps import APP_NAME

from articles.models import Article
from articles.models import CreatedWork
from articles.models import ImageSemanticLink
from articles.models import DitaTopic
from articles.models import CustomImage
from articles.models import CreatedWorkConfiguration
from articles.models import GptContentLog

from .blocks import DEFAULT_COLOR_PALETTE
from .blocks import IMAGE_FIELD_CFG
from .streamfield_templates import (
    generate_header_templates,
    generate_footer_w_two_cols_template,
    generate_footer_w_three_cols_templates,
    generate_body_templates,
    THEME3_COLOR_PALETTE,
)
from .created_work import SitePageCreatedWork
from sitepage import validate_autocontent_keywords


if os.environ.get('APP_TYPE', None) == 'admin':
    from articles.services.composing import create_content, pick_photo
    from keywords_extraction import Algorithms

THEME_CHOICES = [
        # ('DEFAULT', 'Default'),
        ('theme1', 'Theme 1'),
        ('theme2', 'Theme 2'),
        ('theme3', 'Theme 3'),
    ]

page_body_definition = [
        ('background_image_layer', BackgroundImageLayer()),
        ('intro_panel_w_link_btn', IntroductoryPanelWithLinkButton()),
        ('intro_panel_w_trigger_btn', IntroductoryPanelWithTriggerButton()),
        ('intro_panel_w_link_btn_style3', IntroductoryPanelWithLinkButtonStyle3()),
        ('intro_panel_w_input_field', IntroductoryPanelWithInputField()),
        ('intro_panel_4_logo_link_btn_txt_animation', IntroductoryPanelForLogoLinkButtonTextAnimation()),
        ('intro_panel_w_lbtn_image_animation', IntroductoryPanelWithLinkButtonImageAnimation()),
        ('landmark_record_bar', LandmarkRecordsBar()),
        ('feature_list_w_icons', FeatureListWithIcons()),
        ('feature_panel_w_icons_and_link_btn', FeaturePanelWithIconsAndLinkButton()),
        ('website_features_panel', WebsiteFeaturesPanel()),
        ('medium_content_w_link_btn', MediumContentWithLinkButton()),
        ('medium_content_w_aside_images_and_link_btn', MediumContentWithAsideImagesAndLinkButton()),
        ('medium_content_w_photo_carousel_a_trigger_btn', MediumContentWithPhotoCarouselTriggerButton()),
        ('medium_gpt_content', MediumGptContent()),
        ('youtube_content', YoutubeContent()),
        ('sitepage_articles_overview', SitePageArticlesOverview()),
        ('photo_porfolio_carousel', PhotoPorfolioCarousel()),
        ('customer_review_panel_txt_animation', CustomerReviewsPanelTextAnimation()),
        ('qaa_with_link_btn', QaAWithLinkButton()),
        ('iframe_content_popup', IframeContentPopup()),
        ('iframe_content', IframeContent()),
    ]

ADVANCED_TEMPLATES = {
        'blog': 'blog.html',
        }

LANGUAGE = settings.NLP_LANGUAGE

class ConfiguredJSONEditorWidget(JSONEditorWidget):
  def __init__(self, attrs=None, mode='form', options=None, width=None, height=None):
    options = {
        'modes': ['form', 'code'],
        'mode': mode,
        'search': False,
    }

    super(ConfiguredJSONEditorWidget, self).__init__(attrs=attrs, options=options)


class CustomStreamBlock(StreamBlock):

  class Meta:
    block_counts = {'iframe_content_popup': {'max_num': 3}}


class CustomStreamField(StreamField):

  def pre_save(self, model_instance, add):
    if add is True:
      if not model_instance.header:
        STREAMFIELD_HEADER_TEMPLATE = generate_header_templates()
        model_instance.header = json.dumps(STREAMFIELD_HEADER_TEMPLATE, cls=DjangoJSONEncoder)

      if not model_instance.footer and model_instance.theme != THEME_CHOICES[2][0]:
        STREAMFIELD_FOOTER_TEMPLATE = generate_footer_w_two_cols_template()
        model_instance.footer = json.dumps(STREAMFIELD_FOOTER_TEMPLATE, cls=DjangoJSONEncoder)

      if not model_instance.footer and model_instance.theme == THEME_CHOICES[2][0]:
        STREAMFIELD_FOOTER_TEMPLATE = generate_footer_w_three_cols_templates()
        model_instance.footer = json.dumps(STREAMFIELD_FOOTER_TEMPLATE, cls=DjangoJSONEncoder)

      if not model_instance.body and model_instance.theme == THEME_CHOICES[0][0]:
        STREAMFIELD_THEME1_BODY_TEMPLATE, _, _ = generate_body_templates()
        model_instance.body = json.dumps(STREAMFIELD_THEME1_BODY_TEMPLATE, cls=DjangoJSONEncoder)

      if not model_instance.body and model_instance.theme == THEME_CHOICES[1][0]:
        _, STREAMFIELD_THEME2_BODY_TEMPLATE, _ = generate_body_templates()
        model_instance.body = json.dumps(STREAMFIELD_THEME2_BODY_TEMPLATE, cls=DjangoJSONEncoder)

      if not model_instance.body and model_instance.theme == THEME_CHOICES[2][0]:
        _, _, STREAMFIELD_THEME3_BODY_TEMPLATE = generate_body_templates()
        model_instance.body = json.dumps(STREAMFIELD_THEME3_BODY_TEMPLATE, cls=DjangoJSONEncoder)
        model_instance.thematic_palette = THEME3_COLOR_PALETTE

    return super().pre_save(model_instance, add)


class SitePage(Page):
    content_keywords = models.CharField(
          max_length=255,
          null=True,
          blank=True,
          verbose_name=_('content keywords'),
          validators=[validate_autocontent_keywords],
        )
    content_themewords = models.CharField(
          max_length=255,
          null=True,
          blank=True,
          verbose_name=_('content themewords'),
          validators=[validate_autocontent_keywords],
        )

    theme = models.CharField(
        max_length=32,
        choices=THEME_CHOICES,
        default=THEME_CHOICES[0][0],
        verbose_name=_('theme'),
        )

    thematic_palette = models.JSONField(
            null=True,
            blank=True,
            default=DEFAULT_COLOR_PALETTE,
            verbose_name=_('thematic palette'),
            help_text="IMPORTANT! Properties: primarycolor, textregularcolor, textbrightcolor, textbrightcolor,\
                regularbackground, highlightbackground, graybackground, verylightlinecolor are mandatory for proper theming functionality."
        )

    favicon_image = models.ForeignKey(
        'wagtailimages.Image',
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name='+'
    )

    gtag_id = models.CharField(
        max_length=32,
        null=True,
        blank=True,
        verbose_name=_('Google Analytic Tracking Id'),
        )

    header = CustomStreamField([('header_w_logo_and_nav', HeaderWithLogoAndNav())], null=True, blank=True)
    footer = CustomStreamField(
        [
          ('footer_w_two_cols', FooterWithTwoColumns()),
          ('footer_w_three_cols', FooterWithThreeColumns()),
        ],
        null=True, blank=True)
    blog = StreamField([('blog_poster', AnimatedPoster())], null=True, blank=True)
    body = CustomStreamField(page_body_definition, null=True, blank=True)

    parent_page_types = [Page]
    subpage_types = ['articles.Article', 'sitepage.SubPage']

    content_panels = [
        StreamFieldPanel('body'),
        FieldPanel('content_keywords'),
        FieldPanel('content_themewords'),
        FieldPanel('title'),
        FieldPanel('theme'),
        FieldPanel('thematic_palette', widget=ConfiguredJSONEditorWidget),
        ImageChooserPanel('favicon_image'),
        FieldPanel('gtag_id'),
        StreamFieldPanel('header'),
        StreamFieldPanel('footer'),
        StreamFieldPanel('blog'),
    ]

    medium_block_types = [
          'medium_content_w_link_btn',
          'medium_content_w_photo_carousel_a_trigger_btn',
          'medium_content_w_aside_images_and_link_btn',
        ]

    advanced_template = None

    def __str__(self):
        return self.title

    def set_advanced_template(self, slug):
        tpl = ADVANCED_TEMPLATES.get(slug, None)

        if not tpl:
            return False

        self.advanced_template = tpl

        return True

    def thematic_template(self, tpl):
        theme = self.theme.lower()

        return "{}/{}/{}" .format(APP_NAME, theme, tpl)

    def get_template(self, request):
        tpl_conventional_name = "home.html"
        tpl = self.advanced_template if self.advanced_template else tpl_conventional_name

        return self.thematic_template(tpl)

    def route(self, request, path_components):
        if path_components:
            slug = path_components[0]
            remaining_components = path_components[1:]
            if self.set_advanced_template(slug):
                return RouteResult(self)
            else:
                try:
                    subpage = self.get_children().get(slug=slug)
                except Page.DoesNotExist:
                    raise Http404

                return subpage.specific.route(request, remaining_components)

        else:
            # request is for this very page
            if self.live:
                return RouteResult(self)
            else:
                raise Http404

    def get_analytics_id(self, type='gtag_id'):
        if type == 'gtag_id':
            return self.gtag_id

        raise Exception("Wrong analytics type.")

    @property
    def articles(self):
        return Article.objects.descendant_of(self).order_by('-created_at')

    def get_articles_overview(self, max_quantiy=9):
      return Article.objects.descendant_of(self).order_by('-created_at')[0:max_quantiy]

    @property
    def thematic_palette_to_css(self):
        attributes = ''
        for (k, v) in self.thematic_palette.items():
            attributes += '--%s:%s;' % (k, v)

        return ":root{{{}}}".format(attributes)

    def get_content_keywords(self):
        return [w.strip() for w in self.content_keywords.split(';')]

    def get_content_themewords(self):
        return [w.strip() for w in self.content_themewords.split(';')]

    def save_revision(self, user=None, submitted_for_moderation=False, approved_go_live_at=None, changed=True,
                      log_action=False, previous_revision=None, clean=True):

      self.synthesize_content_for_medium_block()
      rendered_logs = self.render_gpt_generated_content()
      self._save_rendered_logs(rendered_logs);

      revision = super().save_revision(
            user=user,
            submitted_for_moderation=submitted_for_moderation,
            approved_go_live_at=approved_go_live_at,
            changed=changed,
            log_action=log_action,
            previous_revision=previous_revision,
            clean=clean,
          )

      return revision

    def synthesize_content_for_medium_block(self):
      """
      - create content
      - create sitepage_createdwork table
      - link to createdwork and set is_used = True, associaate block_id
      - create sitepage_imagesemanticlink table
      - link to imagesemanticlink, associaate block_id
      - at rendering runtime,runtimeA in customized StructValue get the block's content via querying by block_id
      - By apply this dynamic mechansim the block content is updated when content_keywords and content_themewords are changed
      - re-create when content_keywords or content_themewords was changed
      - solve case of adding new medium block
      """
      if not self.content_keywords or not self.content_keywords:
          return None

      to_recreate = False
      sitepage_id = self.id
      sitepage_createdworks = SitePageCreatedWork.objects.filter(sitepage_id=sitepage_id).all()

      keywords = self.get_content_keywords()
      themewords = self.get_content_themewords()

      # if no sitepage_createdwork relationship exists
      if len(sitepage_createdworks) <= 0:
        to_recreate = True
      else:
        sitepage_createdwork = sitepage_createdworks[0]
        configured_keywords = sitepage_createdwork.createdwork.by_configurations.filter(type__exact=CreatedWorkConfiguration.Type.SEARCHING.value).all()
        configured_keywords = [cfg.key for cfg in configured_keywords]
        configured_themewords = sitepage_createdwork.createdwork.by_configurations.filter(type__exact=CreatedWorkConfiguration.Type.THEMING.value).all()
        configured_themewords = [cfg.key for cfg in configured_themewords]
        to_recreate = any([(kw not in keywords) for kw in configured_keywords]) or any([(kw not in themewords) for kw in configured_themewords])

      if to_recreate:
        blocks_having_createdwork = []
      else:
        blocks_having_createdwork = [str(row.streamblock_id) for row in sitepage_createdworks]

      medium_blocks = []
      for child in self.body:
        if (child.block_type in self.medium_block_types):
          medium_blocks.append(child)

      # This case happens when new medium content block has been added
      # TODO: To handle case when medium content block is removed
      blocks_needing_createdwork = []
      for child in medium_blocks:
        if child.id not in blocks_having_createdwork:
          blocks_needing_createdwork.append(child)

      if len(blocks_needing_createdwork) <= 0:
        return None

      N_TOPIC = 1
      contents = []

      with transaction.atomic():

        if to_recreate:
          SitePageCreatedWork.objects.filter(sitepage_id=sitepage_id).delete()

        for child in blocks_needing_createdwork:
          if not child.id:
            child.id = uuid.uuid4()

          createdwork = create_content(searchkeys=keywords, themingkeys=themewords, width=N_TOPIC)
          createdwork.is_used = True
          createdwork.save()
          streamblock_id = child.id

          contents.append({
              'sitepage_id': sitepage_id,
              'createdwork_id': createdwork.id,
              'streamblock_id': streamblock_id
            })

          child.value.update(paragraph=RichText(source=createdwork.body))

          configures = IMAGE_FIELD_CFG[type(child.block).__name__]
          self.assign_images_for_medium_streamblock(
                createdwork=createdwork,
                field_configures=configures,
                streamblock=child,
              )

        SitePageCreatedWork.bulk_create(contents)

    def assign_images_for_medium_streamblock(self, createdwork, field_configures, streamblock: StreamValue.StreamChild):
      carousel_image_quantity = 2
      topic_ids = createdwork.get_topics()
      topics = DitaTopic.objects.filter(id__in=topic_ids).values_list('topic', flat=True)
      topics = list(topics)

      n_images = 0
      for cfg in field_configures:
        if cfg['type'] == 'image':
          n_images += 1
        if cfg['type'] == 'list':
          n_images += carousel_image_quantity

      print('n_images: ', n_images)

      imagesemanticlinks = pick_photo(searchkeys=topics, n_images=n_images)

      n_block = len(field_configures)
      n_available = len(imagesemanticlinks)
      cfgidx = 0  # count to know when hit the limit of block
      counter = 0  # count to know when hit the limit of image number
      while cfgidx < n_block and counter < n_available:
        field, type = field_configures[cfgidx].values()

        if not streamblock.value.get(field, None):
          continue

        if 'image' == type:
          arg = {}
          arg[field] = imagesemanticlinks[counter].image
          counter += 1
          streamblock.value.update(**arg)

        elif 'list' == type:
          arg = {}
          arg[field] = []

          for any in range(carousel_image_quantity):
            if len(imagesemanticlinks):
              imagesemanticlink = imagesemanticlinks.pop()
              arg[field].append(imagesemanticlink.image)
              counter += 1
          streamblock.value.update(**arg)
        else:
          counter += 1

        cfgidx += 1

    def _get_block_from_body_value(self, body_value, block_type):
        if len(body_value) == 0:
            return []

        blocks = filter(
            lambda item: item.block_type == block_type,
            body_value,
        )

        return list(blocks)

    def _get_gpt_generation_results(self, page_id, block_ids):
        logs = GptContentLog.objects.filter(
            page_id=page_id,
            block_id__in=block_ids,
            is_applied=True,
            is_rendered=False,
        ) 

        results = {}
        for log in logs:
            try:
                results[log.block_id] = {
                    'content': json.loads(log.result_json),
                    'log_id': log.id
                }
            except Exception as e:
                continue

        return results

    def render_gpt_generated_content(self):
        block_type = 'medium_gpt_content'
        blocks = self._get_block_from_body_value(
            self.body,
            block_type
        )
        block_ids = list(map(lambda blk: blk.id, blocks))
        rendered_logs = []

        if len(block_ids) == 0:
            return rendered_logs

        results = self._get_gpt_generation_results(
            page_id=self.pk,
            block_ids=block_ids
        )

        if len(results.keys()) == 0:
            return rendered_logs

        for block in self.body:
            result = results.get(block.id)
            if block.block_type != block_type or not result:
                continue

            content = result['content']
            log_id = result['log_id']

            article_value = block.value.get('article')
            article_value.clear()

            for item in result['content']:
                headline = item.get('headline')
                body = item.get('body')
                if not headline or not body:
                    continue
                headline_article_field = RichText(headline);
                body_article_field = RichText(body);
                new_content = [
                    ('heading', headline_article_field),
                    ('paragraph', body_article_field)
                ]

                algorithms = Algorithms.getInstance(language=LANGUAGE)
                keybert_keywords = [k[0] for k in algorithms.keybert_impl(body, 5)]
                textrank_keywords = [k[0] for k in algorithms.textrank_impl(body, 3)]
                keywords = keybert_keywords + textrank_keywords
                imagesemanticlinks = pick_photo(searchkeys=keywords, n_images=1)
                if len(imagesemanticlinks):
                    image_article_field = CustomImage.objects.get(pk=imagesemanticlinks[0].image_id)
                    new_content.append(('image', image_article_field))

                new_content = StructValue(block, new_content)

                article_value.append(new_content)

            rendered_logs.append(log_id)

        return rendered_logs

    def _save_rendered_logs(self, rendered_logs):
        if len(rendered_logs) == 0:
            return None
        GptContentLog.objects.filter(id__in=rendered_logs).update(is_rendered=True)
