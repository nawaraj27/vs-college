from django.urls import path

from . import views

app_name = "pages"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("courses/", views.courses, name="courses"),
    path("admission/", views.admission_open, name="admission_open"),
    path("admission/details/", views.admission_details, name="admission_details"),
    path("gallery/", views.gallery, name="gallery"),
    path("gallery/<slug:item_slug>/", views.gallery_detail, name="gallery_detail"),
    path("gallery/category/<slug:category_slug>/", views.gallery_category, name="gallery_category"),
    path("contact/", views.contact, name="contact"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter_subscribe"),
    path("courses/<slug:slug>/", views.course_detail, name="course_detail"),
    path("blog/", views.blog_detail, name="blog_detail"),
]
