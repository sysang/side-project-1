from django.utils.functional import cached_property
from wagtail.core.blocks import ChooserBlock
from wagtail.core.blocks import (
        StructBlock, StreamBlock,
        CharBlock, RichTextBlock,
        DecimalBlock, IntegerBlock,
        ChoiceBlock, ListBlock,
        URLBlock, RegexBlock,
        StructValue, PageChooserBlock,
    )
from wagtail.images.blocks import ImageChooserBlock

from sitepage import get_sitepage_model
from .created_work import SitePageCreatedWork


css_class_options = [
        ("transform_scale_09", "Houvering to Scale Down Component 10%")
    ]


def IframeLightBoxOpeningEventConnector(amp_event_type=None, component_action=None):
    id = 'box-aabbffdd-01'
    event = 'Open Iframe Light Box'
    if not amp_event_type or not component_action:
        return id

    return (f"{amp_event_type}:{id}.{component_action}", event)


ACTION_CHOICES = [
        IframeLightBoxOpeningEventConnector('tap', 'open')
    ]

IMAGE_FIELD_CFG = {
    'MediumContentWithLinkButton': [
        { 'field': 'image', 'type': 'image'},
      ],
    'MediumContentWithAsideImagesAndLinkButton': [
        { 'field': 'left_image', 'type': 'image'},
        { 'field': 'right_image', 'type': 'image'},
      ],
    'MediumContentWithPhotoCarouselTriggerButton': [
        { 'field': 'carousel', 'type': 'list'},
      ],
    }

GROUP_NAMES = {
      'G01': 'G01 - Header',
      'G02': 'G02 - Introduction',
      'G03': 'G03 - Review',
      'G04': 'G04 - Content',
      'G05': 'G05 - QaA',
      'G06': 'G06 - Footer',
      'G07': 'G07 - Others',
    }

def DEFAULT_COLOR_PALETTE(is_choice=False):
    palette = dict({
        'primarycolor': '#198755',
        'secondarycolor': '#FFDF00',
        'absoluteblack': '#000000',
        'adhoccolor1': '#121212',
        'adhoccolor2': '#121212',
        'textregularcolor': '#333333',
        'textbrightcolor': '#FFFFFF',
        'texthighlightcolor': '#EEE117FF',
        'textadhoccolor': '#555555',
        'regularbackground': '#FFFFFF',
        'highlightbackground1': '#D0D4D7',
        'highlightbackground2': '#ECF2F8',
        'highlightbackground3': '#D6E1EC',
        'graybackground': '#F3F3F3',
        'darkbackground': '#001B28',
        'adhocbackground': '#FFFFFF',
        'verylightlinecolor': '#EEEEEE',
    })

    if not is_choice:
        return palette

    choices = [('inherit', 'inherit')]
    for k, v in palette.items():
        choices.append((f"var(--{k})", f"{k}"))

    return choices

class PromptBlock(ChooserBlock):
    @cached_property
    def target_model(self):
        from articles.models import PromptTemplate
        return PromptTemplate

    @cached_property
    def widget(self):
        from sitepage.widgets.prompt_template_chooser import PromptTemplateChooser
        return PromptTemplateChooser()

    def get_form_state(self, value):
        return self.widget.get_value_data(value)


class CustomValue(StructValue):

    def lightBoxId(self):
        return IframeLightBoxOpeningEventConnector()

    def closeLightBoxOnTap(self):
        return IframeLightBoxOpeningEventConnector('tap', 'close')[0]


