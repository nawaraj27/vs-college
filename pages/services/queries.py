from pages.models import Program


def active_programs_queryset():
    return Program.objects.filter(is_active=True).select_related("faculty")


def featured_programs(limit=3):
    return active_programs_queryset().filter(is_featured=True).only(
        "id",
        "title",
        "slug",
        "summary",
        "image",
        "duration",
        "display_order",
        "faculty__name",
    )[:limit]


def open_programs():
    return active_programs_queryset().filter(admission_open=True).only(
        "id",
        "title",
        "slug",
        "summary",
        "image",
        "duration",
        "display_order",
        "faculty__name",
    )
