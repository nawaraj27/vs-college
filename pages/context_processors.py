from django.templatetags.static import static

from .cache_utils import get_fallback_image_map
from .models import (
    AudienceShortcut,
    InstitutionStat,
    FAQItem,
    FooterBottom,
    FooterLink,
    FooterSection,
    NavItem,
    PrimaryCTASet,
    SiteAnnouncement,
    SocialLink,
    ThemeConfiguration,
    UIContent,
    SiteConfiguration,
    UtilityBarItem,
    FloatingWidget,
)

def get_image_with_fallback(original_image, image_type, alt_text=""):
    """
    Triple fallback image system for use in templates
    """
    # First fallback: Original database image
    if original_image and hasattr(original_image, 'url'):
        try:
            return original_image.url
        except:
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
        'favicon': 'img/fallbackimage/fallbackImage.png',
    }
    
    fallback_path = ultimate_fallbacks.get(image_type, 'img/fallbackimage/fallbackImage.png')
    return static(fallback_path)

def site_globals(request):
    """
    Global context processor for footer and site-wide data.
    This makes footer data available on all pages without duplicating code in views.
    """
    # 1. Fetch Site Config (Logo, Name, Phone, etc.)
    site = SiteConfiguration.objects.first()

    # 2. Fetch Global UI Labels
    ui_global = {item.key: item.text for item in UIContent.objects.filter(page='global').only("key", "text")}

    # 3. Fetch Dynamic Footer Sections
    footer_sections = list(
        FooterSection.objects.filter(is_active=True)
        .prefetch_related('items')
        .order_by('display_order')
    )

    # 4. Fetch Active Social Icons
    social_links = list(SocialLink.objects.filter(is_active=True).order_by('order'))

    # 5. Dynamic navigation tree
    nav_items = list(
        NavItem.objects.filter(is_active=True, parent__isnull=True)
        .order_by("order")
        .prefetch_related("children")
    )

    # 6. Global college-specific content blocks
    announcements = list(SiteAnnouncement.objects.filter(is_active=True).order_by("display_order"))
    primary_ctas = list(PrimaryCTASet.objects.filter(is_active=True).order_by("display_order"))
    audience_shortcuts = list(AudienceShortcut.objects.filter(is_active=True).order_by("display_order"))
    campus_stats = list(InstitutionStat.objects.filter(is_active=True).order_by("display_order"))
    faq_items = list(FAQItem.objects.filter(is_active=True).order_by("category", "display_order"))
    
    # 7. Utility bar items
    utility_bar_items = list(UtilityBarItem.objects.filter(is_active=True).order_by("display_order"))
    
    # 8. Floating widgets
    floating_widgets = list(FloatingWidget.objects.filter(home_hero__isnull=False).order_by("order"))

    # 9. Fallback images map (cached separately)
    fallback_images = get_fallback_image_map()

    # 10. Theme configuration
    theme = ThemeConfiguration.objects.first()

    # 11. Footer bottom section
    footer_bottom = FooterBottom.objects.filter(is_active=True).first()

    # 12. Fallback values if site config doesn't exist
    if not site:
        site_data = {
            "site_name": "Educational Institution",
            "site_short_name": "EI",
            "default_meta_description": "Leading higher education institution.",
            "newsletter_action_url": "",
            "affiliation_text": "",
        }
    else:
        site_data = site

    payload = {
        "site": site_data,
        "ui_global": ui_global,
        "footer_sections": footer_sections,
        "social_links": social_links,
        "nav_items": nav_items,
        "theme": theme,
        "announcements": announcements,
        "primary_ctas": primary_ctas,
        "audience_shortcuts": audience_shortcuts,
        "campus_stats": campus_stats,
        "faq_items": faq_items,
        "utility_bar_items": utility_bar_items,
        "floating_widgets": floating_widgets,
        "fallback_images": fallback_images,
        "footer_bottom": footer_bottom,
        "get_image_with_fallback": get_image_with_fallback,
    }
    return payload