from django.db import models

from django.utils.translation import gettext as _
from django.utils.text import capfirst
from django.urls import reverse

from django.contrib.admin.utils import quote
from django.contrib.admin import AllValuesFieldListFilter

from wagtail.contrib.modeladmin.options import ModelAdmin
from wagtail.contrib.modeladmin.helpers import ButtonHelper
from wagtail.contrib.modeladmin.views import InspectView, ModelFormView, InstanceSpecificView
from wagtail.contrib.modeladmin.options import modeladmin_register

from sitepage.models import SitePage

from .models import Category
from .models import Paragraph
from .models import Article
from .models import BlogContentGenerator
from .models import LinkEntity
from .models import PromptTemplate


# class ParagraphAdmin(ModelAdmin):
#     model = Paragraph
#     menu_label = _('Paragraphs')  # ditch this to use verbose_name_plural from model
#     menu_icon = 'doc-empty'  # change as required
#     menu_order = 250  # will put in 3rd place (000 being 1st, 100 2nd)
#     add_to_settings_menu = False  # or True to add your model to the Settings sub-menu
#     exclude_from_explorer = False  # or True to exclude pages of this type from Wagtail's explorer view
#     list_display = ('keywords', 'text', 'orig_material_file')
#     search_fields = ('orig_material_file',)


class CategoryAdmin(ModelAdmin):
    model = Category
    menu_label = _('Categories')  # ditch this to use verbose_name_plural from model
    menu_icon = 'group'  # change as required
    menu_order = 251  # will put in 3rd place (000 being 1st, 100 2nd)
    add_to_settings_menu = False  # or True to add your model to the Settings sub-menu
    exclude_from_explorer = False  # or True to exclude pages of this type from Wagtail's explorer view
    list_display = ('title', 'desc')
    search_fields = ('title',)


