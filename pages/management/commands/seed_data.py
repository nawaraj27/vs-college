from django.core.management.base import BaseCommand
from pages.models import SiteConfiguration, NavItem, InstitutionVideo

class Command(BaseCommand):
    help = 'Seeds initial site data'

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

        self.stdout.write(self.style.SUCCESS('Successfully seeded site data'))
