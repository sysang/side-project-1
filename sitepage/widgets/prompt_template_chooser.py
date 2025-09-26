from django.contrib.admin.utils import quote
from django.urls import reverse
from django.template.loader import render_to_string
from django.utils.translation import gettext_lazy as _

from wagtail.core.widget_adapters import WidgetAdapter
from wagtail.core.telepath import register

from generic_chooser.widgets import AdminChooser

from articles.models import PromptTemplate
from articles.admin import PromptTemplateAdmin


class PromptTemplateChooser(AdminChooser):
    choose_one_text = _('Choose a prompt')
    choose_another_text = _('Choose another prompt')
    link_to_chosen_text = _('Edit this prompt')
    show_edit_link = None
    model = PromptTemplate
    choose_modal_url_name = 'prompt_chooser:choose'
    icon = 'user'
    template = "sitepage/widgets/prompt_chooser.html"

    def get_edit_item_url(self, item):
        url_name = PromptTemplateAdmin().url_helper.get_action_url_name('edit')
        return reverse(url_name, args=(quote(item.pk), ))

    def get_value_data(self, value):
        # Given a data value (which may be None or an value such as a pk to pass to get_instance),
        # extract the necessary data for rendering the widget with that value.
        # In the case of StreamField (in Wagtail >=2.13), this data will be serialised via
        # telepath https://wagtail.github.io/telepath/ to be rendered client-side, which means it
        # cannot include model instances. Instead, we return the raw values used in rendering -
        # namely: value, title and edit_item_url
        if value is None:
            instance = None
        elif self.model and isinstance(value, self.model):
            instance = value
            value = value.pk
        else:
            try:
                instance = self.get_instance(value)
            except (ObjectDoesNotExist if self.model is None else self.model.DoesNotExist):
                instance = None

        if instance is None:
            return {
                'value': None,
                'title': '',
                'prompt_for_headline': '',
                'prompt_for_body': '',
                'edit_item_url': None,
            }
        else:
            return {
                'value': value,
                'title': self.get_title(instance),
                'prompt_for_headline': instance.prompt_for_headline,
                'prompt_for_body': instance.prompt_for_body,
                'edit_item_url': self.get_edit_item_url(instance),
            }

    def render_html(self, name, value, attrs):
        value_data = value

        original_field_html = self.render_input_html(name, value_data['value'], attrs)

        return render_to_string(self.template, {
            'widget': self,
            'original_field_html': original_field_html,
            'attrs': attrs,
            'is_empty': value_data['value'] is None,
            'title': value_data['title'],
            'prompt_for_headline': value_data['prompt_for_headline'],
            'prompt_for_body': value_data['prompt_for_body'],
            'edit_item_url': value_data['edit_item_url'],
            'create_item_url': self.get_create_item_url(),
            'choose_modal_url': self.get_choose_modal_url(),
        })

    class Media:
        js = [
            'sitepage/js/prompt-chooser-modal.js',
            'sitepage/js/prompt-chooser-widget.js',
        ]


class PromptTemplateChooserAdapter(WidgetAdapter):
    js_constructor = 'sitepage.widgets.Chooser'

    def js_args(self, widget):
        return [
            widget.render_html(
                "__NAME__", widget.get_value_data(None), attrs={"id": "__ID__"}
            ),
            widget.js_opts(),
        ]

    class Media:
        js = [
            'sitepage/lib/axios.min.js',
            'sitepage/lib/vue.global.min.js',
            'sitepage/lib/vue-final-modal.min.js',
            'sitepage/js/template-helper.js',
            'sitepage/js/prompt-chooser-modal.js',
            'sitepage/js/prompt-chooser-widget.js',
            'sitepage/js/prompt-chooser-widget-telepath.js',
        ]


register(PromptTemplateChooserAdapter(), PromptTemplateChooser)
