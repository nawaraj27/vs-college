from django.db.models import Q
from django.shortcuts import render
from django.urls import reverse
from django.apps import apps

from .models import (
    AboutPageContent,
    AboutSection,
    AdmissionStep,
    AdmissionDocument,
    AdmissionEligibilityCriteria,
    AdmissionImportantDate,
    AdmissionPageContent,
    AdmissionQuickLink,
    AdmissionRequiredDocument,
    AdmissionSectionLabel,
    ContactFormContent,
    ContactInfo,
    ContactModalMessage,
    ContactPageContent,
    ContactSectionLabel,
    Faculty,
    FallbackImage,
    HomeHero,
    PageHero,
    Partner,
    Program,
    Semester,
    Subject,
    SiteConfiguration,
    Testimonial,
    UIContent,
    InstitutionUpdate,
    NewsletterSubscriber,
    ContactInquiry,
    FooterLink,
    FooterSection,
    FooterSectionItem,
    SocialLink,
    MissionVisionValues,
    InstitutionVideo,
    ThemeConfiguration,
    NavItem,
    PageSection,
    FloatingWidget,
    GalleryCategory,
    GalleryTag,
    GalleryItem,
    GalleryPageContent,
)


def _admin_changelist(model):
    return reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist")


def _admin_singleton_fix_url(model):
    obj = model.objects.first()
    if obj:
        return reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_change", args=[obj.pk])
    return reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_add")


def _get_all_pages_models():
    """Dynamically get all available pages models"""
    return [model for model in apps.get_models() if model._meta.app_label == 'pages']


def _get_model_fields(model):
    """Get all fields for a model, excluding auto fields and many-to-many"""
    fields = []
    for field in model._meta.get_fields():
        # Skip auto fields, many-to-many, and reverse relations
        if not field.auto_created and not field.many_to_many and not field.one_to_many:
            fields.append(field)
    return fields


def _check_missing_images(model):
    """Check for missing image fields in a model"""
    missing = []
    try:
        fields = _get_model_fields(model)
        for field in fields:
            if field.get_internal_type() in ['ImageField', 'FileField']:
                field_name = field.name
                missing_count = model.objects.filter(
                    Q(**{f"{field_name}": ""}) | Q(**{f"{field_name}__isnull": True})
                ).count()
                if missing_count > 0:
                    missing.append({
                        "label": f"{model._meta.verbose_name} {field.verbose_name}",
                        "missing_count": missing_count,
                        "fix_url": _admin_changelist(model)
                    })
    except Exception:
        pass  # Skip models that don't exist or have issues
    return missing


def _check_empty_fields(model):
    """Check for empty text/char fields in a model"""
    empty = []
    try:
        fields = _get_model_fields(model)
        for field in fields:
            if field.get_internal_type() in ['CharField', 'TextField', 'EmailField', 'URLField']:
                field_name = field.name
                empty_count = model.objects.filter(
                    Q(**{f"{field_name}": ""}) | Q(**{f"{field_name}__isnull": True})
                ).count()
                if empty_count > 0:
                    empty.append({
                        "label": f"{model._meta.verbose_name} {field.verbose_name}",
                        "count": empty_count,
                        "fix_url": _admin_changelist(model)
                    })
    except Exception:
        pass
    return empty


def _check_foreign_key_nulls(model):
    """Check for null foreign key relationships"""
    null_relations = []
    try:
        fields = _get_model_fields(model)
        for field in fields:
            if field.get_internal_type() in ['ForeignKey']:
                field_name = field.name
                null_count = model.objects.filter(**{f"{field_name}__isnull": True}).count()
                if null_count > 0:
                    null_relations.append({
                        "label": f"{model._meta.verbose_name} without {field.verbose_name}",
                        "count": null_count,
                        "fix_url": _admin_changelist(model)
                    })
    except Exception:
        pass
    return null_relations


