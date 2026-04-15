from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.db.models import Q
from django.db import IntegrityError
from django.core.paginator import Paginator
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import (
    Program, Partner, Testimonial, Faculty,
    PageHero, PageSection, UIContent, NavItem, AdmissionStep, AdmissionDocument,
    AboutPageContent, AboutSection, MissionVisionValues, InstitutionVideo,
    AdmissionPageContent, AdmissionImportantDate, AdmissionQuickLink, 
    AdmissionEligibilityCriteria, AdmissionRequiredDocument, AdmissionSectionLabel,
    ContactPageContent, ContactInfo, ContactFormContent, ContactModalMessage, ContactSectionLabel,
    ContactInquiry, NewsletterSubscriber, GalleryPageContent, GalleryCategory, GalleryTag, GalleryItem,
    CourseDetailField, GallerySectionLabel, Semester, Subject
)
from .services.queries import active_programs_queryset, featured_programs, open_programs

def _get_ui_context(page_name):
    """
    Helper to fetch UI labels and section content for a specific page.
    """
    ui_labels = {item.key: item.text for item in UIContent.objects.filter(page__in=['global', page_name])}
    sections = {s.section_key: s for s in PageSection.objects.filter(page=page_name, is_active=True)}
    hero = PageHero.objects.filter(page_name=page_name, is_active=True).first()
    current_nav = NavItem.objects.filter(url_name=f'pages:{page_name}').first()
    
    return {
        "ui": ui_labels,
        "sections": sections,
        "hero": hero,
        "current_page": current_nav,
    }


def _get_breadcrumb_labels():
    keys = ['home_breadcrumb', 'courses_breadcrumb', 'about_breadcrumb']
    labels = {
        label.section_key: label.text
        for label in ContactSectionLabel.objects.filter(section_key__in=keys).only("section_key", "text")
    }
    labels.setdefault("home_breadcrumb", "Home")
    labels.setdefault("courses_breadcrumb", "Courses")
    labels.setdefault("about_breadcrumb", "About Us")
    return labels

def home(request):
    context = _get_ui_context('home')
    
    # Fetch specific Home components
    context.update({
        "active_nav": "home",
        "widgets": PageSection.objects.filter(page='home', section_key__startswith='widget_').order_by('display_order'),
        "partners": Partner.objects.filter(is_active=True).order_by('display_order'),
        "featured_courses": featured_programs(limit=3),
        "features": PageSection.objects.filter(page='home', section_key__startswith='feature_').order_by('display_order'),
        "home_faculty": Faculty.objects.all().order_by('display_order')[:4],  # Get first 4 faculty members ordered by display_order
    })
    return render(request, "pages/home.html", context)

def about(request):
    context = _get_ui_context('about')
    
    # Get breadcrumb labels
    breadcrumb_labels = _get_breadcrumb_labels()
    breadcrumb_labels.setdefault('about_breadcrumb', 'About Us')
    
    # Get About page specific content
    about_content = AboutPageContent.objects.first()
    mission_vision = MissionVisionValues.objects.first()
    campus_video = InstitutionVideo.objects.first()
    
    context.update({
        "active_nav": "about",
        "testimonials": Testimonial.objects.filter(is_published=True).order_by('display_order'),
        "history_steps": (about_content.sections.filter(is_active=True).order_by("order") if about_content else AboutSection.objects.filter(is_active=True).order_by("order")),
        "about_content": about_content,
        "mission_vision": mission_vision,
        "campus_video": campus_video,
        "breadcrumbs": {
            "home": breadcrumb_labels["home_breadcrumb"],
            "current": breadcrumb_labels.get("about_breadcrumb", "About Us"),
        }
    })
    return render(request, "pages/about_us.html", context)

def courses(request):
    context = _get_ui_context('courses')
    query = request.GET.get('q', '')
    
    programs = active_programs_queryset()
    if query:
        programs = programs.filter(
            Q(title__icontains=query) | Q(faculty__name__icontains=query)
        )
    breadcrumb_labels = _get_breadcrumb_labels()

    context.update({
        "active_nav": "courses",
        "programs": programs,
        "search_query": query,
        "breadcrumbs": {
            "home": breadcrumb_labels["home_breadcrumb"],
            "current": breadcrumb_labels["courses_breadcrumb"],
        }
    })
    return render(request, "pages/courses.html", context)

