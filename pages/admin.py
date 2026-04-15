from django.contrib import admin
import csv
import io
from django import forms
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.urls import path
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
from .models import (
    SiteConfiguration, NavItem, Faculty, Program,
    PageHero, Testimonial, PageSection, HomeHero, FloatingWidget, Partner, AboutSection, UIContent, AdmissionStep, AdmissionDocument,
    AdmissionIntake, ContactInquiry, InstitutionUpdate, NewsletterSubscriber, FooterLink, SocialLink, FallbackImage,
    AboutPageContent, MissionVisionValues, InstitutionVideo, AdmissionPageContent, AdmissionImportantDate, AdmissionQuickLink,
    AdmissionEligibilityCriteria, AdmissionRequiredDocument, AdmissionSectionLabel, ContactPageContent, ContactInfo,
    ContactFormContent, ContactModalMessage, ContactSectionLabel, ThemeConfiguration,
    GalleryPageContent, GalleryCategory, GalleryTag, GalleryItem, GallerySectionLabel, GalleryPage,
    SiteAnnouncement, InstitutionStat, PrimaryCTASet, AudienceShortcut, FAQItem, Semester, Subject, FooterSection, FooterSectionItem,
    FooterBottom, CourseDetailField, UtilityBarItem
)

# Inlines allow editing related data on one screen - Spreadsheet-style editing experience

# Academic Structure Inlines
class ProgramInline(TabularInline):
    model = Program
    extra = 1
    show_change_link = True
    fields = ('title', 'slug', 'summary', 'duration', 'is_featured', 'admission_open', 'is_active', 'display_order')


class SemesterInline(TabularInline):
    model = Semester
    extra = 1
    show_change_link = True
    fields = ('name', 'semester_number', 'description', 'is_active', 'display_order')


class SubjectInline(TabularInline):
    model = Subject
    extra = 1
    show_change_link = True
    fields = ('name', 'code', 'description', 'credits', 'is_active', 'display_order')


class CourseDetailFieldInline(TabularInline):
    model = CourseDetailField
    extra = 1
    fields = ('label', 'value', 'icon_class', 'display_order', 'is_active')

# Home Page Component Inlines
class FloatingWidgetInline(TabularInline):
    model = FloatingWidget
    extra = 1
    fields = ('title', 'description', 'link_url', 'background_color_class', 'order')


class PartnerInline(TabularInline):
    model = Partner
    extra = 1
    fields = ('name', 'website_url', 'is_active', 'display_order')

# About Page Inlines
class AboutSectionInline(TabularInline):
    model = AboutSection
    extra = 1
    fields = ('title', 'subtitle', 'content', 'image', 'order', 'is_active')

# Admission Page Inlines
class AdmissionStepInline(TabularInline):
    model = AdmissionStep
    extra = 1
    fields = ('order', 'title', 'description', 'icon_class', 'is_active')


class AdmissionDocumentInline(TabularInline):
    model = AdmissionDocument
    extra = 1
    fields = ('title', 'category', 'file', 'external_url', 'is_active', 'order')


class AdmissionImportantDateInline(TabularInline):
    model = AdmissionImportantDate
    extra = 1
    fields = ('label', 'date_value', 'is_active', 'order')


class AdmissionQuickLinkInline(TabularInline):
    model = AdmissionQuickLink
    extra = 1
    fields = ('title', 'url', 'category', 'is_download', 'is_external', 'is_active', 'order')


class AdmissionEligibilityCriteriaInline(TabularInline):
    model = AdmissionEligibilityCriteria
    extra = 1
    fields = ('title', 'content', 'is_active', 'order')


class AdmissionRequiredDocumentInline(TabularInline):
    model = AdmissionRequiredDocument
    extra = 1
    fields = ('name', 'is_active', 'order')


class AdmissionSectionLabelInline(TabularInline):
    model = AdmissionSectionLabel
    extra = 1
    fields = ('section_key', 'text', 'is_active')

