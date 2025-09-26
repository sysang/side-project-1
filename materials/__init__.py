from django.core.exceptions import ImproperlyConfigured


default_app_config = 'materials.apps.MaterialsAppConfig'

def get_document_model():

    from django.apps import apps
    model_string = 'materials.Material'
    try:
        return apps.get_model(model_string)
    except LookupError:
        raise ImproperlyConfigured(
            "Model '%s' that has not been installed" % model_string
        )