class MyButtonHelper(ButtonHelper):

    def edit_button(self, pk, classnames_add=None, classnames_exclude=None):
        if classnames_add is None:
            classnames_add = []
        if classnames_exclude is None:
            classnames_exclude = []
        classnames = self.edit_button_classnames + classnames_add
        cn = self.finalise_classname(classnames, classnames_exclude)

        url_name = self.url_helper.get_action_url_name('edit')
        return {
            'url': reverse(url_name, args=[quote(pk)]),
            'label': _('Edit'),
            'classname': cn,
            'title': _('Edit this %s') % self.verbose_name,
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
        if('edit' not in exclude and ph.user_can_inspect_obj(usr, obj)):
            btns.append(
                self.edit_button(pk, classnames_add, classnames_exclude)
            )
        if('delete' not in exclude and ph.user_can_delete_obj(usr, obj)):
            btns.append(
                self.delete_button(pk, classnames_add, classnames_exclude)
            )

        return btns


class ArticleInspectView(InspectView):

    def get_field_display_value(self, field_name, field=None):
        """ Return a display value for a field/attribute """

        # First we check for a 'get_fieldname_display' property/method on
        # the model, and return the value of that, if present.
        val_funct = getattr(self.instance, 'get_%s_display' % field_name, None)
        if val_funct is not None:
            if callable(val_funct):
                return val_funct()
            return val_funct

        # Now let's get the attribute value from the instance itself and see if
        # we can render something useful. raises AttributeError appropriately.
        val = getattr(self.instance, field_name)

        if isinstance(val, models.Manager):
            val = val.all()

        if isinstance(val, models.QuerySet):
            if val.exists():
                return ', '.join(['%s' % obj for obj in val])
            return self.model_admin.get_empty_value_display(field_name)

        # wagtail.images might not be installed
        try:
            from wagtail.images.models import AbstractImage
            if isinstance(val, AbstractImage):
                # Render a rendition of the image
                return self.get_image_field_display(field_name, field)
        except RuntimeError:
            pass

        # wagtail.wagtaildocuments might not be installed
        try:
            from wagtail.documents.models import AbstractDocument
            if isinstance(val, AbstractDocument):
                # Render a link to the document
                return self.get_document_field_display(field_name, field)
        except RuntimeError:
            pass

        # Resort to returning the real value or 'empty value'
        if val or val is False:
            return val
        return self.model_admin.get_empty_value_display(field_name)


class CreateArticleView(ModelFormView):
    page_title = _('New')

    def check_action_permitted(self, user):
        return self.permission_helper.user_can_create(user)

    def get_meta_title(self):
        return _('Create new %s') % self.verbose_name

    def get_page_subtitle(self):
        return capfirst(self.verbose_name)

    def get_template_names(self):
        return self.model_admin.get_create_template()


class EditArticleView(ModelFormView, InstanceSpecificView):
    page_title = _('Editing')

    def check_action_permitted(self, user):
        return self.permission_helper.user_can_edit_obj(user, self.instance)

    def get_meta_title(self):
        return _('Editing %s') % self.verbose_name

    def get_context_data(self, **kwargs):
        context = {
            'user_can_delete': self.permission_helper.user_can_delete_obj(
                self.request.user, self.instance)
        }
        context.update(kwargs)
        return super().get_context_data(**context)

    def get_template_names(self):
        return self.model_admin.get_edit_template()


class RootpageListFilter(AllValuesFieldListFilter):

    def __init__(self, field, request, params, model, model_admin, field_path):
        super().__init__(field, request, params, model, model_admin, field_path)
        self.lookup_choices = SitePage.objects.all().order_by('title')

    def expected_parameters(self):
        return [self.lookup_kwarg, self.lookup_kwarg_isnull]

    def choices(self, changelist):
        yield {
            'selected': self.lookup_val is None and self.lookup_val_isnull is None,
            'query_string': changelist.get_query_string(remove=[self.lookup_kwarg, self.lookup_kwarg_isnull]),
            'display': _('All'),
        }
        for chc in self.lookup_choices:
            val = chc.id
            yield {
                'selected': self.lookup_val == val,
                'query_string': changelist.get_query_string({self.lookup_kwarg: val}, [self.lookup_kwarg_isnull]),
                'display': chc.title,
            }

    def queryset(self, request, queryset):
        if(self.lookup_val):
            rootpage = SitePage.objects.get(pk=self.lookup_val)
            ids = list(rootpage.get_descendants().values_list('id', flat=True))

            return queryset.filter(id__in=ids)

        return queryset


class ArticleAdmin(ModelAdmin):
    model = Article
    menu_label = _('Articles')  # ditch this to use verbose_name_plural from model
    menu_icon = 'media'  # change as required
    menu_order = 252  # will put in 3rd place (000 being 1st, 100 2nd)
    add_to_settings_menu = False  # or True to add your model to the Settings sub-menu
    exclude_from_explorer = False  # or True to exclude pages of this type from Wagtail's explorer view
    list_display = ('title', 'category', 'rootpage', 'created_at')
    search_fields = ('title',)
    list_filter = ('category', ('rootpage_filter', RootpageListFilter),)
    # create_view_class = CreateArticleView
    # create_template_name = 'article/add.html'
    # edit_view_class = EditArticleView
    # edit_template_name = 'article/edit.html'
    inspect_view_enabled = True
    inspect_view_fields = ('title', 'image', 'category', 'body', 'rootpage', 'created_at')
    inspect_template_name = 'article/customized/modeladmin_inspect.html'
    button_helper_class = MyButtonHelper
    inspect_view_class = ArticleInspectView


class BlogContentGeneratorAdminButtonHelper(ButtonHelper):

  def execute_button(self, pk, classnames_add=None, classnames_exclude=None):
    if classnames_add is None:
        classnames_add = []
    if classnames_exclude is None:
        classnames_exclude = []
    classnames = self.edit_button_classnames + classnames_add
    cn = self.finalise_classname(classnames, classnames_exclude)

    return {
      'url': reverse('articles:execute_generating_content', args=[pk]),
      'label': _('Execute'),
      'classname': cn,
      'title': _('Execute generating content immediately.'),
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
    if('edit' not in exclude and ph.user_can_edit_obj(usr, obj) and obj.status == BlogContentGenerator.StatusCode.PENDING):
        btns.append(
            self.edit_button(pk, classnames_add, classnames_exclude)
        )
    if('execute' not in exclude and ph.user_can_edit_obj(usr, obj) and obj.status == BlogContentGenerator.StatusCode.PENDING):
        btns.append(
            self.execute_button(pk, classnames_add, classnames_exclude)
        )
    if('delete' not in exclude and ph.user_can_delete_obj(usr, obj) and obj.status == BlogContentGenerator.StatusCode.PENDING):
        btns.append(
            self.delete_button(pk, classnames_add, classnames_exclude)
        )

    return btns


class BlogContentGeneratorAdmin(ModelAdmin):
    model = BlogContentGenerator
    menu_label = _('Generator')  # ditch this to use verbose_name_plural from model
    menu_icon = 'plus-inverse'  # change as required
    menu_order = 253  # will put in 3rd place (000 being 1st, 100 2nd)
    add_to_settings_menu = False  # or True to add your model to the Settings sub-menu
    exclude_from_explorer = False  # or True to exclude pages of this type from Wagtail's explorer view
    list_display = ('sitepage', 'content_keywords', 'content_themewords', 'quantity', 'status', 'completion')
    list_filter = ('content_keywords', 'content_themewords', 'status')
    search_fields = ('content_keywords', 'content_themewords')
    button_helper_class = BlogContentGeneratorAdminButtonHelper


class LinkEntityAdmin(ModelAdmin):
    model = LinkEntity
    menu_label = _('Link Reference')
    menu_icon = 'link'
    menu_order = 254
    add_to_settings_menu = False
    exclude_from_explorer = False
    list_display = ('text', 'article')
    search_fields = ('text',)


class PromptTemplateAdmin(ModelAdmin):
    model = PromptTemplate
    menu_label = _('Prompt Template')
    menu_icon = 'link'
    menu_order = 255
    add_to_settings_menu = False
    exclude_from_explorer = False
    list_display = ('title', 'prompt_for_headline', 'prompt_for_body')
    search_fields = ('title', 'prompt_for_headline', 'prompt_for_body')

# modeladmin_register(ParagraphAdmin)
modeladmin_register(CategoryAdmin)
modeladmin_register(ArticleAdmin)
modeladmin_register(BlogContentGeneratorAdmin)
modeladmin_register(LinkEntityAdmin)
modeladmin_register(PromptTemplateAdmin)
