from django import template
from django.urls import NoReverseMatch, reverse

register = template.Library()


@register.simple_tag
def resolve_nav_url(url_name):
    if not url_name:
        return "#"
    if "/" in url_name:
        return url_name
    try:
        return reverse(url_name)
    except NoReverseMatch:
        return url_name
