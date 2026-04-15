from .models import FallbackImage


FALLBACK_CACHE_KEY = "pages:fallback_images_map:v1"
FALLBACK_CACHE_TIMEOUT = 60 * 10


def get_fallback_image_map():
    return {
        item.image_type: f"img/{item.fallback_path}"
        for item in FallbackImage.objects.filter(is_active=True).only("image_type", "fallback_path")
    }
