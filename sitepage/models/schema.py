from django.db import models

from wagtailschemaorg.models import BaseLDSetting
from wagtailschemaorg.registry import register_site_thing
from wagtailschemaorg.utils import extend

from wagtail.contrib.settings.models import register_setting


@register_setting
@register_site_thing
class RoofingServiceSchemaorg(BaseLDSetting):
    """Reference: https://schema.org/Service"""
    areaServed_GeoShape_addressCountry = models.CharField(
            max_length=15,
            default='NL',
            help_text="Of addressCountry property of GeoShape type, https://schema.org/GeoShape, \
                    reference options by https://en.wikipedia.org/wiki/ISO_3166-1_alpha-2",
        )
    audience_Audience_type = models.CharField(
        max_length=100,
        default='house owners',
        help_text='Of audienceType property of Audience type, https://schema.org/Audience.'
        )
    availableChannel_ServiceChannel_url = models.CharField(
        max_length=255,
        help_text='Of serviceUrl property of ServiceChannel, https://schema.org/ServiceChannel.'
        )
    category_Thing_name = models.CharField(
        max_length=255,
        default='House Roof',
        help_text='Of name property of Thing type, https://schema.org/Thing.'
        )
    broker_LocalBusiness_name = models.CharField(
        max_length=256,
        help_text='Of name property of LocalBusiness type, https://schema.org/LocalBusiness.'
        )
    offers_businessFunction_names = models.CharField(
        max_length=256,
        default='ConstructionInstallation|Maintain',
        help_text='Of name property of BusinessFunction type as instance of property of Offer type, https://schema.org/Offer. \
        List of names separated by | symbol, e.g: ConstructionInstallation|Maintain'
        )

    def ld_entity(self):
        data = {
            '@type': 'Service',
            'areaServed': {
                '@type': 'GeoShape',
                'addressCountry': self.areaServed_GeoShape_addressCountry,
                },
            'audience': {
                '@type': 'Audience',
                'audienceType': self.audience_Audience_type,
                'geographicArea': {
                    '@type': 'AdministrativeArea',
                    'geo': {
                        '@type': 'GeoShape',
                        'addressCountry': self.areaServed_GeoShape_addressCountry,
                        }
                    }
                },
            'availableChannel': {
                '@type': 'ServiceChannel',
                'serviceUrl': self.availableChannel_ServiceChannel_url
                },
            'category': {
                '@type': 'Thing',
                'name': self.category_Thing_name,
                },
            'broker': {
                '@type': 'Organization',
                'name': self.broker_LocalBusiness_name
                }
            }

        business_functions = self.offers_businessFunction_names.split('|')
        offers = []
        if len(business_functions):
            for f in business_functions:
                offers.append({
                    '@type': 'Offer',
                    'businessFunction': {
                        '@type': 'BusinessFunction',
                        'name': f.lower().capitalize()
                        }
                    })
        data['offers'] = offers

        return extend(super().ld_entity(), data)
