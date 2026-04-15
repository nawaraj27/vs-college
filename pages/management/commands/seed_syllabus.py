from django.core.management.base import BaseCommand
from django.db import transaction

from pages.models import Program, ProgramSyllabus

class Command(BaseCommand):
    help = 'Seeds syllabus data for programs'

    def handle(self, *args, **kwargs):
        programs = Program.objects.all()
        records_to_create = []

        for program in programs:
            if 'BBA' in program.title:
                syllabus_items = [
                    ('First Semester', 'Business Communication', 1),
                    ('First Semester', 'Principles of Management', 2),
                    ('Second Semester', 'Financial Accounting', 1),
                ]
            elif 'BIT' in program.title:
                syllabus_items = [
                    ('First Semester', 'Introduction to Programming', 1),
                    ('First Semester', 'Digital Logic', 2),
                    ('Second Semester', 'Data Structures', 1),
                ]
            else:
                syllabus_items = []
            
            for semester, subject, order in syllabus_items:
                records_to_create.append(
                    ProgramSyllabus(
                        program=program,
                        semester_or_year=semester,
                        subject_name=subject,
                        sort_order=order,
                        description=f"Detailed study of {subject} in {semester}",
                    )
                )

        with transaction.atomic():
            ProgramSyllabus.objects.bulk_create(records_to_create, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS('Successfully seeded syllabus data'))
