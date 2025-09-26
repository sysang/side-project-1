from django.urls import reverse


from django.contrib import admin
from django.utils.translation import gettext as _

from wagtail.contrib.modeladmin.options import ModelAdmin
from wagtail.contrib.modeladmin.helpers import ButtonHelper
from wagtail.contrib.modeladmin.options import modeladmin_register

from .models import Material


class MyButtonHelper(ButtonHelper):
    def add_button(self, classnames_add=None, classnames_exclude=None):
        if classnames_add is None:
            classnames_add = []
        if classnames_exclude is None:
            classnames_exclude = []
        classnames = self.add_button_classnames + classnames_add
        cn = self.finalise_classname(classnames, classnames_exclude)

        return {
            'url': reverse('materials:add_multiple'),
            'label': _('Add %s') % self.verbose_name,
            'classname': cn,
            'title': _('Add a new %s') % self.verbose_name,
        }

    def import_button(self, pk, classnames_add=None, classnames_exclude=None):
        if classnames_add is None:
            classnames_add = []
        if classnames_exclude is None:
            classnames_exclude = []
        classnames = self.edit_button_classnames + classnames_add
        cn = self.finalise_classname(classnames, classnames_exclude)

        return {
            'url': reverse('materials:import_text', args=[pk]),
            'label': _('Import'),
            'classname': cn,
            'title': _('Import text from %s') % self.verbose_name,
        }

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
        if('inspect' not in exclude and ph.user_can_inspect_obj(usr, obj)):
            btns.append(
                self.inspect_button(pk, classnames_add, classnames_exclude)
            )
        if('edit' not in exclude and ph.user_can_edit_obj(usr, obj) and not obj.is_read):
            btns.append(
                self.edit_button(pk, classnames_add, classnames_exclude)
            )
        if('import' not in exclude and ph.user_can_edit_obj(usr, obj) and not obj.is_read):
            btns.append(
                self.import_button(pk, classnames_add, classnames_exclude)
            )
        if('delete' not in exclude and ph.user_can_delete_obj(usr, obj) and not obj.is_read):
            btns.append(
                self.delete_button(pk, classnames_add, classnames_exclude)
            )
        return btns


# class MaterialAdmin(ModelAdmin):
#     model = Material
#     menu_label = 'Materials'  # ditch this to use verbose_name_plural from model
#     menu_icon = 'doc-full-inverse'  # change as required
#     menu_order = 200  # will put in 3rd place (000 being 1st, 100 2nd)
#     add_to_settings_menu = False  # or True to add your model to the Settings sub-menu
#     exclude_from_explorer = False  # or True to exclude pages of this type from Wagtail's explorer view
#     list_display = ('title', 'is_read', 'tags', 'created_at')
#     list_filter = ('is_read',)
#     search_fields = ('title',)
#     inspect_view_enabled = True
#     inspect_view_fields = ('title', 'file', 'uploaded_by_user', 'is_read', 'tags', 'excerpt', 'textrank_keywords', 'keybert_keywords', 'yake_keywords')
#     inspect_template_name = 'customized/modeladmin_inspect.html'
#     create_template_name = 'multiple/add.html'
#     button_helper_class = MyButtonHelper


# admin.site.register(Material)

# modeladmin_register(MaterialAdmin)

# url_helper = MaterialAdmin().url_helper