class MixedinStructBlock(StructBlock):
    text_color = ChoiceBlock(required=True, default='inherit', choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(required=False, default=0.5, help_text="Value between 0 and 1, i.e 0.69")


class LinkBlock(StructBlock):
    text = CharBlock(required=False, label="Button Block - Button Text")
    remark = CharBlock(required=False, label="Button Block - Button Remark")
    additional_remark = CharBlock(required=False, label="Button Block - Additional Remark")
    url = RegexBlock(
            label="Button Block - Link Url",
            regex=r'^\/.*',
            error_messages={"invalid": "Please start the input by trailing slash."},
            required=False, help_text="When filled, it disables Action Binding."
        )
    action_binding = ChoiceBlock(required=False, label="Button Block - Button Action Binding", choices=ACTION_CHOICES, help_text="It is disabled when Button Url field is set.")
    rounded_corner = CharBlock(required=False, default='0.25rem', label="Button Block - (Style) Rounded Corner Radius", help_text="Rounded corner radius, i.e 0.25rem or 10px.")
    css_class = ChoiceBlock(required=False, label="Button Block - (Style) Animation Effects", choices=css_class_options, help_text="CSS class whoose properties enable animation.")

    class Meta:
        icon = 'link'
        form_classname = 'link_block struct-block'
        label = 'Button Block'
        template = 'sitepage/default/streams/inc/common_button.tpl.html'


class GptPromptBlock(StructBlock):
    prompt = PromptBlock(required=True, label="Prompt")


class LinkUrl(StructBlock):
    text = CharBlock(required=False, label="Link Text")
    url = RegexBlock(required=False, label="Link Relative URL", regex=r'^\/.*', error_messages={"invalid": "Please start the input by trailing slash."})

    class Meta:
        icon = 'link'
        form_classname = 'link_block struct-block'
        label = 'Link Block'
        template = 'sitepage/default/streams/inc/url_block.html'


class BackgroundImageLayer(StructBlock):
    image = ImageChooserBlock(required=False)
    vertical_shifted_distance = IntegerBlock(required=False, default=0)

    class Meta:
        icon = 'cogs'
        form_classname = 'background_image_layer struct-block'
        label = 'G07C01 - Viewport Backlit Image Layer (To be combined with low opacity background section)'
        template = 'sitepage/default/streams/background_image_layer.html'
        group = GROUP_NAMES['G07']


class HeaderWithLogoAndNav(StructBlock):
    logo = ImageChooserBlock()
    nav = ListBlock(LinkUrl())
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))

    class Meta:
        icon = 'cogs'
        form_classname = 'header_w_logo_and_nav struct-block'
        label = 'G01C02 - Header with Logo and Navigation Links'
        template = 'sitepage/default/streams/header_w_logo_and_nav.html'
        group = GROUP_NAMES['G01']


