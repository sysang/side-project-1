from django.utils.text import capfirst
from django.utils.translation import gettext as _

from wagtail.contrib.modeladmin.options import ModelAdmin
from wagtail.contrib.modeladmin.options import modeladmin_register
from wagtail.contrib.modeladmin.views import ModelFormView
from wagtail.contrib.modeladmin.helpers import ButtonHelper

from api_key.models import APIKey


class CreateAPIKeyView(ModelFormView):

    def get_success_message(self, instance):
      return _("API key created, use: '%(key)s' to grant permission for external api access.") % {
            'key': instance.get_key()
        }

    def get_template_names(self):
        return self.model_admin.get_create_template()


class MyButtonHelper(ButtonHelper):

    def get_buttons_for_obj(self, obj, exclude=None, classnames_add=None, classnames_exclude=None):
        if exclude is None:
            exclude = []
        if classnames_add is None:
            classnames_add = []
        if classnames_exclude is None:
            classnames_exclude = []
        ph = self.permission_helper
        usr = self.request.user
        pk = getattr(obj, self.opts.pk.attname)

        btns = []
        if('delete' not in exclude and ph.user_can_delete_obj(usr, obj)):
            btns.append(
                self.delete_button(pk, classnames_add, classnames_exclude)
            )

        return btns


class APIKeyAdmin(ModelAdmin):
    model = APIKey
    create_view_class = CreateAPIKeyView
    create_template_name = 'modeladmin/create.html'
    menu_label = 'APIKey'  # ditch this to use verbose_name_plural from model
    menu_icon = 'lock'  # change as required
    menu_order = 501  # will put in 6th place (000 being 1st, 100 2nd)
    add_to_settings_menu = False  # or True to add your model to the Settings sub-menu
    exclude_from_explorer = False  # or True to exclude pages of this type from Wagtail's explorer view
    list_display = ('name', 'revoked', 'expiry_date')
    search_fields = ('name',)
    button_helper_class = MyButtonHelper


modeladmin_register(APIKeyAdmin)
