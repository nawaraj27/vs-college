from django.core.management.base import BaseCommand
from django.utils.text import slugify
from pages.models import GalleryItem, GalleryPage
import datetime

class Command(BaseCommand):
    help = 'Populate gallery items with sample pages (images)'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample gallery pages...')
        
        # Sample page data for each gallery item
        sample_pages_data = {
            'Student Orientation Day 2026': [
                {'title': 'Welcome Ceremony', 'caption': 'Students gathering for welcome ceremony'},
                {'title': 'Campus Tour', 'caption': 'New students exploring campus facilities'},
                {'title': 'Registration Process', 'caption': 'Students completing registration'},
                {'title': 'Ice Breaking Session', 'caption': 'Interactive activities for new students'},
                {'title': 'Faculty Introduction', 'caption': 'Meeting professors and staff'},
                {'title': 'Library Tour', 'caption': 'Introduction to library resources'},
            ],
            'Library Study Session': [
                {'title': 'Group Study Area', 'caption': 'Students collaborating on projects'},
                {'title': 'Silent Reading Zone', 'caption': 'Quiet study environment'},
                {'title': 'Computer Lab', 'caption': 'Digital resources and research'},
                {'title': 'Reference Section', 'caption': 'Academic reference materials'},
                {'title': 'Discussion Rooms', 'caption': 'Collaborative study spaces'},
            ],
            'Campus Cafeteria': [
                {'title': 'Main Dining Hall', 'caption': 'Spacious dining area'},
                {'title': 'Food Counter', 'caption': 'Variety of meal options'},
                {'title': 'Student seating', 'caption': 'Comfortable dining spaces'},
                {'title': 'Snack Bar', 'caption': 'Quick refreshment options'},
            ],
            'Annual Sports Meet 2026': [
                {'title': 'Opening Ceremony', 'caption': 'Parade and inauguration'},
                {'title': 'Track Events', 'caption': 'Running competitions'},
                {'title': 'Field Events', 'caption': 'Jumping and throwing events'},
                {'title': 'Team Sports', 'caption': 'Basketball and football matches'},
                {'title': 'Award Ceremony', 'caption': 'Medal distribution'},
                {'title': 'Closing Ceremony', 'caption': 'Event conclusion'},
            ],
            'Cultural Festival': [
                {'title': 'Stage Performance', 'caption': 'Student cultural performances'},
                {'title': 'Music Concert', 'caption': 'Live musical performances'},
                {'title': 'Dance Competition', 'caption': 'Traditional and modern dance'},
                {'title': 'Art Exhibition', 'caption': 'Student artwork display'},
                {'title': 'Food Stalls', 'caption': 'Cultural cuisine variety'},
                {'title': 'Fashion Show', 'caption': 'Traditional dress showcase'},
            ],
            'Tech Innovation Summit': [
                {'title': 'Keynote Speech', 'caption': 'Industry expert presentation'},
                {'title': 'Tech Exhibition', 'caption': 'Latest technology showcase'},
                {'title': 'Workshop Session', 'caption': 'Hands-on technical training'},
                {'title': 'Panel Discussion', 'caption': 'Expert panel on tech trends'},
                {'title': 'Networking Session', 'caption': 'Professional networking'},
            ],
            'Modern Computer Lab': [
                {'title': 'Workstations', 'caption': 'Individual computer stations'},
                {'title': 'Smart Board', 'caption': 'Interactive teaching tools'},
                {'title': 'Server Room', 'caption': 'IT infrastructure'},
                {'title': 'Printing Area', 'caption': 'Document printing services'},
                {'title': 'Collaborative Zone', 'caption': 'Group work areas'},
            ],
            'Interactive Learning Classroom': [
                {'title': 'Smart Classroom', 'caption': 'Technology-enabled learning'},
                {'title': 'Digital Display', 'caption': 'Interactive teaching screens'},
                {'title': 'Student Desks', 'caption': 'Modern classroom furniture'},
                {'title': 'Presentation Area', 'caption': 'Student presentation space'},
            ],
            'Science Laboratory': [
                {'title': 'Chemistry Lab', 'caption': 'Chemical experiment setup'},
                {'title': 'Physics Equipment', 'caption': 'Physics experiment tools'},
                {'title': 'Biology Microscopes', 'caption': 'Biological research equipment'},
                {'title': 'Safety Equipment', 'caption': 'Lab safety gear'},
                {'title': 'Research Area', 'caption': 'Student research projects'},
            ],
            'Engineering Workshop': [
                {'title': 'Machinery Tools', 'caption': 'Engineering equipment'},
                {'title': 'Work Benches', 'caption': 'Student work areas'},
                {'title': '3D Printers', 'caption': 'Advanced manufacturing'},
                {'title': 'CAD Lab', 'caption': 'Computer-aided design'},
                {'title': 'Project Display', 'caption': 'Student engineering projects'},
            ],
            'Research Laboratory': [
                {'title': 'Research Equipment', 'caption': 'Advanced research tools'},
                {'title': 'Data Analysis', 'caption': 'Research data processing'},
                {'title': 'Experiment Setup', 'caption': 'Ongoing research projects'},
                {'title': 'Collaboration Space', 'caption': 'Research team meetings'},
                {'title': 'Presentation Board', 'caption': 'Research findings display'},
            ],
            'Medical Simulation Lab': [
                {'title': 'Medical Mannequins', 'caption': 'Patient simulation equipment'},
                {'title': 'Monitoring Systems', 'caption': 'Medical monitoring devices'},
                {'title': 'Training Area', 'caption': 'Medical student training'},
                {'title': 'Emergency Simulation', 'caption': 'Emergency response training'},
                {'title': 'Clinical Skills', 'caption': 'Medical practice area'},
            ],
            'Dean\'s List Recognition': [
                {'title': 'Award Ceremony', 'caption': 'Dean presenting awards'},
                {'title': 'Top Students', 'caption': 'High-achieving students'},
                {'title': 'Certificate Distribution', 'caption': 'Academic certificates'},
                {'title': 'Group Photo', 'caption': 'Dean\'s list recipients'},
                {'title': 'Speech Moment', 'caption': 'Student appreciation speech'},
            ],
            'Research Paper Publication': [
                {'title': 'Research Team', 'caption': 'Faculty research group'},
                {'title': 'Publication Display', 'caption': 'Published research papers'},
                {'title': 'Conference Presentation', 'caption': 'Academic conference'},
                {'title': 'Peer Review', 'caption': 'Research validation process'},
                {'title': 'Celebration', 'caption': 'Research success celebration'},
            ],
            'Sports Championship Trophy': [
                {'title': 'Championship Game', 'caption': 'Final basketball match'},
                {'title': 'Team Victory', 'caption': 'Celebrating the win'},
                {'title': 'Trophy Presentation', 'caption': 'Championship trophy award'},
                {'title': 'Team Celebration', 'caption': 'Victory celebration'},
                {'title': 'Coach Recognition', 'caption': 'Coaching staff appreciation'},
            ]
        }
        
        total_created = 0
        for item_title, pages_data in sample_pages_data.items():
            try:
                gallery_item = GalleryItem.objects.get(title=item_title, is_published=True)
                
                for page_data in pages_data:
                    # Create gallery page
                    page, created = GalleryPage.objects.get_or_create(
                        gallery_item=gallery_item,
                        title=page_data['title'],
                        defaults={
                            'caption': page_data['caption'],
                            'alt_text': page_data['caption'],
                            'display_order': total_created,
                            'is_published': True
                        }
                    )
                    
                    if created:
                        total_created += 1
                        self.stdout.write(f'Created page: {page.title} for {gallery_item.title}')
                    
            except GalleryItem.DoesNotExist:
                self.stdout.write(f'Gallery item not found: {item_title}')
                continue
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created {total_created} gallery pages!'))
