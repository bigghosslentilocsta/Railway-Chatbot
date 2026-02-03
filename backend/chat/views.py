from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .services.scraper import fetch_pdf_links
from .services.mongo import list_synced_files, bulk_update_metadata
from .services.metadata_import import parse_metadata_text


class SyncView(APIView):
    def post(self, request):
        # Lazy import heavy dependencies
        from .services.rag import ingest_from_links
        
        source_url = request.data.get("source_url") or settings.DEFAULT_SOURCE_URL
        force_reindex = bool(request.data.get("force_reindex", False))
        if not source_url:
            return Response({"error": "source_url is required"}, status=status.HTTP_400_BAD_REQUEST)

        items = fetch_pdf_links(source_url)
        result = ingest_from_links(items, force_reindex=force_reindex)
        return Response(
            {
                "indexed_chunks": result["indexed_chunks"],
                "found_files": len(items),
                "synced_files": list_synced_files(),
            }
        )


class ChatView(APIView):
    def post(self, request):
        # Lazy import heavy dependencies
        from .services.rag import answer_question
        
        question = request.data.get("question", "").strip()
        if not question:
            return Response({"error": "question is required"}, status=status.HTTP_400_BAD_REQUEST)

        answer = answer_question(question)
        return Response({"answer": answer})


class MetadataBulkView(APIView):
    def post(self, request):
        raw_text = request.data.get("text", "")
        if not raw_text.strip():
            return Response({"error": "text is required"}, status=status.HTTP_400_BAD_REQUEST)

        entries = parse_metadata_text(raw_text)
        updated = bulk_update_metadata(entries)
        return Response({"parsed": len(entries), "updated": updated})
