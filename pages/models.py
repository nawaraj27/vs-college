from django.db import models
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator

# 1. GLOBAL SITE SETTINGS (The "Control Room")
class SiteConfiguration(models.Model):
    """Singleton model for site-wide strings, logos, and SEO."""
    site_name = models.CharField(max_length=100, default="Educational Institution")
    site_short_name = models.CharField(max_length=20, default="EI")
    logo = models.ImageField(upload_to="site/logos/", blank=True)
    logo_alt = models.ImageField(upload_to="site/logos/", blank=True, help_text="Alternative logo for dark backgrounds")
    favicon = models.ImageField(upload_to="site/logos/", blank=True)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=50)
    address = models.TextField()
    map_embed_url = models.URLField(max_length=500, help_text="Google Maps Embed URL", blank=True)
    
    # SEO Global Defaults
    default_meta_description = models.TextField(blank=True)
    footer_text = models.TextField(help_text="Copyright notice etc.", blank=True)
    affiliation_text = models.CharField(max_length=255, blank=True, default="")
    newsletter_action_url = models.URLField(max_length=500, blank=True, default="")

    class Meta:
        verbose_name = "Site Configuration"

    def __str__(self):
        return "Global Settings"

# 2. DYNAMIC NAVIGATION
class NavItem(models.Model):
    """Allows admin to build the navbar dynamically."""
    title = models.CharField(max_length=50)
    url_name = models.CharField(max_length=100, help_text="e.g., 'pages:home' or a raw URL")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title

