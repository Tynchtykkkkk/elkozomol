from django import template

register = template.Library()


@register.filter
def get(mapping, key):
    try:
        return mapping.get(key, key)
    except AttributeError:
        return key


@register.filter
def icon(cats, key):
    return cats.get(key, {}).get("icon", "📌")


@register.filter
def color(cats, key):
    return cats.get(key, {}).get("color", "#64748b")
