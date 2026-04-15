from django.db import models
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator

# 1. GLOBAL SITE SETTINGS (The "Control Room")
class SiteConfiguration(models.Model):
    """Singleton model for site-wide strings, logos, and SEO."""
    site_name = models.CharField(max_length=100, default="Kathmandu Valley College")
    site_short_name = models.CharField(max_length=20, default="KVC")
    logo = models.ImageField(upload_to="site/logos/", blank=True)
    favicon = models.ImageField(upload_to="site/logos/", blank=True)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=50)
    address = models.TextField()
    map_embed_url = models.URLField(max_length=500, help_text="Google Maps Embed URL", blank=True)
    
    # SEO Global Defaults
    default_meta_description = models.TextField(blank=True)
    footer_text = models.TextField(help_text="Copyright notice etc.", blank=True)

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
    fee_structure = models.CharField(max_length=100, blank=True)
    is_featured = models.BooleanField(default=False)
    admission_open = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

# 4. PAGE CONTENT ENGINE
class PageHero(models.Model):
    """Dynamic banners for every page."""
    page_name = models.CharField(max_length=100, unique=True, help_text="e.g., 'about', 'courses'")
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    background_image = models.ImageField(upload_to="heroes/", blank=True)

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
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    link_url = models.CharField(max_length=200, help_text="URL name or path")
    background_color_class = models.CharField(max_length=20, help_text="widget-1, widget-2, or widget-3")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order']

class Partner(models.Model):
    """Placement partners / Logo slider"""
    name = models.CharField(max_length=100)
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
    page = models.CharField(max_length=50, choices=[('home', 'Home'), ('about', 'About'), ('contact', 'Contact')])
    section_key = models.CharField(max_length=100, help_text="e.g., 'featured_programs_title'")
    title = models.CharField(max_length=200)
    sub_title = models.TextField(blank=True, null=True)
    icon_class = models.CharField(max_length=50, blank=True, help_text="Themify icon e.g., ti-announcement")
    display_order = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return f"{self.page} - {self.section_key}"

    class Meta:
        verbose_name = "Page Section Text"
        ordering = ['display_order']

class AboutSection(models.Model):
    """Specific content blocks for the About Us page."""
    title = models.CharField(max_length=200)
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
    page = models.CharField(max_length=50, choices=[('global', 'Global'), ('courses', 'Courses'), ('contact', 'Contact')])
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
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon_class = models.CharField(max_length=50, blank=True, help_text="e.g., ti-pencil-alt")

    class Meta:
        ordering = ['order']
        verbose_name = "Admission Process Step"

    def __str__(self):
        return f"{self.order}. {self.title}"

class AdmissionDocument(models.Model):
    """Downloadable files in the sidebar"""
    category = models.CharField(max_length=50, choices=[('process', 'Process'), ('docs', 'General Documents')])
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

class Event(models.Model):
    title = models.CharField(max_length=200)
    event_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    description = models.TextField()
    category = models.CharField(max_length=50, help_text="e.g., 'Cultural' or 'Workshop'")
    image = models.ImageField(upload_to="events/")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-event_date']

    def __str__(self):
        return self.title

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

class CollegeUpdate(models.Model):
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