# 3. ACADEMIC STRUCTURE (Highly Related)
class Faculty(models.Model):
    """e.g., Management, Science, Humanities"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="Themify icon class e.g., 'ti-book'")
    
    # Additional fields for homepage display
    image = models.ImageField(upload_to="faculty/", blank=True)
    designation = models.CharField(max_length=100, blank=True)
    short_bio = models.TextField(blank=True)
    facebook_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Program(models.Model):
    """The individual courses like BBA, BIT."""
    faculty = models.ForeignKey(Faculty, on_delete=models.PROTECT, related_name="programs")
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    summary = models.TextField(help_text="Brief snippet for cards")
    description = models.TextField(help_text="Full HTML/Markdown detail for course page")
    image = models.ImageField(upload_to="programs/", blank=True)
    duration = models.CharField(max_length=50, default="4 Years")
    is_featured = models.BooleanField(default=False)
    admission_open = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order']
        indexes = [
            models.Index(fields=["is_active", "is_featured", "display_order"], name="program_active_feat_idx"),
            models.Index(fields=["is_active", "admission_open", "display_order"], name="program_active_adm_idx"),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

# 3.5 SEMESTER AND SUBJECT STRUCTURE
class Semester(models.Model):
    """Semesters within a program (e.g., Semester 1, Semester 2)"""
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="semesters")
    name = models.CharField(max_length=100, help_text="e.g., 'Semester 1', 'Semester 2'")
    semester_number = models.PositiveSmallIntegerField(help_text="Numeric order: 1, 2, 3...")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'semester_number']
        unique_together = ['program', 'semester_number']

    def __str__(self):
        return f"{self.program.title} - {self.name}"

class Subject(models.Model):
    """Subjects taught in a specific semester"""
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name="subjects")
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True, help_text="Subject code like 'COMP101'")
    description = models.TextField(blank=True)
    credits = models.DecimalField(max_digits=4, decimal_places=1, default=3.0)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'code']

    def __str__(self):
        return f"{self.code} - {self.name}"

class CourseDetailField(models.Model):
    """Dynamic fields for course detail sidebar."""
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="detail_fields")
    label = models.CharField(max_length=100, help_text="e.g., 'Faculty', 'Duration', 'Fee Structure'")
    value = models.CharField(max_length=200, help_text="e.g., 'Management', '4 Years', 'NPR 500,000'")
    icon_class = models.CharField(max_length=50, blank=True, help_text="Themify icon e.g., 'ti-book'")
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order']
        indexes = [
            models.Index(fields=["program", "display_order"], name="course_detail_prog_ord_idx"),
        ]

    def __str__(self):
        return f"{self.program.title}: {self.label}"

# 4. PAGE CONTENT ENGINE
class PageHero(models.Model):
    """Dynamic banners for every page."""
    page_name = models.CharField(max_length=100, unique=True, help_text="e.g., 'about', 'courses'")
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    background_image = models.ImageField(upload_to="heroes/", blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Hero for {self.page_name}"

# 5. TESTIMONIALS
class Testimonial(models.Model):
    author_name = models.CharField(max_length=100)
    role_or_program = models.CharField(max_length=100)
    quote = models.TextField()
    image = models.ImageField(upload_to="testimonials/", blank=True)
    is_published = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return f"Testimonial from {self.author_name}"

    class Meta:
        ordering = ['display_order']

# 6. HOME PAGE COMPONENTS
class HomeHero(models.Model):
    """The main big banner on the home page"""
    top_subtitle = models.CharField(max_length=200, help_text="e.g., Leading higher education...")
    main_title = models.CharField(max_length=200, help_text="e.g., Excellence in Education...")
    button_1_text = models.CharField(max_length=50, default="Learn More")
    button_1_url = models.CharField(max_length=200, default="pages:about")
    button_2_text = models.CharField(max_length=50, default="Explore Courses")
    button_2_url = models.CharField(max_length=200, default="pages:courses")
    background_image = models.ImageField(upload_to="home/hero/")

    class Meta:
        verbose_name = "Home Hero Banner"

class FloatingWidget(models.Model):
    """The 3 colorful boxes under the hero banner"""
    icon_class = models.CharField(max_length=50, help_text="Themify icon e.g., ti-smile")
    home_hero = models.ForeignKey("HomeHero", on_delete=models.CASCADE, null=True, blank=True, related_name="widgets")
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    link_url = models.CharField(max_length=200, help_text="URL name or path")
    background_color_class = models.CharField(max_length=20, help_text="widget-1, widget-2, or widget-3")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title
    
    def get_widget_url(self):
        """Returns the URL for the widget link."""
        if self.link_url.startswith(('http://', 'https://', '/')):
            return self.link_url
        else:
            # Try to resolve as a URL name or path
            return f"/{self.link_url}/"

class Partner(models.Model):
    """Placement partners / Logo slider"""
    name = models.CharField(max_length=100)
    home_hero = models.ForeignKey("HomeHero", on_delete=models.CASCADE, null=True, blank=True, related_name="partners")
    logo = models.ImageField(upload_to="partners/")
    website_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['display_order']

class PageSection(models.Model):
    """Stores headings, sub-headings, and static text for specific pages."""
    page = models.CharField(
        max_length=50,
        choices=[
            ('home', 'Home'),
            ('about', 'About'),
            ('contact', 'Contact'),
            ('courses', 'Courses'),
            ('course_detail', 'Course Detail'),
            ('admission', 'Admission'),
            ('admission_open', 'Admission Open'),
            ('gallery', 'Gallery'),
            ('blog', 'Blog'),
        ],
    )
    section_key = models.CharField(max_length=100, help_text="e.g., 'featured_programs_title'")
    title = models.CharField(max_length=200)
    sub_title = models.TextField(blank=True, null=True)
    icon_class = models.CharField(max_length=50, blank=True, help_text="Themify icon e.g., ti-announcement")
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.page} - {self.section_key}"

    class Meta:
        verbose_name = "Page Section Text"
        ordering = ['display_order']

class AboutSection(models.Model):
    """Specific content blocks for the About Us page."""
    title = models.CharField(max_length=200)
    about_content = models.ForeignKey("AboutPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="sections")
    subtitle = models.CharField(max_length=200, blank=True)
    content = models.TextField(help_text="Main descriptive text")
    image = models.ImageField(upload_to="about/", blank=True, null=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        verbose_name = "About Page Section"

    def __str__(self):
        return self.title
# Add to models.py

class UIContent(models.Model):
    """Stores small UI fragments like placeholders, button labels, and breadcrumb segments."""
    page = models.CharField(
        max_length=50,
        choices=[
            ('global', 'Global'),
            ('home', 'Home'),
            ('about', 'About'),
            ('courses', 'Courses'),
            ('course_detail', 'Course Detail'),
            ('admission', 'Admission'),
            ('admission_open', 'Admission Open'),
            ('gallery', 'Gallery'),
            ('contact', 'Contact'),
            ('blog', 'Blog'),
        ],
    )
    key = models.CharField(max_length=100, help_text="e.g., 'search_placeholder', 'apply_button'")
    text = models.CharField(max_length=255)

    class Meta:
        verbose_name = "UI Content Label"
        unique_together = ('page', 'key')

    def __str__(self):
        return f"{self.page}: {self.key}"

class AdmissionStep(models.Model):
    """The numbered steps (1. Online Application, etc.)"""
    order = models.PositiveSmallIntegerField(default=1)
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="steps")
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon_class = models.CharField(max_length=50, blank=True, help_text="e.g., ti-pencil-alt")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        verbose_name = "Admission Process Step"

    def __str__(self):
        return f"{self.order}. {self.title}"

class AdmissionDocument(models.Model):
    """Downloadable files in the sidebar"""
    category = models.CharField(max_length=50, choices=[('process', 'Process'), ('docs', 'General Documents')])
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="documents")
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to="admissions/docs/")
    external_url = models.URLField(blank=True, help_text="Use this if linking to a portal instead of a file")
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

class AdmissionIntake(models.Model):
    """Controls the 'Admission Open' landing page content."""
    title = models.CharField(max_length=200, help_text="e.g., 'BBA Admission Open 2083'")
    sub_title = models.TextField(help_text="The catchy phrase under the title")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    featured_image = models.ImageField(upload_to="admissions/banners/", blank=True)

    def is_expired(self):
        from django.utils import timezone
        return timezone.now().date() > self.end_date

class ContactInquiry(models.Model):
    """Contact form submissions"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"

