from django.core.management.base import BaseCommand
from pages.models import (
    PageHero, PageSection, UIContent, Partner, Program
)

class Command(BaseCommand):
    help = 'Seeds database with dynamic content for Home and Admission'

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding Home and Admission data...")

        # 1. SEED HOME PAGE HERO
        PageHero.objects.update_or_create(
            page_name='home',
            defaults={
                'title': 'Excellence in Education Since 2047 BS',
                'subtitle': 'Leading higher education institution in Kathmandu',
            }
        )

        # 2. SEED FLOATING WIDGETS (Home Page)
        widgets = [
            {
                'section_key': 'widget_1',
                'title': 'Notice Board',
                'sub_title': 'Latest updates & announcements',
                'icon_class': 'ti-announcement',
                'display_order': 1
            },
            {
                'section_key': 'widget_2',
                'title': 'Academic Calendar',
                'sub_title': 'Plan your semester ahead',
                'icon_class': 'ti-calendar',
                'display_order': 2
            },
            {
                'section_key': 'widget_3',
                'title': 'Student Portal',
                'sub_title': 'Access your results & materials',
                'icon_class': 'ti-user',
                'display_order': 3
            },
        ]
        for w in widgets:
            PageSection.objects.update_or_create(
                page='home', section_key=w['section_key'],
                defaults={'title': w['title'], 'sub_title': w['sub_title'], 'icon_class': w['icon_class'], 'display_order': w['display_order']}
            )

        # 3. SEED INDUSTRY PARTNERS
        partners = [
            {'name': 'Machhapuchhre Bank', 'display_order': 1},
            {'name': 'Khalti Digital Wallet', 'display_order': 2},
            {'name': 'Deerwalk Compware', 'display_order': 3},
            {'name': 'Verisk Nepal', 'display_order': 4},
        ]
        for p in partners:
            Partner.objects.get_or_create(name=p['name'], defaults={'display_order': p['display_order'], 'is_active': True})

        # 4. SEED ADMISSION LABELS & STATUS
        admission_ui = [
            {'key': 'btn_apply_label', 'text': 'Submit Application'},
            {'key': 'no_admission_msg', 'text': 'Currently, seats are full. Next intake starts soon.'},
            {'key': 'event_search_placeholder', 'text': 'Find an event...'},
        ]
        for label in admission_ui:
            UIContent.objects.update_or_create(
                page='admission_open', key=label['key'],
                defaults={'text': label['text']}
            )

        # Set some programs to be "Admission Open"
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("UPDATE pages_program SET admission_open = 1 WHERE is_active = 1")

        self.stdout.write(self.style.SUCCESS('Successfully seeded all pages!'))