# Contact Page Inlines
class ContactInfoInline(TabularInline):
    model = ContactInfo
    extra = 1
    fields = ('section_title', 'institution_name', 'address_line1', 'address_line2', 'phone_number', 'phone_label', 'email_address', 'email_label', 'office_hours_title', 'office_days', 'office_time', 'order')


class ContactFormContentInline(TabularInline):
    model = ContactFormContent
    extra = 1
    max_num = 1
    fields = ('form_title', 'form_subtitle', 'name_label', 'name_placeholder', 'email_label', 'email_placeholder', 'phone_label', 'phone_placeholder', 'subject_label', 'subject_placeholder', 'message_label', 'message_placeholder', 'submit_button_text')


class ContactModalMessageInline(TabularInline):
    model = ContactModalMessage
    extra = 1
    max_num = 1
    fields = ('success_title', 'success_message', 'error_title', 'error_message')


class ContactSectionLabelInline(TabularInline):
    model = ContactSectionLabel
    extra = 1
    fields = ('section_key', 'text')

# Footer Management Inlines
class FooterSectionItemInline(TabularInline):
    model = FooterSectionItem
    extra = 1
    show_change_link = True
    fields = ('item_type', 'label', 'content', 'display_order', 'is_active')

# Gallery Inlines
class GalleryItemInline(TabularInline):
    model = GalleryItem
    extra = 1
    show_change_link = True
    fields = ('title', 'media_type', 'caption', 'is_featured', 'is_published', 'display_order')


class GalleryPageInline(TabularInline):
    model = GalleryPage
    extra = 1
    fields = ('title', 'image', 'thumbnail', 'caption', 'description', 'alt_text', 'display_order', 'is_published')

# Navigation Inlines
class NavItemInline(TabularInline):
    model = NavItem
    extra = 1
    fields = ('title', 'url_name', 'order', 'is_active', 'parent')
    fk_name = 'parent'  # Specify the foreign key for self-referencing relationship


class SingletonAdmin(ModelAdmin):
    """Prevent multiple rows for singleton configuration models."""
    def has_add_permission(self, request):
        return self.model.objects.count() == 0


class OrderedStateAdmin(ModelAdmin):
    """Shared admin defaults for content-like models."""

    list_per_page = 25
    actions = ("make_active", "make_inactive")

    @admin.action(description="Mark selected items as active")
    def make_active(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Mark selected items as inactive")
    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)


class PublicationAdmin(ModelAdmin):
    """Shared actions for publish/unpublish workflows."""

    list_per_page = 25
    actions = ("make_published", "make_unpublished")

    @admin.action(description="Publish selected items")
    def make_published(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Unpublish selected items")
    def make_unpublished(self, request, queryset):
        queryset.update(is_published=False)


class NewsletterImportForm(forms.Form):
    csv_file = forms.FileField(help_text="Upload CSV with header: email,name,is_active")

@admin.register(Faculty)
class FacultyAdmin(ModelAdmin):
    list_display = ("name", "program_count", "programs_link", "display_order")
    list_editable = ("display_order",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProgramInline]
    search_fields = ('name', 'description')
    list_filter = ('display_order',)
    ordering = ('display_order',)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(program_count_annotated=Count("programs"))

    def program_count(self, obj):
        return obj.program_count_annotated

    @admin.display(description="Programs")
    def programs_link(self, obj):
        url = f"{reverse('admin:pages_program_changelist')}?faculty__id__exact={obj.id}"
        return format_html('<a href="{}">View programs</a>', url)

@admin.register(NavItem)
class NavItemAdmin(ModelAdmin):
    list_display = ("title", "url_name", "order", "parent", "is_active")
    list_filter = ("parent", "is_active")
    ordering = ("order",)
    search_fields = ('title', 'url_name')
    inlines = [NavItemInline]  # For child navigation items

@admin.register(SiteConfiguration)
class SiteConfigAdmin(SingletonAdmin):
    fieldsets = (
        ('Basic Information', {
            'fields': ('site_name', 'site_short_name', 'logo', 'logo_alt', 'favicon')
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'contact_phone', 'address', 'map_embed_url')
        }),
        ('SEO', {
            'fields': ('default_meta_description', 'footer_text', 'affiliation_text')
        }),
        ('Newsletter', {
            'fields': ('newsletter_action_url',)
        }),
    )
    
    list_display = ('site_name', 'site_short_name', 'contact_email', 'contact_phone')
    search_fields = ('site_name', 'site_short_name')

