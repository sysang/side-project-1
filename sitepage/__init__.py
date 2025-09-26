from django.core.exceptions import ImproperlyConfigured

default_app_config = 'sitepage.apps.AppConfig'

def get_sitepage_model():

    from django.apps import apps
    model_string = 'sitepage.SitePage'
    try:
        return apps.get_model(model_string)
    except LookupError:
        raise ImproperlyConfigured(
            "Model '%s' that has not been installed" % model_string
        )


def validate_autocontent_keywords(value):
  import re
  from django.core.exceptions import ValidationError
  from django.utils.translation import gettext_lazy as _

  p = re.compile(r'^[\w\-\s\;]+$')
  if not p.search(value):
    raise ValidationError(
          _('%(value)s is not valid text string, it must contain only characters of a-z, A-Z, 0-9, space, hyphen, underscore.'),
          params={'value': value},
        )