class IntroductoryPanelWithLinkButton(StructBlock):
    text_color = ChoiceBlock(required=True, default='inherit', choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock(required=False)
    paragraph = RichTextBlock(required=False)
    button_link = LinkBlock(required=False)
    background_image = ImageChooserBlock(required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(required=False, default=0.69, help_text="Value between 0 and 1, i.e 0.69")
    layout = ChoiceBlock(required=True, default="one_column_central_content", choices=[
            ('one_row_central_content', 'Horizontal Alignment '),
            ('one_column_central_content', 'Vertical Central Alignment'),
            ('one_column_left_content', 'Vertical Let Alignment'),
        ])

    class Meta:
        icon = 'cogs'
        form_classname = 'intro_panel_w_link_btn struct-block'
        label = 'G02C03 - Style 1 Introductory Panel'
        template = 'sitepage/default/streams/introductory_panel_with_link_btn.html'
        group = GROUP_NAMES['G02']


class IntroductoryPanelWithInputField(StructBlock):
    iframe_source = URLBlock(required=True)
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock()
    paragraph = RichTextBlock(required=False)
    button_text = CharBlock(required=True)
    input_placeholder = CharBlock(required=True)
    background_image = ImageChooserBlock(required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)
    layout = ChoiceBlock(default='one_column_central_content', choices=[
            ('one_row_central_content', 'One Row, Central Content'),
            ('one_column_central_content', 'One Column, Central Content'),
        ])

    class Meta:
        icon = 'cogs'
        form_classname = 'intro_panel_w_input_field struct-block'
        label = 'G02C04 - Introductory Panel With Input Field, Embedded Iframe.'
        template = 'sitepage/default/streams/introductory_panel_with_input_field.html'
        group = GROUP_NAMES['G02']


class FeatureListWithIcons(StructBlock):
    features = ListBlock(StructBlock([
        ('title', CharBlock()),
        ('icon', CharBlock(help_text='Refer Bootstrap Icons, https://icons.getbootstrap.com/, for appropriate name.')),
    ]))
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'feature_list_w_icons struct-block'
        label = 'G02C05 - Feature Introduction Small Panel'
        template = 'sitepage/default/streams/feature_list_w_icons.html'
        group = GROUP_NAMES['G02']


class FeaturePanelWithIconsAndLinkButton(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock()
    features = ListBlock(StructBlock([
        ('title', RichTextBlock()),
        ('paragraph', CharBlock()),
        ('icon', CharBlock()),
    ]))
    button_link = LinkBlock(required=False)
    background_image = ImageChooserBlock(required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'feature_panel_w_icons_and_link_btn'
        label = 'G02C06 - Feature Introduction Panel with Button'
        template = 'sitepage/default/streams/feature_panel_w_icons_and_link_btn.html'
        group = GROUP_NAMES['G02']


class MediumContentWithLinkButton(StructBlock):
    text_color = ChoiceBlock(required=True, default='inherit', choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    of_series = ChoiceBlock(
            required=True,
            default='scattered', choices=[('scattered', 'Scattered'), ('consecutive', 'Consecutive')],
            help_text="Cause background of consecutive same sections striped."
        )
    heading = RichTextBlock(required=False)
    paragraph = RichTextBlock(required=False)
    image = ImageChooserBlock(required=False)
    image_position = ChoiceBlock(required=True, choices=[('left', 'Left'), ('right', 'Right')], default='left')
    image_size = ChoiceBlock(required=True, default="two_third", choices=[
            ('one_third', 'One Third'),
            ('two_third', 'Two Third'),
        ])
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)
    button_link = LinkBlock(required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'medium_content_w_link_btn struct-block'
        label = 'G04C07 - 2 Columns Layout Medium Content of Text and Photo'
        template = 'sitepage/default/streams/medium_content_w_link_btn.html'
        group = GROUP_NAMES['G04']


class MediumContentWithPhotoCarouselTriggerButton(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    of_series = ChoiceBlock(
            required=True,
            default='scattered',
            choices=[('scattered', 'Scattered'), ('consecutive', 'Consecutive')],
            help_text="Cause background of consecutive same sections striped."
        )
    heading = RichTextBlock(required=False)
    paragraph = RichTextBlock(required=False)
    carousel = ListBlock(ImageChooserBlock())
    carousel_position = ChoiceBlock(required=False, choices=[('left', 'Left'), ('right', 'Right')], default='left')
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)
    button_link = LinkBlock(required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'medium_content_w_photo_carousel_a_trigger_btn struct-block'
        label = 'G04C08 - 2 Columns Layout Medium Content of Text and Photo Carousel'
        template = 'sitepage/default/streams/medium_content_w_photo_carousel_a_trigger_btn.html'
        group = GROUP_NAMES['G04']


class MediumContentWithAsideImagesAndLinkButton(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock(required=False)
    paragraph = RichTextBlock()
    left_image = ImageChooserBlock(required=False)
    right_image = ImageChooserBlock(required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)
    # button_text = CharBlock(required=False)
    button_link = LinkBlock(required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'medium_content_w_aside_images_and_link_btn struct-block'
        label = 'G04C09 - 3 Columns Layout Medium Content Text and Photos'
        template = 'sitepage/default/streams/medium_content_w_aside_images_and_link_btn.html'
        group = GROUP_NAMES['G04']


class QaAWithLinkButton(StructBlock):
    heading = CharBlock()
    topics = ListBlock(StructBlock([
            ('question', CharBlock()),
            ('answer', RichTextBlock())
        ]))
    button_link = LinkBlock(required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'qaa_with_link_btn'
        label = 'G05C10 - Frequent Questions and Answers'
        template = 'sitepage/default/streams/qaa_with_link_btn.html'
        group = GROUP_NAMES['G05']


class FooterInfoRow(StructBlock):
    info = CharBlock()
    icon = CharBlock(required=False, help_text='Refer Bootstrap Icons, https://icons.getbootstrap.com/, for appropriate name.')

    class Meta:
        template = 'sitepage/default/streams/inc/footer_info_row.html'


class FooterLinkRow(StructBlock):
    info = LinkUrl()
    icon = CharBlock(required=False, help_text='Refer Bootstrap Icons, https://icons.getbootstrap.com/, for appropriate name.')

    class Meta:
        template = 'sitepage/default/streams/inc/footer_link_row.html'


class FooterWithTwoColumns(StructBlock):
    primary_background_color = CharBlock(required=True,help_text="Color Code, i.e #FFFFFF")
    primary_text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    logo = ImageChooserBlock(required=False)
    slogan = CharBlock(required=False)
    secondary_background_color = CharBlock(required=True, help_text="Color Code, i.e #FFFFFF")
    secondary_text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    left_column = StreamBlock([
            ('info_row', FooterInfoRow()),
            ('link_row', FooterLinkRow())
        ])
    right_column = StreamBlock([
            ('info_row', FooterInfoRow()),
            ('link_row', FooterLinkRow())
        ])

    class Meta:
        icon = 'cogs'
        form_classname = 'footer_w_two_cols struct-block'
        label = 'G06C11 - 2 Columns Layout Footer'
        template = 'sitepage/default/streams/footer_w_two_cols.html'
        group = GROUP_NAMES['G06']


class IntroductoryPanelForLogoLinkButtonTextAnimation(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    iframe_source = URLBlock(required=False, help_text="When filled url and action binding are disabled.")
    logo = ImageChooserBlock(required=False)
    right_title = CharBlock(required=False)
    heading = RichTextBlock()
    lead = RichTextBlock()
    paragraph = RichTextBlock()
    button_link = LinkBlock(required=False)
    button_group_color = ChoiceBlock(default='#FFFFFF', required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'intro_panel_4_logo_link_btn_txt_animation'
        label = 'G02C12 - Introductory Panel with Embedded Iframe, Animated Text, Logo'
        template = 'sitepage/default/streams/intro_panel_4_logo_link_btn_txt_animation.html'
        group = GROUP_NAMES['G02']


class CustomerReviewsPanelTextAnimation(StructBlock):
    text_color = ChoiceBlock(required=True, default='inherit', choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock(required=False)
    reviews = ListBlock(StructBlock([
        ('comment', RichTextBlock(required=True)),
        ('author', CharBlock(required=True)),
        ('score', IntegerBlock(rquired=False, default=5, max_value=5, min_value=3)),
        ('author_photo', ImageChooserBlock(required=False, label="Author Photo")),
    ]))
    rating_start_color = CharBlock(default='#F9A602', help_text="Color Code, i.e #F9A602", required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'customer_review_panel_txt_animation'
        label = 'G03C13 - Customer Review List'
        template = 'sitepage/default/streams/customer_review_panel_txt_animation.html'
        group = GROUP_NAMES['G03']


class IntroductoryPanelWithLinkButtonImageAnimation(StructBlock):
    text_color = CharBlock(default='inherit', required=True, help_text="Color Code, i.e #FFFFFF or inherit")
    heading = RichTextBlock(required=True)
    paragraph = RichTextBlock(required=False)
    button_link = LinkBlock()
    image = ImageChooserBlock(required=True)
    image_position = ChoiceBlock(required=True, default='right', choices=[('left', 'Left'), ('right', 'Right')])
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'intro_panel_w_lbtn_image_animation struct-block'
        label = 'G02C14 - Animated Introductory Panel With Button'
        template = 'sitepage/default/streams/intro_panel_w_lbtn_image_animation.html'
        group = GROUP_NAMES['G02']


class AnimatedPoster(StructBlock):
    heading = RichTextBlock(required=False)
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    image = ImageChooserBlock(required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=1.0, help_text="Value between 0 and 1, i.e 0.69", required=False)
    animation = ChoiceBlock(default='vertical_moving', choices=[('vertical_moving', 'Vertical Moving')], required=True)

    class Meta:
        icon = 'placeholder'
        form_classname = 'animated_poster struct-block'
        label = 'G07C15 - Animated Poster'
        template = 'sitepage/default/streams/animated_poster.html'
        group = GROUP_NAMES['G07']


class IframeContentPopup(StructBlock):
    iframe_source = URLBlock(required=True)

    class Meta:
        icon = 'cogs'
        form_classname = 'iframe_content_popup struct-block'
        label = 'G07C16 - Hidden Iframe Box (Display is controlled by button action)'
        value_class = CustomValue
        template = 'sitepage/default/streams/iframe_content_popup.html'
        group = GROUP_NAMES['G07']


class IntroductoryPanelWithTriggerButton(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock(required=True)
    paragraph = RichTextBlock(required=False)
    background_image = ImageChooserBlock(required=False)
    button_link = LinkBlock(required=False)
    background_image_vertical_adjustment = IntegerBlock(default=0, required=True)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, required=False, help_text="Value between 0 and 1, i.e 0.69")

    class Meta:
        icon = 'cogs'
        form_classname = 'intro_panel_w_trigger_btn struct-block'
        label = 'G02C17 - Style 2 Introductory Panel'
        template = 'sitepage/default/streams/introductory_panel_with_link_btn_style2.html'
        group = GROUP_NAMES['G02']


class PhotoPage(StreamBlock):
    photo = ImageChooserBlock(template='sitepage/default/streams/inc/porfolio_slide_photo.html')

    class Meta:
        block_counts = {
                'photo': {'max_num': 4},
            }


class PorfolioSlide(StructBlock):
    description = RichTextBlock(required=False)
    slide = PhotoPage(help_text="Maximum 4 items.")

    class Meta:
        label = 'Porfolio Page'
        template = 'sitepage/default/streams/inc/porfolio_slide.html'


class PhotoPorfolioCarousel(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock(required=True)
    button_link = LinkBlock(required=False)
    porfolio = ListBlock(PorfolioSlide())
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.5, required=False, help_text="Value between 0 and 1, i.e 0.69")

    class Meta:
        icon = 'cogs'
        form_classname = 'photo_porfolio_carousel struct-block'
        label = 'G04C18 - Photo Portfolio Carousel'
        template = 'sitepage/default/streams/photo_porfolio_carousel.html'
        group = GROUP_NAMES['G04']


class IntroductoryPanelWithLinkButtonStyle3(StructBlock):
    text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    heading = RichTextBlock()
    paragraph = RichTextBlock(required=False)
    button_link = LinkBlock()
    background_image = ImageChooserBlock(required=False)
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, required=False, help_text="Value between 0 and 1, i.e 0.69")

    class Meta:
        icon = 'cogs'
        form_classname = 'intro_panel_style_3 struct-block'
        label = 'G02C19 - Style 3 Introductory Panel'
        template = 'sitepage/default/streams/introductory_panel_with_link_btn_style3.html'
        group = GROUP_NAMES['G02']


class LandmarkRecord(StructBlock):
    text = CharBlock(required=True)
    paragraph = RichTextBlock(required=False)

    class Meta:
        label = 'Landmark Record'
        template = 'sitepage/default/streams/inc/landmark_record.html'


class LandmarkRecordsBar(StructBlock):
    records = ListBlock(LandmarkRecord())
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.5, required=False, help_text="Value between 0 and 1, i.e 0.69")

    class Meta:
        icon = 'clipboard-list'
        form_classname = 'landmark_record_bar struct-block'
        label = 'G02C20 - Landmark Records Bar'
        template = 'sitepage/default/streams/landmark_record_bar.html'
        group = GROUP_NAMES['G02']


class WebsiteFeature(StructBlock):
    title = CharBlock(required=True)
    paragraph = RichTextBlock(required=False)
    link_text = CharBlock(required=True, label="Link Text")
    link_url = RegexBlock(required=True, label="Link Relative URL", regex=r'^\/.*', error_messages={"invalid": "Please start the input by trailing slash."})
    link_icon = CharBlock(required=False, help_text='Refer Bootstrap Icons, https://icons.getbootstrap.com/, for appropriate name.')

    class Meta:
        label = 'Website Feature'
        template = 'sitepage/default/streams/inc/website_feature.html'


class WebsiteFeaturesPanel(StructBlock):
    features = ListBlock(WebsiteFeature())
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.5, required=False, help_text="Value between 0 and 1, i.e 0.69")

    class Meta:
        icon = 'list-ul'
        form_classname = 'website_features_panel struct-block'
        label = 'G02C21 - Website Features Panel'
        template = 'sitepage/default/streams/website_features_panel.html'
        group = GROUP_NAMES['G02']


class SitePageArticlesOverviewBlockValue(StructValue):

    def articles(self):
      sitepage = self.get('sitepage')
      if not sitepage:
          return []
      return sitepage.get_articles_overview()


class SitePageArticlesOverview(StructBlock):
    sitepage = PageChooserBlock(required=True, page_type="sitepage.SitePage", help_text="Choose the page whoose articles will be displayed, in normal usage choose curren sitepage (itself).")
    heading = CharBlock(required=False)
    link_text = CharBlock(required=False, label="Link Text")
    link_url = RegexBlock(required=False, label="Link Relative URL", regex=r'^\/.*', error_messages={"invalid": "Please start the input by trailing slash."})
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(required=False, default=0.5, help_text="Value between 0 and 1, i.e 0.69")

    class Meta:
        value_class = SitePageArticlesOverviewBlockValue
        icon = ' wagtail'
        form_classname = 'sitepage_articles_overview struct-block'
        label = 'G04C22 - Site Page Articles Overview'
        template = 'sitepage/default/streams/sitepage_articles_overview.html'
        group = GROUP_NAMES['G04']


class FooterWithThreeColumns(StructBlock):
    primary_background_color = CharBlock(required=True,help_text="Color Code, i.e #FFFFFF")
    primary_text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    left_column_heading = CharBlock(required=False)
    left_column = StreamBlock([
            ('info_row', FooterInfoRow()),
            ('link_row', FooterLinkRow())
        ])
    middle_column_heading = CharBlock(required=False)
    middle_column = StreamBlock([
            ('info_row', FooterInfoRow()),
            ('link_row', FooterLinkRow())
        ])
    right_column_heading = CharBlock(required=False)
    right_column = StreamBlock([
            ('info_row', FooterInfoRow()),
            ('link_row', FooterLinkRow())
        ])

    secondary_background_color = CharBlock(required=True, help_text="Color Code, i.e #FFFFFF")
    secondary_text_color = ChoiceBlock(default='inherit', required=True, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    copyright = CharBlock(required=False)
    facebook = CharBlock(required=False)
    instagram = CharBlock(required=False)
    linkedin = CharBlock(required=False)
    youtube = CharBlock(required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'footer_w_three_cols struct-block'
        label = 'G06C23 - 3 Columns Layout Footer'
        template = 'sitepage/default/streams/footer_w_three_cols.html'
        group = GROUP_NAMES['G06']


class YoutubeContent(MixedinStructBlock):
    videoid = CharBlock(required=True)
    paragraph = RichTextBlock(required=False)

    class Meta:
        icon = 'view'
        form_classname = 'youtube_content struct-block'
        label = 'G04C24 - Youtube Content'
        template = 'sitepage/default/streams/youtube_content.html'
        group = GROUP_NAMES['G04']


class IframeContent(MixedinStructBlock):
    paragraph = RichTextBlock(required=False)
    iframe_source = URLBlock(required=True)
    width_scale = DecimalBlock(default=16.0, required=False, help_text="To contribute to width-height ration")
    height_scale  = DecimalBlock(default=10.0, required=False, help_text="To contribute to width-height ration")

    class Meta:
        icon = 'view'
        form_classname = 'iframe_content'
        label = 'G04C25 - Iframe Content'
        template = 'sitepage/default/streams/iframe_content.html'
        group = GROUP_NAMES['G07']


class MediumGptContent(GptPromptBlock):
    article = ListBlock(StructBlock([
        ('heading', RichTextBlock(required=False)),
        ('paragraph', RichTextBlock(required=False)),
        ('image', ImageChooserBlock(required=False)),
    ]))

    text_color = ChoiceBlock(required=True, default='inherit', choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_color = ChoiceBlock(required=False, choices=DEFAULT_COLOR_PALETTE(is_choice=True))
    background_opacity = DecimalBlock(default=0.69, help_text="Value between 0 and 1, i.e 0.69", required=False)
    image_size = ChoiceBlock(required=True, default="two_third", choices=[
            ('one_third', 'One Third'),
            ('two_third', 'Two Third'),
        ])
    button_link = LinkBlock(required=False)

    class Meta:
        icon = 'cogs'
        form_classname = 'medium_gpt_content struct-block'
        label = 'G04C26 - 2 Columns Layout Medium GPT Content'
        template = 'sitepage/default/streams/medium_gpt_content.html'
        group = GROUP_NAMES['G04']


