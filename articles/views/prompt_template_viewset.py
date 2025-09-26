from django.utils.translation import gettext_lazy as _

from generic_chooser.views import ModelChooserViewSet, ModelChooserMixin

from articles.models import PromptTemplate


class PromptTemplateChooserMixin(ModelChooserMixin):

    def get_chosen_response_data(self, prompt):
        """
        Generate the result value to be returned when an object has been chosen
        """
        result = super().get_chosen_response_data(prompt); 
        result['prompt_for_headline'] = prompt.prompt_for_headline
        result['prompt_for_body'] = prompt.prompt_for_body

        return result;


class PromptTemplateChooserViewSet(ModelChooserViewSet):
    # icon = 'user'
    model = PromptTemplate
    chooser_mixin_class = PromptTemplateChooserMixin
    page_title = _("Choose a promt")
    per_page = 10
    order_by = 'title'
    fields = ['id', 'title', 'prompt_for_headline', 'prompt_for_body']
