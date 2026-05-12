from django import template

register = template.Library()


@register.filter
def get_item(d, key):
    if not isinstance(d, dict):
        return None
    return d.get(str(key))


@register.filter
def in_list(value, the_list):
    if not the_list:
        return False
    return str(value) in [str(x) for x in the_list]
