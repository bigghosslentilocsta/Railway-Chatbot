from django.apps import AppConfig
import os
import threading
from django.conf import settings


class ChatConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "chat"

    def ready(self):
        if not getattr(settings, "AUTO_SYNC_ON_STARTUP", False):
            return
        if os.environ.get("RUN_MAIN") != "true":
            return
        source_url = getattr(settings, "DEFAULT_SOURCE_URL", "")
        if not source_url:
            return

        def _sync():
            try:
                from .services.scraper import fetch_pdf_links
                from .services.rag import ingest_from_links

                items = fetch_pdf_links(source_url)
                ingest_from_links(items)
            except Exception:
                return

        threading.Thread(target=_sync, daemon=True).start()
