from django.core.management.base import BaseCommand
from django.utils.text import slugify
from pages.models import GalleryCategory, GalleryTag, GalleryItem
import datetime

class Command(BaseCommand):
    help = 'Populate gallery with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample gallery data...')
        
        # Create tags
        tags_data = [
            'Student Life', 'Academic', 'Events', 'Sports', 'Culture', 'Technology'
        ]
        
        for tag_name in tags_data:
            tag, created = GalleryTag.objects.get_or_create(
                name=tag_name,
                defaults={'slug': slugify(tag_name)}
            )
            if created:
                self.stdout.write(f'Created tag: {tag_name}')
        
        # Get all tags
        all_tags = list(GalleryTag.objects.all())
        
        # Sample gallery items for each category
        sample_items = {
            'Campus Life': [
                {
                    'title': 'Student Orientation Day 2026',
                    'caption': 'Welcome ceremony for new students',
                    'description': 'Annual orientation program where new students get familiar with campus facilities and meet faculty members.',
                    'event_date': datetime.date(2026, 1, 15),
                    'is_featured': True,
                    'tags': ['Student Life', 'Events']
                },
                {
                    'title': 'Library Study Session',
                    'caption': 'Students preparing for exams',
                    'description': 'Collaborative study session in the main library.',
                    'event_date': datetime.date(2026, 2, 10),
                    'is_featured': False,
                    'tags': ['Academic', 'Student Life']
                },
                {
                    'title': 'Campus Cafeteria',
                    'caption': 'Students enjoying lunch break',
                    'description': 'Modern cafeteria facility serving nutritious meals to students.',
                    'event_date': datetime.date(2026, 1, 20),
                    'is_featured': False,
                    'tags': ['Student Life']
                }
            ],
            'Events': [
                {
                    'title': 'Annual Sports Meet 2026',
                    'caption': 'Inter-college sports competition',
                    'description': 'Annual sports meet featuring various athletic events and competitions.',
                    'event_date': datetime.date(2026, 3, 5),
                    'is_featured': True,
                    'tags': ['Sports', 'Events']
                },
                {
                    'title': 'Cultural Festival',
                    'caption': 'Celebrating diversity through performance',
                    'description': 'Annual cultural festival showcasing student talents in music, dance, and drama.',
                    'event_date': datetime.date(2026, 2, 20),
                    'is_featured': True,
                    'tags': ['Culture', 'Events']
                },
                {
                    'title': 'Tech Innovation Summit',
                    'caption': 'Technology conference and exhibition',
                    'description': 'Summit featuring latest technology trends and innovations.',
                    'event_date': datetime.date(2026, 4, 10),
                    'is_featured': False,
                    'tags': ['Technology', 'Events']
                }
            ],
            'Classrooms': [
                {
                    'title': 'Modern Computer Lab',
                    'caption': 'State-of-the-art computing facilities',
                    'description': 'Advanced computer lab with latest hardware and software.',
                    'event_date': datetime.date(2026, 1, 25),
                    'is_featured': False,
                    'tags': ['Technology', 'Academic']
                },
                {
                    'title': 'Interactive Learning Classroom',
                    'caption': 'Smart classroom with digital boards',
                    'description': 'Technology-enabled classroom for interactive learning experiences.',
                    'event_date': datetime.date(2026, 2, 5),
                    'is_featured': False,
                    'tags': ['Academic', 'Technology']
                },
                {
                    'title': 'Science Laboratory',
                    'caption': 'Well-equipped science lab',
                    'description': 'Modern laboratory facilities for practical science education.',
                    'event_date': datetime.date(2026, 1, 30),
                    'is_featured': True,
                    'tags': ['Academic']
                }
            ],
            'Labs & Facilities': [
                {
                    'title': 'Engineering Workshop',
                    'caption': 'Hands-on engineering training',
                    'description': 'Workshop equipped with modern tools and machinery for practical engineering education.',
                    'event_date': datetime.date(2026, 2, 15),
                    'is_featured': True,
                    'tags': ['Technology', 'Academic']
                },
                {
                    'title': 'Research Laboratory',
                    'caption': 'Advanced research facilities',
                    'description': 'State-of-the-art research lab for faculty and student research projects.',
                    'event_date': datetime.date(2026, 3, 1),
                    'is_featured': False,
                    'tags': ['Technology', 'Academic']
                },
                {
                    'title': 'Medical Simulation Lab',
                    'caption': 'Healthcare training facility',
                    'description': 'Advanced simulation lab for medical and nursing students.',
                    'event_date': datetime.date(2026, 2, 25),
                    'is_featured': False,
                    'tags': ['Academic']
                }
            ],
            'Achievements': [
                {
                    'title': 'Dean\'s List Recognition',
                    'caption': 'Top performing students honored',
                    'description': 'Annual recognition ceremony for students achieving academic excellence.',
                    'event_date': datetime.date(2026, 1, 10),
                    'is_featured': True,
                    'tags': ['Academic', 'Events']
                },
                {
                    'title': 'Research Paper Publication',
                    'caption': 'Faculty research published internationally',
                    'description': 'Faculty members publish research findings in international journals.',
                    'event_date': datetime.date(2026, 3, 15),
                    'is_featured': True,
                    'tags': ['Academic']
                },
                {
                    'title': 'Sports Championship Trophy',
                    'caption': 'Basketball team wins regional championship',
                    'description': 'College basketball team brings home the regional championship trophy.',
                    'event_date': datetime.date(2026, 2, 28),
                    'is_featured': False,
                    'tags': ['Sports', 'Achievements']
                }
            ]
        }
        
        # Create gallery items
        total_created = 0
        for category_name, items in sample_items.items():
            try:
                category = GalleryCategory.objects.get(name=category_name)
                for item_data in items:
                    # Create gallery item
                    item, created = GalleryItem.objects.get_or_create(
                        title=item_data['title'],
                        category=category,
                        defaults={
                            'slug': slugify(item_data['title']),
                            'media_type': 'image',
                            'caption': item_data['caption'],
                            'description': item_data['description'],
                            'alt_text': item_data['caption'],
                            'event_date': item_data['event_date'],
                            'is_featured': item_data['is_featured'],
                            'is_published': True,
                            'display_order': total_created
                        }
                    )
                    
                    if created:
                        # Add tags
                        tag_names = item_data.get('tags', [])
                        for tag_name in tag_names:
                            try:
                                tag = GalleryTag.objects.get(name=tag_name)
                                item.tags.add(tag)
                            except GalleryTag.DoesNotExist:
                                continue
                        
                        total_created += 1
                        self.stdout.write(f'Created gallery item: {item.title}')
                    
            except GalleryCategory.DoesNotExist:
                self.stdout.write(f'Category not found: {category_name}')
                continue
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created {total_created} gallery items!'))