def course_detail(request, slug):
    course = get_object_or_404(
        Program.objects.select_related("faculty")
        .prefetch_related("detail_fields", "semesters__subjects"),
        slug=slug
    )
    context = _get_ui_context('course_detail')
    
    # Get breadcrumb labels
    breadcrumb_labels = _get_breadcrumb_labels()
    breadcrumb_labels.setdefault('course_detail_breadcrumb', 'Course Details')
    
    # Get dynamic course detail fields for sidebar
    course_fields = course.detail_fields.filter(is_active=True).order_by('display_order')

    # Get semesters and their subjects for this course
    semesters = course.semesters.filter(is_active=True).order_by('semester_number').prefetch_related(
        'subjects'
    )
    
    # Filter subjects to only show active ones
    for semester in semesters:
        semester.active_subjects = semester.subjects.filter(is_active=True)
    
    # Debug: Print semesters data
    print(f"Course: {course.title}")
    print(f"Semesters found: {semesters.count()}")
    for sem in semesters:
        print(f"  {sem.name}: {sem.active_subjects.count()} subjects")

    # Related courses based on same faculty
    related = active_programs_queryset().filter(faculty=course.faculty).exclude(id=course.id).only(
        "id", "title", "slug", "image", "duration", "faculty__name"
    )[:3]

    context.update({
        "active_nav": "courses",
        "course": course,
        "course_fields": course_fields,
        "semesters": semesters,
        "related_courses": related,
        "header_white": True, # For specific design needs
        "breadcrumb_labels": breadcrumb_labels,
        "breadcrumbs": {
            "home": breadcrumb_labels["home_breadcrumb"],
            "courses": breadcrumb_labels["courses_breadcrumb"],
            "current": course.title,
        }
    })
    return render(request, "pages/course_details.html", context)

def admission_open(request):
    context = _get_ui_context('admission_open')
    
    # Get breadcrumb labels
    breadcrumb_labels = _get_breadcrumb_labels()
    breadcrumb_labels.setdefault('admission_open_breadcrumb', 'Admission Open')
    
    # Only show programs currently accepting students
    open_programs_list = open_programs()

    context.update({
        "active_nav": "admission",
        "open_programs": open_programs_list,
        "breadcrumbs": {
            "home": breadcrumb_labels["home_breadcrumb"],
            "current": breadcrumb_labels.get("admission_open_breadcrumb", "Admission Open"),
        }
    })
    return render(request, "pages/admission_open.html", context)

def admission_details(request):
    context = _get_ui_context('admission')
    
    # Get breadcrumb labels
    breadcrumb_labels = _get_breadcrumb_labels()
    breadcrumb_labels.setdefault('admission_breadcrumb', 'Admission')
    
    # Get admission page specific content
    page_content = AdmissionPageContent.objects.first()
    important_dates = AdmissionImportantDate.objects.filter(page_content=page_content, is_active=True) if page_content else AdmissionImportantDate.objects.filter(is_active=True)
    quick_links_general = AdmissionQuickLink.objects.filter(category='general', page_content=page_content, is_active=True) if page_content else AdmissionQuickLink.objects.filter(category='general', is_active=True)
    quick_links_documents = AdmissionQuickLink.objects.filter(category='document', page_content=page_content, is_active=True) if page_content else AdmissionQuickLink.objects.filter(category='document', is_active=True)
    eligibility_criteria = AdmissionEligibilityCriteria.objects.filter(page_content=page_content, is_active=True) if page_content else AdmissionEligibilityCriteria.objects.filter(is_active=True)
    required_documents = AdmissionRequiredDocument.objects.filter(page_content=page_content, is_active=True) if page_content else AdmissionRequiredDocument.objects.filter(is_active=True)
    
    # Get section labels
    section_labels_qs = AdmissionSectionLabel.objects.filter(page_content=page_content, is_active=True) if page_content else AdmissionSectionLabel.objects.filter(is_active=True)
    section_labels = {label.section_key: label.text for label in section_labels_qs}
    
    # Get existing admission steps and documents
    steps = AdmissionStep.objects.filter(page_content=page_content, is_active=True) if page_content else AdmissionStep.objects.filter(is_active=True)
    process_links = AdmissionDocument.objects.filter(category='process', is_active=True, page_content=page_content) if page_content else AdmissionDocument.objects.filter(category='process', is_active=True)
    general_docs = AdmissionDocument.objects.filter(category='docs', is_active=True, page_content=page_content) if page_content else AdmissionDocument.objects.filter(category='docs', is_active=True)
    
    context.update({
        "active_nav": "admission",
        "page_content": page_content,
        "important_dates": important_dates,
        "quick_links_general": quick_links_general,
        "quick_links_documents": quick_links_documents,
        "eligibility_criteria": eligibility_criteria,
        "required_documents": required_documents,
        "section_labels": section_labels,
        "steps": steps,
        "process_links": process_links,
        "general_docs": general_docs,
        "breadcrumbs": {
            "home": breadcrumb_labels["home_breadcrumb"],
            "current": breadcrumb_labels["admission_breadcrumb"],
        }
    })
    return render(request, "pages/admission_details.html", context)