@admin.register(Program)
class ProgramAdmin(ModelAdmin):
    list_display = ("title", "faculty", "admission_open", "is_featured", "is_active", "semester_count", "display_order")
    list_filter = ("faculty", "admission_open", "is_featured", "is_active")
    search_fields = ("title", "summary", "description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [SemesterInline, CourseDetailFieldInline]
    ordering = ('display_order',)
    list_select_related = ("faculty",)
    actions = ("open_admission", "close_admission")
    fieldsets = (
        ("Program Basics", {"fields": ("faculty", "title", "slug", "summary", "description", "image")}),
        ("Status & Visibility", {"fields": ("duration", "is_featured", "admission_open", "is_active", "display_order")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("faculty").annotate(semester_count_annotated=Count("semesters"))

    @admin.display(description="Semesters")
    def semester_count(self, obj):
        url = f"{reverse('admin:pages_semester_changelist')}?program__id__exact={obj.id}"
        return format_html('<a href="{}">{} semester(s)</a>', url, obj.semester_count_annotated)

    @admin.action(description="Mark selected programs as admission open")
    def open_admission(self, request, queryset):
        queryset.update(admission_open=True)

    @admin.action(description="Mark selected programs as admission closed")
    def close_admission(self, request, queryset):
        queryset.update(admission_open=False)

@admin.register(PageSection)
class PageSectionAdmin(OrderedStateAdmin):
    list_display = ("section_key", "page", "title", "is_active")
    list_filter = ("page", "is_active")
    search_fields = ("title", "section_key")

@admin.register(HomeHero)
class HomeHeroAdmin(ModelAdmin):
    list_display = ("main_title", "top_subtitle")
    inlines = [FloatingWidgetInline, PartnerInline]
    fieldsets = (
        ("Hero Content", {"fields": ("top_subtitle", "main_title", "background_image")}),
        ("Primary CTA", {"fields": ("button_1_text", "button_1_url")}),
        ("Secondary CTA", {"fields": ("button_2_text", "button_2_url")}),
    )

@admin.register(PageHero)
class PageHeroAdmin(OrderedStateAdmin):
    list_display = ("page_name", "title", "is_active")
    list_filter = ("page_name", "is_active")
    search_fields = ("title", "page_name")

@admin.register(Testimonial)
class TestimonialAdmin(PublicationAdmin):
    list_display = ("author_name", "role_or_program", "is_published", "display_order")
    list_filter = ("is_published",)
    search_fields = ("author_name", "role_or_program")
    ordering = ("display_order",)

@admin.register(FloatingWidget)
class FloatingWidgetAdmin(ModelAdmin):
    list_display = ("title", "home_hero", "order", "background_color_class")
    list_filter = ("background_color_class", "home_hero")
    ordering = ("order",)

@admin.register(Partner)
class PartnerAdmin(ModelAdmin):
    list_display = ("name", "home_hero", "is_active")
    list_filter = ("is_active", "home_hero")
    search_fields = ("name",)

@admin.register(AboutSection)
class AboutSectionAdmin(ModelAdmin):
    list_display = ("title", "about_content", "order", "is_active")
    list_filter = ("is_active", "about_content")
    ordering = ("order",)

@admin.register(UIContent)
class UIContentAdmin(ModelAdmin):
    list_display = ('key', 'page', 'text')
    list_filter = ('page',)
    search_fields = ('key', 'text')
    ordering = ("page", "key")

@admin.register(AdmissionStep)
class AdmissionStepAdmin(OrderedStateAdmin):
    list_display = ('order', 'title', 'is_active')
    list_filter = ("is_active",)
    ordering = ('order',)

@admin.register(AdmissionDocument)
class AdmissionDocumentAdmin(ModelAdmin):
    list_display = ('title', 'category', 'is_active', 'order')
    list_filter = ('category', 'is_active')
    ordering = ('order',)

@admin.register(AdmissionIntake)
class AdmissionIntakeAdmin(ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title',)

@admin.register(ContactInquiry)
class ContactInquiryAdmin(ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at', 'is_resolved')
    list_filter = ('is_resolved', 'created_at')
    search_fields = ('name', 'email', 'subject')
    ordering = ('-created_at',)
    readonly_fields = ("created_at",)
    actions = ("mark_resolved", "mark_unresolved")

    @admin.action(description="Mark selected inquiries as resolved")
    def mark_resolved(self, request, queryset):
        queryset.update(is_resolved=True)

    @admin.action(description="Mark selected inquiries as unresolved")
    def mark_unresolved(self, request, queryset):
        queryset.update(is_resolved=False)

@admin.register(InstitutionUpdate)
class InstitutionUpdateAdmin(PublicationAdmin):
    list_display = ('title', 'is_published', 'featured', 'created_at')
    list_filter = ('is_published', 'featured', 'created_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {"slug": ("title",)}
    ordering = ('-created_at',)
    readonly_fields = ("created_at",)

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(OrderedStateAdmin):
    list_display = ('email', 'name', 'is_active', 'subscribed_at')
    list_filter = ('is_active', 'subscribed_at')
    search_fields = ('email', 'name')
    ordering = ('-subscribed_at',)
    change_list_template = "admin/pages/newslettersubscriber/change_list.html"
    actions = ("make_active", "make_inactive", "export_selected_to_csv")

    @admin.action(description="Export selected subscribers to CSV")
    def export_selected_to_csv(self, request, queryset):
        return self._export_queryset_as_csv(queryset, filename="newsletter_subscribers_selected.csv")

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("export-all/", self.admin_site.admin_view(self.export_all_csv_view), name="pages_newslettersubscriber_export_all"),
            path("import-csv/", self.admin_site.admin_view(self.import_csv_view), name="pages_newslettersubscriber_import_csv"),
        ]
        return custom_urls + urls

    def export_all_csv_view(self, request):
        queryset = NewsletterSubscriber.objects.all().order_by("-subscribed_at")
        return self._export_queryset_as_csv(queryset, filename="newsletter_subscribers_all.csv")

    def import_csv_view(self, request):
        if request.method == "POST":
            form = NewsletterImportForm(request.POST, request.FILES)
            if form.is_valid():
                file_obj = form.cleaned_data["csv_file"]
                decoded = file_obj.read().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(decoded))

                created_count = 0
                updated_count = 0

                for row in reader:
                    email = (row.get("email") or "").strip().lower()
                    if not email:
                        continue
                    name = (row.get("name") or "").strip()
                    is_active_raw = (row.get("is_active") or "true").strip().lower()
                    is_active = is_active_raw in ("1", "true", "yes", "on")

                    obj, created = NewsletterSubscriber.objects.update_or_create(
                        email=email,
                        defaults={"name": name, "is_active": is_active},
                    )
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

                self.message_user(
                    request,
                    f"Import complete. Created: {created_count}, Updated: {updated_count}",
                )
                return redirect("admin:pages_newslettersubscriber_changelist")
        else:
            form = NewsletterImportForm()

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "form": form,
            "title": "Import newsletter subscribers from CSV",
        }
        return render(request, "admin/pages/newslettersubscriber/import_csv.html", context)

    def _export_queryset_as_csv(self, queryset, filename):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        writer = csv.writer(response)
        writer.writerow(["email", "name", "is_active", "subscribed_at"])
        for obj in queryset.iterator():
            writer.writerow([obj.email, obj.name, obj.is_active, obj.subscribed_at.isoformat()])
        return response

@admin.register(FooterLink)
class FooterLinkAdmin(OrderedStateAdmin):
    list_display = ('category', 'title', 'url_name', 'order', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'url_name')
    ordering = ('category', 'order')

@admin.register(SocialLink)
class SocialLinkAdmin(OrderedStateAdmin):
    list_display = ("name", "url", "is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("name", "url")
    ordering = ("order",)

@admin.register(FooterSection)
class FooterSectionAdmin(ModelAdmin):
    list_display = ("title", "display_order", "is_active", "items_link")
    list_filter = ("is_active",)
    search_fields = ("title",)
    ordering = ("display_order",)
    inlines = [FooterSectionItemInline]

    @admin.display(description="Items")
    def items_link(self, obj):
        url = f"{reverse('admin:pages_footersectionitem_changelist')}?section__id__exact={obj.id}"
        return format_html('<a href="{}">View items</a>', url)

@admin.register(FooterSectionItem)
class FooterSectionItemAdmin(ModelAdmin):
    list_display = ("section", "label", "item_type", "display_order", "is_active")
    list_filter = ("item_type", "is_active", "section")
    search_fields = ("label", "content")
    ordering = ("section", "display_order")
    list_select_related = ("section",)

@admin.register(FallbackImage)
class FallbackImageAdmin(OrderedStateAdmin):
    list_display = ('image_type', 'fallback_path', 'is_active', 'created_at')
    list_filter = ('image_type', 'is_active')
    search_fields = ('image_type', 'fallback_path')
    list_editable = ('is_active',)


@admin.register(ThemeConfiguration)
class ThemeConfigurationAdmin(SingletonAdmin):
    list_display = ("theme_name", "primary_color", "secondary_color", "accent_color")
    fieldsets = (
        ("Theme Identity", {"fields": ("theme_name", "body_class")}),
        ("Color Palette", {"fields": ("primary_color", "secondary_color", "accent_color")}),
        ("Custom CSS", {"fields": ("custom_css",)}),
    )


@admin.register(AboutPageContent)
class AboutPageContentAdmin(SingletonAdmin):
    list_display = ("welcome_title",)
    inlines = [AboutSectionInline]
    fieldsets = (
        ("Hero Text", {"fields": ("welcome_title",)}),
        ("Body Content", {"fields": ("welcome_paragraph1", "welcome_paragraph2")}),
        ("Media", {"fields": ("welcome_image",)}),
    )


@admin.register(MissionVisionValues)
class MissionVisionValuesAdmin(SingletonAdmin):
    list_display = ("section_title", "mission_title", "vision_title", "values_title")


@admin.register(InstitutionVideo)
class InstitutionVideoAdmin(SingletonAdmin):
    list_display = ("section_title", "video_title")


@admin.register(AdmissionPageContent)
class AdmissionPageContentAdmin(SingletonAdmin):
    list_display = ("page_title",)
    inlines = [
        AdmissionStepInline,
        AdmissionDocumentInline,
        AdmissionImportantDateInline,
        AdmissionQuickLinkInline,
        AdmissionEligibilityCriteriaInline,
        AdmissionRequiredDocumentInline,
        AdmissionSectionLabelInline,
    ]
    fieldsets = (
        ("Header", {"fields": ("page_title", "page_subtitle")}),
    )


@admin.register(AdmissionImportantDate)
class AdmissionImportantDateAdmin(OrderedStateAdmin):
    list_display = ("label", "page_content", "date_value", "is_active", "order")
    list_filter = ("is_active", "page_content")
    ordering = ("order",)
    list_select_related = ("page_content",)


@admin.register(AdmissionQuickLink)
class AdmissionQuickLinkAdmin(OrderedStateAdmin):
    list_display = ("title", "page_content", "category", "is_download", "is_external", "is_active", "order")
    list_filter = ("page_content", "category", "is_download", "is_external", "is_active")
    search_fields = ("title", "url")
    ordering = ("category", "order")
    list_select_related = ("page_content",)


@admin.register(AdmissionEligibilityCriteria)
class AdmissionEligibilityCriteriaAdmin(OrderedStateAdmin):
    list_display = ("title", "page_content", "is_active", "order")
    list_filter = ("is_active", "page_content")
    ordering = ("order",)
    list_select_related = ("page_content",)


@admin.register(AdmissionRequiredDocument)
class AdmissionRequiredDocumentAdmin(OrderedStateAdmin):
    list_display = ("name", "page_content", "is_active", "order")
    list_filter = ("is_active", "page_content")
    ordering = ("order",)
    list_select_related = ("page_content",)


@admin.register(AdmissionSectionLabel)
class AdmissionSectionLabelAdmin(OrderedStateAdmin):
    list_display = ("section_key", "page_content", "text", "is_active")
    list_filter = ("is_active", "page_content")
    search_fields = ("section_key", "text")


@admin.register(ContactPageContent)
class ContactPageContentAdmin(SingletonAdmin):
    list_display = ("main_title",)
    inlines = [ContactInfoInline, ContactFormContentInline, ContactModalMessageInline, ContactSectionLabelInline]
    fieldsets = (
        ("Header", {"fields": ("main_title", "main_subtitle")}),
    )


@admin.register(ContactInfo)
class ContactInfoAdmin(ModelAdmin):
    list_display = ("section_title", "page_content", "phone_number", "email_address", "order")
    search_fields = ("section_title", "institution_name", "email_address", "phone_number")
    ordering = ("order",)
    list_select_related = ("page_content",)


@admin.register(ContactFormContent)
class ContactFormContentAdmin(ModelAdmin):
    list_display = ("form_title", "page_content", "submit_button_text")
    list_filter = ("page_content",)
    list_select_related = ("page_content",)


@admin.register(ContactModalMessage)
class ContactModalMessageAdmin(ModelAdmin):
    list_display = ("success_title", "page_content", "error_title")
    list_filter = ("page_content",)
    list_select_related = ("page_content",)


@admin.register(ContactSectionLabel)
class ContactSectionLabelAdmin(ModelAdmin):
    list_display = ("section_key", "page_content", "text")
    search_fields = ("section_key", "text")
    list_select_related = ("page_content",)


@admin.register(GalleryPageContent)
class GalleryPageContentAdmin(SingletonAdmin):
    list_display = ("page_title", "filter_label", "cta_title")


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(OrderedStateAdmin):
    list_display = ("name", "display_order", "is_active", "item_count")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [GalleryItemInline]
    ordering = ("display_order", "name")
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(item_count_annotated=Count("items"))
    
    def item_count(self, obj):
        return obj.item_count_annotated


@admin.register(GalleryTag)
class GalleryTagAdmin(ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(GallerySectionLabel)
class GallerySectionLabelAdmin(ModelAdmin):
    list_display = ("section_key", "text")
    search_fields = ("section_key", "text")
    ordering = ("section_key",)


@admin.register(GalleryItem)
class GalleryItemAdmin(PublicationAdmin):
    list_display = ("title", "category", "media_type", "is_featured", "is_published", "display_order")
    list_filter = ("media_type", "is_featured", "is_published", "category")
    search_fields = ("title", "caption", "description", "alt_text")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("tags",)
    inlines = [GalleryPageInline]
    ordering = ("display_order", "-event_date", "-created_at")
    list_select_related = ("category",)
    readonly_fields = ("created_at",)
    fieldsets = (
        ("Content", {"fields": ("title", "slug", "category", "media_type", "caption", "description", "alt_text")}),
        ("Media", {"fields": ("cover_image", "youtube_embed_url", "youtube_watch_url")}),
        ("Relations", {"fields": ("tags", "related_galleries")}),
        ("Visibility", {"fields": ("event_date", "is_featured", "is_published", "display_order", "created_at")}),
    )


@admin.register(SiteAnnouncement)
class SiteAnnouncementAdmin(OrderedStateAdmin):
    list_display = ("label", "text", "is_important", "is_active", "display_order")
    list_filter = ("is_important", "is_active")
    search_fields = ("label", "text", "url_name")
    ordering = ("display_order",)


@admin.register(InstitutionStat)
class InstitutionStatAdmin(OrderedStateAdmin):
    list_display = ("title", "value", "is_active", "display_order")
    list_filter = ("is_active",)
    search_fields = ("title", "value")
    ordering = ("display_order",)


@admin.register(PrimaryCTASet)
class PrimaryCTASetAdmin(OrderedStateAdmin):
    list_display = ("title", "cta_type", "url_name", "is_active", "display_order")
    list_filter = ("cta_type", "is_active")
    search_fields = ("title", "url_name")
    ordering = ("display_order",)


@admin.register(AudienceShortcut)
class AudienceShortcutAdmin(OrderedStateAdmin):
    list_display = ("audience_type", "title", "url_name", "is_active", "display_order")
    list_filter = ("audience_type", "is_active")
    search_fields = ("audience_type", "title", "url_name")
    ordering = ("display_order",)


@admin.register(FAQItem)
class FAQItemAdmin(OrderedStateAdmin):
    list_display = ("category", "question", "is_active", "display_order")
    list_filter = ("category", "is_active")
    search_fields = ("category", "question", "answer")
    ordering = ("category", "display_order")


@admin.register(Semester)
class SemesterAdmin(ModelAdmin):
    list_display = ("name", "program", "semester_number", "subject_count", "display_order", "is_active")
    list_filter = ("program", "is_active")
    search_fields = ("name", "description")
    ordering = ("program", "display_order", "semester_number")
    inlines = [SubjectInline]
    list_select_related = ("program",)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("program").annotate(subject_count_annotated=Count("subjects"))

    @admin.display(description="Subjects")
    def subject_count(self, obj):
        url = f"{reverse('admin:pages_subject_changelist')}?semester__id__exact={obj.id}"
        return format_html('<a href="{}">{} subject(s)</a>', url, obj.subject_count_annotated)


@admin.register(Subject)
class SubjectAdmin(ModelAdmin):
    list_display = ("name", "code", "semester", "credits", "is_active", "display_order")
    list_filter = ("semester", "is_active")
    search_fields = ("name", "code", "description")
    ordering = ("semester", "display_order", "code")
    list_select_related = ("semester", "semester__program")


@admin.register(CourseDetailField)
class CourseDetailFieldAdmin(ModelAdmin):
    list_display = ("label", "value", "program", "display_order", "is_active")
    list_filter = ("program", "is_active")
    search_fields = ("label", "value")
    ordering = ("program", "display_order")
    list_select_related = ("program",)


@admin.register(FooterBottom)
class FooterBottomAdmin(SingletonAdmin):
    list_display = ("copyright_text", "show_social_links", "is_active")
    fieldsets = (
        ("Content", {"fields": ("copyright_text", "show_social_links", "is_active")}),
    )


@admin.register(GalleryPage)
class GalleryPageAdmin(ModelAdmin):
    list_display = ("title", "gallery_item", "display_order", "is_published", "created_at")
    list_filter = ("is_published", "gallery_item")
    search_fields = ("title", "caption", "description")
    ordering = ("gallery_item", "display_order", "created_at")
    raw_id_fields = ("gallery_item",)
    list_select_related = ("gallery_item",)


@admin.register(UtilityBarItem)
class UtilityBarItemAdmin(OrderedStateAdmin):
    list_display = ("label", "item_type", "value", "icon_class", "is_active", "display_order")
    list_filter = ("item_type", "is_active")
    search_fields = ("label", "value", "url")
    ordering = ("display_order",)