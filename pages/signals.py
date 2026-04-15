from django.db.models.signals import m2m_changed, post_delete, post_save
from django.dispatch import receiver

from .cache_utils import FALLBACK_CACHE_KEY
from .models import (
    AboutPageContent,
    AboutSection,
    AdmissionDocument,
    AdmissionEligibilityCriteria,
    AdmissionImportantDate,
    AdmissionIntake,
    AdmissionPageContent,
    AdmissionQuickLink,
    AdmissionRequiredDocument,
    AdmissionSectionLabel,
    AdmissionStep,
    AudienceShortcut,
    ContactFormContent,
    ContactInfo,
    ContactInquiry,
    ContactModalMessage,
    ContactPageContent,
    ContactSectionLabel,
    FAQItem,
    Faculty,
    FallbackImage,
    FloatingWidget,
    FooterBottom,
    FooterLink,
    FooterSection,
    FooterSectionItem,
    GalleryCategory,
    GalleryItem,
    GalleryPage,
    GalleryPageContent,
    GallerySectionLabel,
    GalleryTag,
    HomeHero,
    InstitutionStat,
    InstitutionUpdate,
    InstitutionVideo,
    MissionVisionValues,
    NavItem,
    NewsletterSubscriber,
    PageHero,
    PageSection,
    Partner,
    PrimaryCTASet,
    Program,
    Semester,
    SiteAnnouncement,
    SiteConfiguration,
    SocialLink,
    Subject,
    Testimonial,
    ThemeConfiguration,
    UIContent,
    UtilityBarItem,
)


SITE_GLOBALS_CACHE_KEY = "pages:site_globals:v2"


def invalidate_site_cache(**kwargs):
    from django.core.cache import cache

    cache.delete(SITE_GLOBALS_CACHE_KEY)


def invalidate_site_and_fallback_cache(**kwargs):
    from django.core.cache import cache

    cache.delete(SITE_GLOBALS_CACHE_KEY)
    cache.delete(FALLBACK_CACHE_KEY)


SITE_CACHE_MODELS = (
    AboutPageContent,
    AboutSection,
    AdmissionDocument,
    AdmissionEligibilityCriteria,
    AdmissionImportantDate,
    AdmissionIntake,
    AdmissionPageContent,
    AdmissionQuickLink,
    AdmissionRequiredDocument,
    AdmissionSectionLabel,
    AdmissionStep,
    AudienceShortcut,
    ContactFormContent,
    ContactInfo,
    ContactInquiry,
    ContactModalMessage,
    ContactPageContent,
    ContactSectionLabel,
    FAQItem,
    Faculty,
    FloatingWidget,
    FooterBottom,
    FooterLink,
    FooterSection,
    FooterSectionItem,
    GalleryCategory,
    GalleryItem,
    GalleryPage,
    GalleryPageContent,
    GallerySectionLabel,
    GalleryTag,
    HomeHero,
    InstitutionStat,
    InstitutionUpdate,
    InstitutionVideo,
    MissionVisionValues,
    NavItem,
    NewsletterSubscriber,
    PageHero,
    PageSection,
    Partner,
    PrimaryCTASet,
    Program,
    Semester,
    SiteAnnouncement,
    SiteConfiguration,
    SocialLink,
    Subject,
    Testimonial,
    ThemeConfiguration,
    UIContent,
    UtilityBarItem,
)


for model in SITE_CACHE_MODELS:
    post_save.connect(invalidate_site_cache, sender=model, weak=False)
    post_delete.connect(invalidate_site_cache, sender=model, weak=False)


post_save.connect(invalidate_site_and_fallback_cache, sender=FallbackImage, weak=False)
post_delete.connect(invalidate_site_and_fallback_cache, sender=FallbackImage, weak=False)


@receiver(m2m_changed, sender=GalleryItem.tags.through)
@receiver(m2m_changed, sender=GalleryItem.related_galleries.through)
def invalidate_site_cache_on_gallery_relations_change(**kwargs):
    invalidate_site_cache()