def content_health_dashboard(request):
    # Get all available models dynamically
    all_models = _get_all_pages_models()
    
    # Dynamic missing images checks
    missing_images = []
    for model in all_models:
        missing_images.extend(_check_missing_images(model))
    
    # Dynamic empty fields checks
    empty_labels = []
    for model in all_models:
        empty_labels.extend(_check_empty_fields(model))
    
    # Dynamic foreign key null checks
    unlinked_records = []
    for model in all_models:
        unlinked_records.extend(_check_foreign_key_nulls(model))
    
    # Enhanced singleton configuration checks (models that should have exactly one record)
    singleton_models = [
        SiteConfiguration, ThemeConfiguration, HomeHero, AboutPageContent,
        MissionVisionValues, InstitutionVideo, AdmissionPageContent, ContactPageContent,
        GalleryPageContent
    ]
    singleton_health = []
    for model in singleton_models:
        try:
            exists = model.objects.exists()
            singleton_health.append({
                "label": model._meta.verbose_name,
                "ok": exists,
                "fix_url": _admin_singleton_fix_url(model)
            })
        except Exception:
            pass
    
    # Dynamic data integrity checks
    data_integrity = []
    for model in all_models:
        try:
            # Check for missing slugs on models that have slug fields
            fields = _get_model_fields(model)
            for field in fields:
                if field.name == 'slug':
                    missing_slugs = model.objects.filter(
                        Q(slug="") | Q(slug__isnull=True)
                    ).count()
                    if missing_slugs > 0:
                        data_integrity.append({
                            "label": f"{model._meta.verbose_name} without slug",
                            "count": missing_slugs,
                            "fix_url": _admin_changelist(model)
                        })
        except Exception:
            pass
    
    # Dynamic performance checks
    performance_checks = []
    for model in all_models:
        try:
            # Count active records if model has is_active field
            if hasattr(model, 'is_active'):
                active_count = model.objects.filter(is_active=True).count()
                performance_checks.append({
                    "label": f"Active {model._meta.verbose_name_plural}",
                    "count": active_count,
                    "fix_url": _admin_changelist(model)
                })
            
            # Count published records if model has is_published field
            if hasattr(model, 'is_published'):
                published_count = model.objects.filter(is_published=True).count()
                performance_checks.append({
                    "label": f"Published {model._meta.verbose_name_plural}",
                    "count": published_count,
                    "fix_url": _admin_changelist(model)
                })
            
            # Total count for all models
            total_count = model.objects.count()
            performance_checks.append({
                "label": f"Total {model._meta.verbose_name_plural}",
                "count": total_count,
                "fix_url": _admin_changelist(model)
            })
        except Exception:
            pass
    
    # Dynamic model navigation structure
    model_navigation = [
        {
            "category": "Core Configuration",
            "models": [
                {"name": "Site Configuration", "model": SiteConfiguration, "description": "Global site settings, logos, contact info"},
                {"name": "Theme Configuration", "model": ThemeConfiguration, "description": "Colors, styling, custom CSS"},
            ]
        },
        {
            "category": "Navigation & Footer",
            "models": [
                {"name": "Navigation Items", "model": NavItem, "description": "Menu navigation structure"},
                {"name": "Footer Sections", "model": FooterSection, "description": "Dynamic footer sections and content"},
                {"name": "Footer Section Items", "model": FooterSectionItem, "description": "Individual footer content items"},
                {"name": "Social Links", "model": SocialLink, "description": "Social media links"},
            ]
        },
        {
            "category": "Academic Content",
            "models": [
                {"name": "Faculty", "model": Faculty, "description": "Academic departments and faculty members"},
                {"name": "Programs", "model": Program, "description": "Academic programs and courses"},
                {"name": "Semesters", "model": Semester, "description": "Course curriculum and syllabus structure"},
            ]
        },
        {
            "category": "Page Content",
            "models": [
                {"name": "Page Heroes", "model": PageHero, "description": "Page banner images and titles"},
                {"name": "Home Hero", "model": HomeHero, "description": "Homepage main banner"},
                {"name": "Floating Widgets", "model": FloatingWidget, "description": "Homepage feature boxes"},
                {"name": "Page Sections", "model": PageSection, "description": "Static page content blocks"},
                {"name": "UI Content", "model": UIContent, "description": "Labels, placeholders, button text"},
            ]
        },
        {
            "category": "About Page",
            "models": [
                {"name": "About Page Content", "model": AboutPageContent, "description": "About page main content"},
                {"name": "About Sections", "model": AboutSection, "description": "About page content blocks"},
                {"name": "Mission Vision Values", "model": MissionVisionValues, "description": "Mission, vision, values"},
                {"name": "Institution Video", "model": InstitutionVideo, "description": "Campus tour video"},
                {"name": "Testimonials", "model": Testimonial, "description": "Student and alumni testimonials"},
            ]
        },
        {
            "category": "Admission",
            "models": [
                {"name": "Admission Page Content", "model": AdmissionPageContent, "description": "Admission page main content"},
                {"name": "Admission Steps", "model": AdmissionStep, "description": "Application process steps"},
                {"name": "Admission Documents", "model": AdmissionDocument, "description": "Downloadable admission files"},
                {"name": "Admission Important Dates", "model": AdmissionImportantDate, "description": "Academic calendar dates"},
                {"name": "Admission Quick Links", "model": AdmissionQuickLink, "description": "Admission related links"},
                {"name": "Admission Eligibility", "model": AdmissionEligibilityCriteria, "description": "Admission requirements"},
                {"name": "Admission Required Documents", "model": AdmissionRequiredDocument, "description": "Required document list"},
                {"name": "Admission Section Labels", "model": AdmissionSectionLabel, "description": "Section titles and labels"},
            ]
        },
        {
            "category": "News & Engagement",
            "models": [
                {"name": "Institution Updates", "model": InstitutionUpdate, "description": "News and announcements"},
                {"name": "Partners", "model": Partner, "description": "Placement partners and affiliations"},
            ]
        },
        {
            "category": "Gallery",
            "models": [
                {"name": "Gallery Page Content", "model": GalleryPageContent, "description": "Gallery page main content"},
                {"name": "Gallery Categories", "model": GalleryCategory, "description": "Gallery organization categories"},
                {"name": "Gallery Tags", "model": GalleryTag, "description": "Gallery content tags"},
                {"name": "Gallery Items", "model": GalleryItem, "description": "Gallery photos and media"},
            ]
        },
        {
            "category": "Contact & Forms",
            "models": [
                {"name": "Contact Page Content", "model": ContactPageContent, "description": "Contact page main content"},
                {"name": "Contact Info", "model": ContactInfo, "description": "Contact information details"},
                {"name": "Contact Form Content", "model": ContactFormContent, "description": "Contact form labels and placeholders"},
                {"name": "Contact Modal Messages", "model": ContactModalMessage, "description": "Form success/error messages"},
                {"name": "Contact Section Labels", "model": ContactSectionLabel, "description": "Contact page section labels"},
                {"name": "Contact Inquiries", "model": ContactInquiry, "description": "Contact form submissions"},
            ]
        },
        {
            "category": "User Management",
            "models": [
                {"name": "Newsletter Subscribers", "model": NewsletterSubscriber, "description": "Newsletter subscription list"},
            ]
        },
        {
            "category": "System",
            "models": [
                {"name": "Fallback Images", "model": FallbackImage, "description": "Default images for missing content"},
            ]
        },
    ]

    # Add admin URLs and record counts to navigation
    for category in model_navigation:
        for model_info in category["models"]:
            try:
                model_info["admin_url"] = _admin_changelist(model_info["model"])
                model_info["record_count"] = model_info["model"].objects.count()
            except Exception:
                model_info["admin_url"] = "#"
                model_info["record_count"] = 0

    context = {
        "title": "Content Health Dashboard",
        "missing_images": missing_images,
        "unlinked_records": unlinked_records,
        "empty_labels": empty_labels,
        "singleton_health": singleton_health,
        "data_integrity": data_integrity,
        "performance_checks": performance_checks,
        "model_navigation": model_navigation,
        "total_models": len(all_models),
        "total_issues": len(missing_images) + len(unlinked_records) + len(empty_labels),
        "configured_singletons": len([s for s in singleton_health if s["ok"]]),
        "last_updated": "Real-time (Live Database)",
    }
    return render(request, "admin/content_health_dashboard.html", context)
