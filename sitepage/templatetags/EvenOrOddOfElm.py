from django import template
from django.utils.html import format_html, strip_tags

register = template.Library()


class Counter():
    __instance = None

    @staticmethod
    def getInstance():
        if Counter.__instance is None:
            Counter()
        return Counter.__instance

    def __init__(self):

        if Counter.__instance is not None:
            raise Exception("This class is a singleton!")
        else:
            self.increment = {}
            Counter.__instance = self

    def inc(self, identity, category):
        record = self.increment.get(category, None)

        if not record:
            self.increment[category] = {identity: True}
        elif record.get(identity, None):
            self.increment[category] = {identity: True}
        else:
            self.increment[category][identity] = True

        index = len(self.increment[category].keys())

        return 'even' if index % 2 == 0 else 'odd'


@register.simple_tag(name='even_or_odd_of_elm', takes_context=False)
def even_or_odd_of_elm(identity, block_type, of_series):
    if of_series != "consecutive":
        return of_series

    counter = Counter.getInstance()

    return counter.inc(strip_tags(str(identity)), block_type)
