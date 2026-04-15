from django.apps import AppConfig


class PagesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "pages"
    verbose_name = "Site content"

    def ready(self):
        # Ensure cache invalidation signals are registered at startup.
        import pages.signals  # noqa: F401
        self._patch_unfold_context_flatten()

    def _patch_unfold_context_flatten(self):
        """
        Work around unfold+django context flatten crashes on some admin pages.
        Uses a defensive flatten strategy that only merges mapping-like layers.
        """
        try:
            from unfold.templatetags import unfold as unfold_tags
        except Exception:
            return

        def _safe_flatten_context(context):
            flattened = {}
            for layer in getattr(context, "dicts", []):
                if hasattr(layer, "items"):
                    flattened.update(layer)
            return flattened

        unfold_tags._flatten_context = _safe_flatten_context
