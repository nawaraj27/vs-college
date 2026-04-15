from django import template
from django.templatetags.static import static
from pages.cache_utils import get_fallback_image_map

register = template.Library()

@register.simple_tag
def get_image_with_fallback(original_image, image_type, alt_text=""):
    """
    Triple fallback image system:
    1. Original database image
    2. Fallback image from database (path stored in FallbackImage model)
    3. Ultimate fallback from static/fallbackimage/fallbackImage.png
    
    Usage: {% get_image_with_fallback program.image 'course' program.title %}
    """
    # First fallback: Original database image
    if original_image and original_image.name:
        try:
            return original_image.url
        except (ValueError, OSError):
            pass
    
    # Second fallback: Fallback image from database
    fallback_path = get_fallback_image_map().get(image_type)
    if fallback_path:
        return static(fallback_path)
    
    # Third fallback: Ultimate fallback from static/fallbackimage/
    ultimate_fallbacks = {
        'faculty': 'img/fallbackimage/faculty-default.jpg',
        'course': 'img/fallbackimage/course-default.jpg',
        'testimonial': 'img/fallbackimage/testimonial-default.jpg',
        'partner': 'img/fallbackimage/partner-default.jpg',
        'event': 'img/fallbackimage/event-default.jpg',
        'hero': 'img/fallbackimage/hero-default.jpg',
        'about': 'img/fallbackimage/fallbackImage.png',
        'logo': 'img/fallbackimage/fallbackImage.png',
        'favicon': 'img/fallbackimage/fallbackImage.png',
    }
    return static(ultimate_fallbacks.get(image_type, 'img/fallbackimage/fallbackImage.png'))

@register.filter
def image_fallback(original_image, image_type):
    """
    Triple fallback image system for use in templates
    1. Original database image
    2. Fallback image from database (path stored in FallbackImage model)
    3. Ultimate fallback from static/fallbackimage/fallbackImage.png
    
    Usage: {{ program.image|image_fallback:'course' }}
    """
    # First fallback: Original database image
    if original_image and hasattr(original_image, 'url'):
        try:
            return original_image.url
        except (ValueError, OSError):
            pass
    
    # Second fallback: Fallback image from database
    fallback_path = get_fallback_image_map().get(image_type)
    if fallback_path:
        return static(fallback_path)
    
    # Third fallback: Ultimate fallback from static/fallbackimage/fallbackImage.png
    return static("img/fallbackimage/fallbackImage.png")

@register.simple_tag
def get_bg_image_with_fallback(original_image, image_type):
    """
    Triple fallback for background images (returns CSS-friendly path)
    """
    image_url = get_image_with_fallback(original_image, image_type)
    return f"url('{image_url}')"
