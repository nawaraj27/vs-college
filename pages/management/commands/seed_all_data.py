from django.core.management.base import BaseCommand
from pages.models import (
    SiteConfiguration, NavItem, PageSection, HomeHero, FloatingWidget, Partner,
    Faculty, Program, Testimonial, AboutSection, UIContent, InstitutionVideo,
    PageHero, GalleryPageContent, GalleryCategory, GalleryTag, GalleryItem
)

class Command(BaseCommand):
    help = 'Seeds initial site data including page sections'

    def handle(self, *args, **kwargs):
        # 1. Seed Global Settings
        config, created = SiteConfiguration.objects.get_or_create(
            id=1,
            defaults={
                'site_name': 'Kathmandu Valley College',
                'site_short_name': 'KVC',
                'contact_email': 'info@kvc.edu.np',
                'contact_phone': '+977-1-443355',
                'address': 'Museum Road, Chhauni, Kathmandu',
                'map_embed_url': 'https://www.google.com/maps?q=Kathmandu%20Valley%20College%2C%20Museum%20Road%2C%20Chhauni%2C%20Kathmandu&output=embed',
                'footer_text': 'Affiliated to Tribhuvan University'
            }
        )
        if not config.map_embed_url:
            config.map_embed_url = 'https://www.google.com/maps?q=Kathmandu%20Valley%20College%2C%20Museum%20Road%2C%20Chhauni%2C%20Kathmandu&output=embed'
            config.save(update_fields=['map_embed_url'])

        # 2. Seed Navigation
        nav_data = [
            {'title': 'Home', 'url_name': 'pages:home', 'order': 1},
            {'title': 'About Us', 'url_name': 'pages:about', 'order': 2},
            {'title': 'Programs', 'url_name': 'pages:courses', 'order': 3},
            {'title': 'Admissions', 'url_name': 'pages:admission_open', 'order': 4},
            {'title': 'Gallery', 'url_name': 'pages:gallery', 'order': 5},
            {'title': 'Contact', 'url_name': 'pages:contact', 'order': 6},
        ]

        for item in nav_data:
            NavItem.objects.get_or_create(title=item['title'], defaults=item)

        # Ensure home exists first for breadcrumb lookups
        home_nav, _ = NavItem.objects.get_or_create(
            url_name='pages:home', 
            defaults={'title': 'Home', 'order': 1}
        )
        
        about_nav, _ = NavItem.objects.get_or_create(
            url_name='pages:about', 
            defaults={'title': 'About Us', 'order': 2}
        )

        # 3. Seed Page Sections for Home
        section_data = [
            {
                'page': 'home',
                'section_key': 'featured_programs',
                'title': 'Featured Programs',
                'sub_title': 'Explore our most popular career-oriented courses'
            },
            {
                'page': 'home',
                'section_key': 'partners',
                'title': 'Our Placement Partners',
                'sub_title': 'Empowering students with top-tier industry connections'
            }
        ]

        for data in section_data:
            PageSection.objects.get_or_create(
                page=data['page'], 
                section_key=data['section_key'], 
                defaults=data
            )

        # Dynamic Section Titles for About
        PageSection.objects.get_or_create(
            page='about',
            section_key='testimonials_title',
            defaults={
                'title': 'Student Success Stories',
                'sub_title': 'Hear from the students who walked these halls before you.'
            }
        )

        # 4. Seed Home Hero
        hero, created = HomeHero.objects.get_or_create(
            id=1,
            defaults={
                'top_subtitle': 'Leading higher education institution in Kathmandu',
                'main_title': 'Excellence in Education Since 2047 BS',
                'button_1_text': 'Learn More',
                'button_1_url': 'pages:about',
                'button_2_text': 'Explore Courses',
                'button_2_url': 'pages:courses'
            }
        )

        # 5. Seed Floating Widgets
        widget_data = [
            {
                'icon_class': 'ti-smile',
                'title': 'Happy Students',
                'description': 'Join our vibrant community',
                'link_url': 'pages:about',
                'background_color_class': 'widget-1',
                'order': 1
            },
            {
                'icon_class': 'ti-book',
                'title': 'Admission Open',
                'description': 'Secure your seat today',
                'link_url': 'pages:admission_open',
                'background_color_class': 'widget-2',
                'order': 2
            },
            {
                'icon_class': 'ti-sun',
                'title': 'Bright Future',
                'description': 'Excel in education',
                'link_url': 'pages:courses',
                'background_color_class': 'widget-3',
                'order': 3
            }
        ]

        for data in widget_data:
            FloatingWidget.objects.get_or_create(title=data['title'], defaults=data)

        # 6. Seed About Sections
        about_section_data = [
            {
                'title': 'Welcome to Kathmandu Valley College',
                'subtitle': 'Excellence in Education Since 2047 BS',
                'content': 'Established in 2047 BS with a vision to provide quality higher education, Kathmandu Valley College has been a leading educational institution in Nepal for over three decades. We are proud to be affiliated with Tribhuvan University, offering nationally recognized programs.',
                'order': 1
            },
            {
                'title': 'Modern Campus & Facilities',
                'subtitle': 'State-of-the-Art Learning Environment',
                'content': 'Our modern campus in the heart of Kathmandu Valley features well-equipped laboratories, digital library, computer labs, and comfortable learning spaces. We offer specialized programs in Management, Information Technology, Science, and Humanities, preparing students for successful careers in Nepal and abroad.',
                'order': 2
            },
            {
                'title': 'Our Mission & Vision',
                'subtitle': 'Shaping Tomorrow\'s Leaders',
                'content': 'To provide accessible and quality higher education that fosters academic excellence, research, and character development, preparing students to become responsible citizens and leaders in Nepal\'s development. We envision being the premier educational institution in Nepal, known for academic excellence and research contributions.',
                'order': 3
            }
        ]

        for data in about_section_data:
            AboutSection.objects.get_or_create(title=data['title'], defaults=data)

        # 7. Seed UI Content Labels
        ui_labels = [
            {'page': 'courses', 'key': 'search_placeholder', 'text': 'Which course are you looking for?'},
            {'page': 'courses', 'key': 'search_button', 'text': 'Find Program'},
            {'page': 'courses', 'key': 'view_details', 'text': 'Learn More'},
            {'page': 'courses', 'key': 'no_results', 'text': 'Sorry, we couldn\'t find that course.'},
        ]

        for label in ui_labels:
            UIContent.objects.get_or_create(page=label['page'], key=label['key'], defaults={'text': label['text']})

        # 8. Seed Contact Page Data
        # Contact page sections
        PageSection.objects.get_or_create(
            page='contact',
            section_key='contact_header',
            defaults={
                'title': 'Get In Touch',
                'sub_title': 'We\'re here to help and answer any questions you might have. We look forward to hearing from you.'
            }
        )

        # Contact page UI labels
        contact_ui_labels = [
            {'page': 'contact', 'key': 'phone_availability', 'text': 'Sun to Fri 9am to 6pm'},
            {'page': 'contact', 'key': 'email_subtext', 'text': 'Send us your query anytime!'},
            {'page': 'contact', 'key': 'label_name', 'text': 'Enter your name'},
            {'page': 'contact', 'key': 'label_email', 'text': 'Enter email address'},
            {'page': 'contact', 'key': 'label_subject', 'text': 'Enter Subject'},
            {'page': 'contact', 'key': 'label_message', 'text': 'Enter Message'},
            {'page': 'contact', 'key': 'button_send', 'text': 'Send Message'},
            {'page': 'contact', 'key': 'modal_success_title', 'text': 'Thank you'},
            {'page': 'contact', 'key': 'modal_success_body', 'text': 'Your message has been sent successfully.'},
        ]

        for label in contact_ui_labels:
            UIContent.objects.get_or_create(page=label['page'], key=label['key'], defaults={'text': label['text']})

        gallery_ui_labels = [
            {'page': 'global', 'key': 'home_breadcrumb', 'text': 'Home'},
            {'page': 'gallery', 'key': 'gallery_breadcrumb', 'text': 'Gallery'},
            {'page': 'gallery', 'key': 'pagination_prev', 'text': 'Prev'},
            {'page': 'gallery', 'key': 'pagination_next', 'text': 'Next'},
        ]
        for label in gallery_ui_labels:
            UIContent.objects.get_or_create(page=label['page'], key=label['key'], defaults={'text': label['text']})

        # 9. Seed About page YouTube video content
        InstitutionVideo.objects.get_or_create(
            id=1,
            defaults={
                'section_title': 'Campus Introduction',
                'section_subtitle': 'Experience our modern campus facilities and vibrant learning environment at Kathmandu Valley College',
                'video_title': 'Kathmandu Valley College Campus Tour',
                'video_description': 'Explore our campus, classrooms, labs, library, and student life at Kathmandu Valley College.',
                'youtube_embed_url': 'https://www.youtube.com/embed/FoNeHNicM8U',
                'youtube_watch_url': 'https://www.youtube.com/watch?v=FoNeHNicM8U',
                'button_text': 'Watch on YouTube',
            }
        )

        # 10. Seed Gallery page structure/content
        PageHero.objects.get_or_create(
            page_name='gallery',
            defaults={
                'title': 'Campus Gallery',
                'subtitle': 'Campus life, facilities, events, and achievements',
            }
        )

        GalleryPageContent.objects.get_or_create(
            id=1,
            defaults={
                'page_title': 'Campus Gallery',
                'page_subtitle': 'Explore real moments from classrooms, labs, workshops, events, and student achievements.',
                'filter_label': 'Browse by category',
                'search_placeholder': 'Search events, labs, achievements...',
                'all_filter_label': 'All',
                'no_results_text': 'No gallery items found for your filters.',
                'cta_title': 'Start Your Journey with KVC',
                'cta_description': 'Interested in joining our campus community? Apply now or contact us for a guided campus tour.',
                'cta_primary_text': 'Apply Now',
                'cta_primary_url': 'pages:admission_open',
                'cta_secondary_text': 'Book a Campus Tour',
                'cta_secondary_url': 'pages:contact',
            }
        )

        categories = [
            ('Campus Life', 'Real moments from student life and learning culture'),
            ('Events', 'Workshops, seminars, and college programs'),
            ('Classrooms', 'Interactive teaching and classroom sessions'),
            ('Labs & Facilities', 'Modern labs and campus facilities'),
            ('Achievements', 'Awards, recognitions, and student success'),
        ]
        for idx, (name, desc) in enumerate(categories, start=1):
            GalleryCategory.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'display_order': idx, 'is_active': True}
            )

        tag_names = ['Workshop', 'Seminar', 'Innovation', 'Student Life', 'Award', 'Partnership']
        for name in tag_names:
            GalleryTag.objects.get_or_create(name=name)

        event_cat = GalleryCategory.objects.filter(name='Events').first()
        lab_cat = GalleryCategory.objects.filter(name='Labs & Facilities').first()
        achievement_cat = GalleryCategory.objects.filter(name='Achievements').first()

        sample_items = [
            {
                'title': 'Annual Tech Workshop 2026',
                'category': event_cat,
                'media_type': 'youtube',
                'youtube_embed_url': 'https://www.youtube.com/embed/FoNeHNicM8U',
                'youtube_watch_url': 'https://www.youtube.com/watch?v=FoNeHNicM8U',
                'caption': 'Highlights from our annual workshop with industry mentors.',
                'description': 'Students participated in practical sessions on software tools and project pitching.',
                'event_date': '2026-02-18',
                'display_order': 1,
            },
            {
                'title': 'Computer Lab Session',
                'category': lab_cat,
                'media_type': 'image',
                'caption': 'Hands-on classroom session in the modern computer lab.',
                'description': 'Faculty-guided practical classes focused on project-based learning.',
                'event_date': '2026-01-20',
                'display_order': 2,
            },
            {
                'title': 'Student Achievement Recognition',
                'category': achievement_cat,
                'media_type': 'image',
                'caption': 'Recognition ceremony for outstanding student performance.',
                'description': 'Celebrating student success in academic and extracurricular achievements.',
                'event_date': '2026-03-01',
                'display_order': 3,
                'is_featured': True,
            },
        ]
        for item_data in sample_items:
            category = item_data.pop('category')
            GalleryItem.objects.get_or_create(
                title=item_data['title'],
                defaults={**item_data, 'category': category, 'is_published': True}
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded all site data'))
