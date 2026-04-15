from django.core.cache import cache
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.templatetags.static import static
from django.test import TestCase
from django.urls import reverse

from pages.cache_utils import get_fallback_image_map
from pages.models import (
    ContactSectionLabel,
    Faculty,
    FallbackImage,
    FooterLink,
    Program,
    ProgramSyllabus,
    SiteConfiguration,
    SocialLink,
    UIContent,
)


class PageFeatureParityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.faculty = Faculty.objects.create(
            name="Management",
            description="Faculty description",
            icon="ti-book",
        )
        cls.program = Program.objects.create(
            faculty=cls.faculty,
            title="BBA",
            summary="Program summary",
            description="Program description",
            duration="4 Years",
            is_active=True,
            is_featured=True,
            admission_open=True,
        )
        ProgramSyllabus.objects.create(
            program=cls.program,
            semester_or_year="First Semester",
            subject_name="Business Communication",
            description="Core communication subject",
            sort_order=1,
        )
        SiteConfiguration.objects.create(
            site_name="KVC",
            site_short_name="KVC",
            contact_email="info@example.com",
            contact_phone="123456789",
            address="Kathmandu",
        )
        UIContent.objects.create(page="global", key="label_course_description", text="Course Description")
        UIContent.objects.create(page="global", key="label_curriculum", text="Curriculum")
        UIContent.objects.create(page="global", key="label_faculty", text="Faculty")
        UIContent.objects.create(page="global", key="label_duration", text="Duration")
        UIContent.objects.create(page="global", key="label_fee", text="Fee")
        UIContent.objects.create(page="global", key="button_enroll", text="Enroll")
        UIContent.objects.create(page="global", key="label_related_courses", text="Related")
        ContactSectionLabel.objects.create(section_key="home_breadcrumb", text="Home")
        ContactSectionLabel.objects.create(section_key="courses_breadcrumb", text="Courses")
        FooterLink.objects.create(category="Quick Links", title="Home", url_name="pages:home", is_active=True)
        SocialLink.objects.create(name="Facebook", url="https://example.com", icon_class="fa fa-facebook", is_active=True)
        FallbackImage.objects.create(image_type="course", fallback_path="fallbackimage/course-default.jpg", is_active=True)

    def test_core_pages_respond_successfully(self):
        urls = [
            reverse("pages:home"),
            reverse("pages:courses"),
            reverse("pages:admission_details"),
            reverse("pages:contact"),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_course_detail_renders_curriculum(self):
        response = self.client.get(reverse("pages:course_detail", kwargs={"slug": self.program.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Business Communication")

    def test_courses_query_count_guardrail(self):
        with CaptureQueriesContext(connection) as query_ctx:
            response = self.client.get(reverse("pages:courses"))
        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(len(query_ctx.captured_queries), 20)

    def test_fallback_map_returns_active_entries(self):
        cache.clear()
        first = get_fallback_image_map()
        self.assertIn("course", first)
        self.assertEqual(static(first["course"]), static("img/fallbackimage/course-default.jpg"))