class InstitutionUpdate(models.Model):
    """News and announcements"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    image = models.ImageField(upload_to="updates/", blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class NewsletterSubscriber(models.Model):
    """Newsletter subscription management"""
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email

# Footer Management Models
class FooterLink(models.Model):
    """Dynamic footer links organized by category"""
    category = models.CharField(max_length=50, help_text="e.g., 'Quick Links', 'Programs', 'Resources'")
    title = models.CharField(max_length=100)
    url_name = models.CharField(max_length=100, help_text="Django URL name like 'pages:home'")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'order']
        verbose_name = "Footer Link"
        indexes = [
            models.Index(fields=["is_active", "category", "order"], name="footer_active_cat_ord_idx"),
        ]

    def __str__(self):
        return f"{self.category}: {self.title}"

class SocialLink(models.Model):
    """Social media links for footer"""
    name = models.CharField(max_length=50)
    url = models.URLField()
    icon_class = models.CharField(max_length=50, help_text="Font Awesome or Themify icon class")
    is_active = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Social Link"

    def __str__(self):
        return self.name

class FooterSection(models.Model):
    """Dynamic footer sections with title and items"""
    title = models.CharField(max_length=100, help_text="Section title like 'About Us', 'Quick Links'")
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order']
        verbose_name = "Footer Section"
        verbose_name_plural = "Footer Sections"

    def __str__(self):
        return self.title

class FooterSectionItem(models.Model):
    """Individual items within footer sections"""
    ITEM_TYPES = [
        ('text', 'Plain Text'),
        ('phone', 'Phone Number'),
        ('email', 'Email Address'),
        ('link', 'Internal Link'),
        ('external_link', 'External Link'),
    ]

    section = models.ForeignKey(FooterSection, on_delete=models.CASCADE, related_name='items')
    item_type = models.CharField(max_length=20, choices=ITEM_TYPES, default='text')
    label = models.CharField(max_length=200, help_text="Display text or label")
    content = models.TextField(help_text="Content value (URL for links, text for others)")
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order']
        verbose_name = "Footer Section Item"
        verbose_name_plural = "Footer Section Items"

    def __str__(self):
        return f"{self.section.title}: {self.label}"

    def get_display_content(self):
        """Return the content formatted based on item type"""
        if self.item_type == 'phone':
            return f"tel:{self.content}"
        elif self.item_type == 'email':
            return f"mailto:{self.content}"
        return self.content

class FooterBottom(models.Model):
    """Footer bottom section with copyright text and social links toggle"""
    copyright_text = models.TextField(
        default="Copyright &copy;{{year}} Educational Institution. All rights reserved.",
        help_text="Use {{year}} placeholder for current year"
    )
    show_social_links = models.BooleanField(
        default=True,
        help_text="Show social media links in footer bottom"
    )
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Footer Bottom"
        verbose_name_plural = "Footer Bottom"
    
    def __str__(self):
        return "Footer Bottom Settings"
    
    def get_copyright_text(self):
        """Replace {{year}} placeholder with current year"""
        from django.utils import timezone
        current_year = timezone.now().year
        return self.copyright_text.replace('{{year}}', str(current_year))

# About Page Specific Models
class AboutPageContent(models.Model):
    """Main content for the About page welcome section"""
    welcome_title = models.CharField(max_length=200, default="Welcome to Our Institution")
    welcome_paragraph1 = models.TextField()
    welcome_paragraph2 = models.TextField()
    welcome_image = models.ImageField(upload_to="about/", help_text="Main welcome section image")
    
    class Meta:
        verbose_name = "About Page Content"
    
    def __str__(self):
        return "About Page Main Content"

class MissionVisionValues(models.Model):
    """Mission, Vision, and Values content"""
    section_title = models.CharField(max_length=200, default="Our Mission & Vision")
    section_subtitle = models.TextField(default="Empowering Nepali students to become leaders and contributors to national development")
    
    mission_title = models.CharField(max_length=100, default="Our Mission")
    mission_content = models.TextField()
    mission_icon = models.CharField(max_length=50, default="flaticon-student", help_text="Icon class")
    
    vision_title = models.CharField(max_length=100, default="Our Vision")
    vision_content = models.TextField()
    vision_icon = models.CharField(max_length=50, default="flaticon-book", help_text="Icon class")
    
    values_title = models.CharField(max_length=100, default="Our Values")
    values_content = models.TextField()
    values_icon = models.CharField(max_length=50, default="flaticon-earth", help_text="Icon class")
    
    class Meta:
        verbose_name = "Mission Vision Values"
    
    def __str__(self):
        return "Mission, Vision & Values"

class InstitutionVideo(models.Model):
    """Institution video section content"""
    section_title = models.CharField(max_length=200, default="Facility Introduction")
    section_subtitle = models.TextField(default="Experience our modern facilities and vibrant learning environment")
    
    video_title = models.CharField(max_length=200, default="Facility Tour & Overview")
    video_description = models.TextField(default="Explore our modern infrastructure, well-equipped labs, library, and student facilities")
    
    youtube_embed_url = models.URLField(max_length=500, help_text="YouTube embed URL (e.g., https://www.youtube.com/embed/VIDEO_ID)")
    youtube_watch_url = models.URLField(max_length=500, help_text="YouTube watch URL (e.g., https://www.youtube.com/watch?v=VIDEO_ID)")
    button_text = models.CharField(max_length=50, default="Watch on YouTube")
    
    class Meta:
        verbose_name = "Institution Video"
    
    def __str__(self):
        return "Institution Video Section"

# Admission Details Page Specific Models
class AdmissionPageContent(models.Model):
    """Main content for the Admission Details page"""
    page_title = models.CharField(max_length=200, default="Admission Details 2024-2025")
    page_subtitle = models.TextField(default="Complete information about admission process, requirements, and important dates")
    
    class Meta:
        verbose_name = "Admission Page Content"
    
    def __str__(self):
        return "Admission Page Main Content"

class AdmissionImportantDate(models.Model):
    """Important dates for admission"""
    label = models.CharField(max_length=100, help_text="e.g., Application Start")
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="important_dates")
    date_value = models.CharField(max_length=100, help_text="e.g., January 15, 2024")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Admission Important Date"
    
    def __str__(self):
        return f"{self.label}: {self.date_value}"

class AdmissionQuickLink(models.Model):
    """Quick links in admission sidebar"""
    title = models.CharField(max_length=100)
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="quick_links")
    url = models.CharField(max_length=500, help_text="URL or static file path")
    is_download = models.BooleanField(default=False, help_text="Check if this is a downloadable file")
    is_external = models.BooleanField(default=False, help_text="Check if this is an external link")
    category = models.CharField(max_length=50, choices=[('general', 'General'), ('document', 'Document')], default='general')
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['category', 'order']
        verbose_name = "Admission Quick Link"
    
    def __str__(self):
        return self.title

class AdmissionEligibilityCriteria(models.Model):
    """Eligibility criteria for admission"""
    title = models.CharField(max_length=100, help_text="e.g., Academic Requirements")
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="eligibility_criteria")
    content = models.TextField(help_text="List items separated by new lines")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Admission Eligibility Criteria"
    
    def __str__(self):
        return self.title
    
    def get_content_list(self):
        """Return content as a list for template rendering"""
        return [line.strip() for line in self.content.split('\n') if line.strip()]

class AdmissionRequiredDocument(models.Model):
    """List of required documents"""
    name = models.CharField(max_length=100)
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="required_documents")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Admission Required Document"
    
    def __str__(self):
        return self.name

# Admission Section Labels Model
class AdmissionSectionLabel(models.Model):
    """Stores section titles and labels for admission page"""
    section_key = models.CharField(max_length=50, unique=True, help_text="e.g., 'admission_process_title', 'eligibility_criteria_title'")
    page_content = models.ForeignKey("AdmissionPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="section_labels")
    text = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Admission Section Label"
    
    def __str__(self):
        return f"{self.section_key}: {self.text}"

# Contact Page Specific Models
class ContactPageContent(models.Model):
    """Main content for the Contact page"""
    main_title = models.CharField(max_length=200, default="Get In Touch")
    main_subtitle = models.TextField(default="We're here to help and answer any questions you might have. We look forward to hearing from you.")
    
    class Meta:
        verbose_name = "Contact Page Content"
    
    def __str__(self):
        return "Contact Page Main Content"

class ContactInfo(models.Model):
    """Contact information details"""
    section_title = models.CharField(max_length=100, help_text="e.g., Visit Us, Call Us")
    page_content = models.ForeignKey("ContactPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="contact_infos")
    institution_name = models.CharField(max_length=200, blank=True)
    address_line1 = models.CharField(max_length=200, blank=True)
    address_line2 = models.CharField(max_length=200, blank=True)
    phone_number = models.CharField(max_length=50, blank=True)
    phone_label = models.CharField(max_length=100, blank=True)
    email_address = models.EmailField(blank=True)
    email_label = models.CharField(max_length=100, blank=True)
    additional_email = models.EmailField(blank=True)
    additional_email_label = models.CharField(max_length=100, blank=True)
    office_hours_title = models.CharField(max_length=100, blank=True)
    office_days = models.CharField(max_length=100, blank=True)
    office_time = models.CharField(max_length=100, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Contact Information"
    
    def __str__(self):
        return self.section_title

class ContactFormContent(models.Model):
    """Contact form section content"""
    form_title = models.CharField(max_length=200, default="Send us a Message")
    page_content = models.ForeignKey("ContactPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="form_contents")
    form_subtitle = models.TextField(default="Have questions? We'd love to hear from you.")
    
    # Form field labels and placeholders
    name_label = models.CharField(max_length=100, default="Your Name *")
    name_placeholder = models.CharField(max_length=200, default="Enter your full name")
    
    email_label = models.CharField(max_length=100, default="Email Address *")
    email_placeholder = models.CharField(max_length=200, default="Enter your email address")
    
    phone_label = models.CharField(max_length=100, default="Phone Number")
    phone_placeholder = models.CharField(max_length=200, default="Enter your phone number")
    
    subject_label = models.CharField(max_length=100, default="Subject *")
    subject_placeholder = models.CharField(max_length=200, default="What's this about?")
    
    message_label = models.CharField(max_length=100, default="Your Message *")
    message_placeholder = models.TextField(default="Tell us more about your inquiry...")
    
    submit_button_text = models.CharField(max_length=100, default="Send Message")
    
    class Meta:
        verbose_name = "Contact Form Content"
    
    def __str__(self):
        return "Contact Form Content"

class ContactModalMessage(models.Model):
    """Modal messages for contact form success/error"""
    success_title = models.CharField(max_length=100, default="Thank you")
    page_content = models.ForeignKey("ContactPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="modal_messages")
    success_message = models.TextField(default="Your message is successfully sent...")
    error_title = models.CharField(max_length=100, default="Sorry !")
    error_message = models.TextField(default="Something went wrong")
    
    class Meta:
        verbose_name = "Contact Modal Messages"
    
    def __str__(self):
        return "Contact Modal Messages"

class ContactSectionLabel(models.Model):
    """Stores section titles and labels for contact page"""
    section_key = models.CharField(max_length=50, unique=True, help_text="e.g., 'contact_info_title', 'form_title'")
    page_content = models.ForeignKey("ContactPageContent", on_delete=models.CASCADE, null=True, blank=True, related_name="section_labels")
    text = models.CharField(max_length=200)
    
    class Meta:
        verbose_name = "Contact Section Label"
    
    def __str__(self):
        return f"{self.section_key}: {self.text}"


class GalleryPageContent(models.Model):
    """Singleton content/settings for the gallery page."""
    page_title = models.CharField(max_length=200, default="Institution Gallery")
    page_subtitle = models.TextField(
        default="Explore institution life, events, facilities, and student achievements."
    )
    filter_label = models.CharField(max_length=100, default="Browse by category")
    search_placeholder = models.CharField(max_length=200, default="Search photos, events, achievements...")
    all_filter_label = models.CharField(max_length=50, default="All")
    no_results_text = models.CharField(max_length=200, default="No gallery items found.")
    cta_title = models.CharField(max_length=200, default="Ready to Experience Our Institution in Person?")
    cta_description = models.TextField(
        default="Book a facility tour or reach out to admissions for the next step."
    )
    cta_primary_text = models.CharField(max_length=100, default="Apply Now")
    cta_primary_url = models.CharField(max_length=200, default="pages:admission_open")
    cta_secondary_text = models.CharField(max_length=100, default="Book a Facility Tour")
    cta_secondary_url = models.CharField(max_length=200, default="pages:contact")

    class Meta:
        verbose_name = "Gallery Page Content"

    def __str__(self):
        return "Gallery Page Content"


class GalleryCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "Gallery Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class GalleryTag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class GalleryItem(models.Model):
    MEDIA_IMAGE = "image"
    MEDIA_YOUTUBE = "youtube"
    MEDIA_TYPES = [
        (MEDIA_IMAGE, "Image"),
        (MEDIA_YOUTUBE, "YouTube Video"),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    category = models.ForeignKey(GalleryCategory, on_delete=models.PROTECT, related_name="items")
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPES, default=MEDIA_IMAGE)
    cover_image = models.ImageField(upload_to="gallery/covers/", blank=True, help_text="Main cover image for this gallery")
    youtube_embed_url = models.URLField(max_length=500, blank=True)
    youtube_watch_url = models.URLField(max_length=500, blank=True)
    caption = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    event_date = models.DateField(null=True, blank=True)
    tags = models.ManyToManyField(GalleryTag, blank=True, related_name="gallery_items")
    related_galleries = models.ManyToManyField("self", blank=True, symmetrical=False, related_name="related_to")
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-event_date", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "is_featured", "display_order"], name="gallery_pub_feat_ord_idx"),
            models.Index(fields=["is_published", "category", "display_order"], name="gallery_pub_cat_ord_idx"),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class GalleryPage(models.Model):
    """Individual pages/images within a gallery item (chapter)"""
    gallery_item = models.ForeignKey(GalleryItem, on_delete=models.CASCADE, related_name="pages")
    title = models.CharField(max_length=200, blank=True)
    image = models.ImageField(upload_to="gallery/pages/")
    thumbnail = models.ImageField(upload_to="gallery/thumbnails/", blank=True)
    caption = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "created_at"]
        indexes = [
            models.Index(fields=["gallery_item", "display_order"], name="gallery_page_ord_idx"),
        ]

    def __str__(self):
        return f"{self.gallery_item.title} - Page {self.display_order + 1}"

class FallbackImage(models.Model):
    """Fallback images for when database images are missing"""
    image_type = models.CharField(max_length=50, unique=True, help_text="Type of image (faculty, course, testimonial, etc.)")
    fallback_path = models.CharField(max_length=255, help_text="Path to fallback image in static/img/fallbackimage/")
    alt_text = models.CharField(max_length=200, blank=True, help_text="Alt text for the fallback image")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fallback Image"
        verbose_name_plural = "Fallback Images"
        ordering = ['image_type']

    def __str__(self):
        return f"{self.image_type} - {self.fallback_path}"


class GallerySectionLabel(models.Model):
    """Labels for gallery page sections"""
    section_key = models.CharField(max_length=50, unique=True, help_text="e.g., 'related_galleries_title', 'no_related_galleries'")
    text = models.CharField(max_length=200, help_text="The text to display for this section")
    
    class Meta:
        verbose_name = "Gallery Section Label"
        verbose_name_plural = "Gallery Section Labels"
        ordering = ['section_key']

    def __str__(self):
        return f"{self.section_key}: {self.text}"


class SiteAnnouncement(models.Model):
    """Top-bar announcements and urgent notices."""
    label = models.CharField(max_length=80, default="Notice")
    text = models.CharField(max_length=255)
    url_name = models.CharField(max_length=200, blank=True, default="")
    is_important = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        indexes = [
            models.Index(fields=["is_active", "display_order"], name="announce_active_ord_idx"),
        ]

    def __str__(self):
        return self.text


class InstitutionStat(models.Model):
    """Numeric trust metrics used in hero/footer blocks."""
    title = models.CharField(max_length=100, help_text="e.g., Students Enrolled")
    value = models.CharField(max_length=60, help_text="e.g., 12,000+")
    icon_class = models.CharField(max_length=50, blank=True, help_text="Themify icon class")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        indexes = [
            models.Index(fields=["is_active", "display_order"], name="institution_stat_active_idx"),
        ]

    def __str__(self):
        return f"{self.title}: {self.value}"


class PrimaryCTASet(models.Model):
    """Global CTA links shown in header/footer and key sections."""
    title = models.CharField(max_length=100, help_text="e.g., Apply Now")
    url_name = models.CharField(max_length=200, help_text="Django URL name or raw URL")
    cta_type = models.CharField(
        max_length=20,
        choices=[
            ("primary", "Primary"),
            ("secondary", "Secondary"),
            ("accent", "Accent"),
        ],
        default="primary",
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        indexes = [
            models.Index(fields=["is_active", "display_order"], name="cta_active_ord_idx"),
        ]

    def __str__(self):
        return self.title


class AudienceShortcut(models.Model):
    """Audience shortcuts like Prospective, Current, Parents, Alumni."""
    audience_type = models.CharField(max_length=80)
    title = models.CharField(max_length=100)
    url_name = models.CharField(max_length=200, help_text="Django URL name or raw URL")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]
        indexes = [
            models.Index(fields=["is_active", "display_order"], name="audience_active_ord_idx"),
        ]

    def __str__(self):
        return self.title


class FAQItem(models.Model):
    """Institution FAQ entries with optional category grouping."""
    category = models.CharField(max_length=100, default="General")
    question = models.CharField(max_length=255)
    answer = models.TextField()
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["category", "display_order", "id"]
        indexes = [
            models.Index(fields=["is_active", "category", "display_order"], name="faq_active_cat_ord_idx"),
        ]

    def __str__(self):
        return self.question


class ThemeConfiguration(models.Model):
    """Site-wide theme controls editable from admin."""
    theme_name = models.CharField(max_length=100, default="Default Theme")
    primary_color = models.CharField(max_length=20, default="#fcb900")
    secondary_color = models.CharField(max_length=20, default="#10285d")
    accent_color = models.CharField(max_length=20, default="#17a2b8")
    body_class = models.CharField(max_length=100, blank=True, default="")
    custom_css = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Theme Configuration"
        verbose_name_plural = "Theme Configuration"

    def __str__(self):
        return self.theme_name


class UtilityBarItem(models.Model):
    """Dynamic utility bar items (location, email, phone, etc.)."""
    ITEM_TYPES = [
        ('location', 'Location'),
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('custom', 'Custom Link'),
    ]
    
    item_type = models.CharField(max_length=20, choices=ITEM_TYPES, default='custom')
    label = models.CharField(max_length=100, help_text="Display text for the item")
    value = models.CharField(max_length=255, help_text="Value (email, phone, location text, or URL)")
    url = models.URLField(max_length=500, blank=True, help_text="URL for redirect (Google Maps link for location, mailto for email, tel for phone)")
    icon_class = models.CharField(max_length=50, help_text="Themify icon class e.g., 'ti-location-pin'")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    
    class Meta:
        ordering = ['display_order']
        verbose_name = "Utility Bar Item"
        verbose_name_plural = "Utility Bar Items"
        indexes = [
            models.Index(fields=["is_active", "display_order"], name="utility_bar_active_order_idx"),
        ]
    
    def __str__(self):
        return f"{self.get_item_type_display()}: {self.label}"
    
    def get_redirect_url(self):
        """Returns the appropriate URL based on item type."""
        if self.url:
            return self.url
        elif self.item_type == 'email':
            return f"mailto:{self.value}"
        elif self.item_type == 'phone':
            return f"tel:{self.value}"
        elif self.item_type == 'location':
            # Generate Google Maps search URL if no custom URL provided
            return f"https://www.google.com/maps/search/?api=1&query={self.value.replace(' ', '+')}"
        return "#"