def gallery(request):
    context = _get_ui_context('gallery')
    page_content = GalleryPageContent.objects.first()
    category_slug = request.GET.get("category", "").strip()
    tag_slug = request.GET.get("tag", "").strip()
    query = request.GET.get("q", "").strip()

    categories = GalleryCategory.objects.filter(is_active=True).order_by("display_order", "name")
    tags = GalleryTag.objects.all()

    # Get gallery items (chapters) - these are the main items users click on
    items = (
        GalleryItem.objects.filter(is_published=True, category__is_active=True)
        .select_related("category")
        .prefetch_related("tags", "pages")
        .order_by("display_order", "-event_date", "-created_at")
    )

    if category_slug:
        items = items.filter(category__slug=category_slug)
    if tag_slug:
        items = items.filter(tags__slug=tag_slug)
    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(caption__icontains=query)
            | Q(description__icontains=query)
            | Q(tags__name__icontains=query)
            | Q(category__name__icontains=query)
        ).distinct()

    # Add page count to each item
    for item in items:
        item.page_count = item.pages.filter(is_published=True).count()

    paginator = Paginator(items, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    context.update({
        "active_nav": "gallery",
        "page_content": page_content,
        "categories": categories,
        "tags": tags,
        "gallery_items": page_obj,
        "search_query": query,
        "selected_category": category_slug,
        "selected_tag": tag_slug,
    })
    return render(request, "pages/gallery.html", context)

def gallery_detail(request, item_slug):
    """Gallery item detail page showing all pages (images) for this chapter"""
    context = _get_ui_context('gallery')
    page_content = GalleryPageContent.objects.first()
    
    # Get the gallery item (chapter)
    gallery_item = get_object_or_404(GalleryItem, slug=item_slug, is_published=True)
    
    # Get all pages (images) for this gallery item
    pages = (
        gallery_item.pages.filter(is_published=True)
        .order_by("display_order", "created_at")
    )
    
    # Get related galleries from the field (if set) or fallback to same category
    if gallery_item.related_galleries.exists():
        related_galleries = gallery_item.related_galleries.filter(is_published=True)[:6]
    else:
        related_galleries = (
            GalleryItem.objects.filter(
                category=gallery_item.category,
                is_published=True
            ).exclude(id=gallery_item.id)[:6]
        )
    
    # Get gallery section labels
    section_labels = {
        label.section_key: label.text
        for label in GallerySectionLabel.objects.filter(
            section_key__in=['related_galleries_title', 'no_related_galleries']
        )
    }
    section_labels.setdefault('related_galleries_title', 'Related Galleries')
    section_labels.setdefault('no_related_galleries', 'No related galleries found.')
    
    # Pagination for pages
    paginator = Paginator(pages, 12)  # 12 pages per image grid
    page_obj = paginator.get_page(request.GET.get("page"))
    
    context.update({
        "active_nav": "gallery",
        "page_content": page_content,
        "gallery_item": gallery_item,
        "gallery_pages": page_obj,
        "related_galleries": related_galleries,
        "section_labels": section_labels,
    })
    return render(request, "pages/gallery_detail.html", context)

def gallery_category(request, category_slug):
    context = _get_ui_context('gallery')
    page_content = GalleryPageContent.objects.first()
    
    # Get the category
    category = get_object_or_404(GalleryCategory, slug=category_slug, is_active=True)
    
    # Get filter parameters
    tag_slug = request.GET.get("tag", "").strip()
    query = request.GET.get("q", "").strip()
    
    # Get all categories for navigation
    categories = GalleryCategory.objects.filter(is_active=True).order_by("display_order", "name")
    tags = GalleryTag.objects.all()
    
    # Filter items for this category (chapters)
    items = (
        GalleryItem.objects.filter(is_published=True, category=category)
        .select_related("category")
        .prefetch_related("tags", "pages")
        .order_by("display_order", "-event_date", "-created_at")
    )
    
    if tag_slug:
        items = items.filter(tags__slug=tag_slug)
    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(caption__icontains=query)
            | Q(description__icontains=query)
            | Q(tags__name__icontains=query)
        ).distinct()
    
    # Add page count to each item
    for item in items:
        item.page_count = item.pages.filter(is_published=True).count()
    
    # Pagination
    paginator = Paginator(items, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    
    context.update({
        "active_nav": "gallery",
        "page_content": page_content,
        "category": category,
        "categories": categories,
        "tags": tags,
        "gallery_items": page_obj,
        "search_query": query,
        "selected_tag": tag_slug,
    })
    return render(request, "pages/gallery_category.html", context)

@csrf_exempt
def contact(request):
    context = _get_ui_context('contact')
    
    # Handle form submission
    if request.method == 'POST':
        # Check if this is an AJAX request
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        # Basic validation + persistence
        if name and email and subject and message:
            ContactInquiry.objects.create(
                name=name,
                email=email,
                phone=phone,
                subject=subject,
                message=message,
            )
            
            if is_ajax:
                return JsonResponse({
                    'status': 'success',
                    'message': 'Your message has been sent successfully!'
                })
            else:
                # For non-AJAX submissions, redirect back to contact page
                from django.contrib import messages
                messages.success(request, 'Your message has been sent successfully!')
                return redirect('pages:contact')
        else:
            if is_ajax:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Please fill in all required fields.'
                })
            else:
                # For non-AJAX submissions, add error message and render form again
                messages.error(request, 'Please fill in all required fields.')
                # Continue to render the page with the form
    
    # Get contact page specific content
    page_content = ContactPageContent.objects.first()
    contact_info = ContactInfo.objects.filter(page_content=page_content) if page_content else ContactInfo.objects.all()
    form_content = ContactFormContent.objects.filter(page_content=page_content).first() if page_content else ContactFormContent.objects.first()
    modal_messages = ContactModalMessage.objects.filter(page_content=page_content).first() if page_content else ContactModalMessage.objects.first()
    
    # Get section labels
    section_labels_qs = ContactSectionLabel.objects.filter(page_content=page_content) if page_content else ContactSectionLabel.objects.all()
    section_labels = {label.section_key: label.text for label in section_labels_qs}
    
    context.update({
        "active_nav": "contact",
        "show_gmaps": False,
        "page_content": page_content,
        "contact_info": contact_info,
        "form_content": form_content,
        "modal_messages": modal_messages,
        "section_labels": section_labels,
    })
    return render(request, "pages/contact.html", context)

def blog_detail(request):
    context = _get_ui_context('blog')
    
    context.update({
        "active_nav": "blog",
    })
    return render(request, "pages/single_blog.html", context)


def newsletter_subscribe(request):
    """Accept newsletter subscriptions from footer form via AJAX."""
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Invalid request method."}, status=405)

    email = (request.POST.get("EMAIL") or request.POST.get("email") or "").strip().lower()
    name = (request.POST.get("name") or "").strip()

    if not email:
        return JsonResponse({"status": "error", "message": "Email is required."}, status=400)

    try:
        subscriber, created = NewsletterSubscriber.objects.get_or_create(
            email=email,
            defaults={"name": name, "is_active": True},
        )
        if not created and not subscriber.is_active:
            subscriber.is_active = True
            if name and not subscriber.name:
                subscriber.name = name
            subscriber.save(update_fields=["is_active", "name"] if name else ["is_active"])
        elif not created and name and not subscriber.name:
            subscriber.name = name
            subscriber.save(update_fields=["name"])
    except IntegrityError:
        return JsonResponse({"status": "error", "message": "Could not process subscription."}, status=400)

    return JsonResponse(
        {
            "status": "success",
            "message": "Thank you for subscribing.",
        }
    )