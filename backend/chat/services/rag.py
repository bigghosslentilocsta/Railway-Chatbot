import io
import requests
from pypdf import PdfReader
from .vector_store import VECTOR_STORE
from .mongo import upsert_synced_files, get_existing_pdf_urls, store_chunks, get_all_chunks, clear_chunks, list_synced_files


def _get_llm():
    """Lazy import LLM to avoid loading transformers/torch at module level."""
    from .llm import LLM
    return LLM


def _download_pdf(url: str) -> bytes:
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    return resp.content


def _extract_text(pdf_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def ingest_from_links(items, force_reindex: bool = False):
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    indexed = 0
    stored_items = []
    existing_urls = set() if force_reindex else get_existing_pdf_urls()

    if force_reindex:
        VECTOR_STORE.reset()
        clear_chunks()

    for item in items:
        if item.get("pdf_url") in existing_urls:
            continue
        try:
            pdf_bytes = _download_pdf(item["pdf_url"])
            text = _extract_text(pdf_bytes)
            if not text.strip():
                continue

            chunks = splitter.split_text(text)
            metadatas = [
                {
                    "subject": item.get("subject"),
                    "date": item.get("date"),
                    "file_case_number": item.get("file_case_number"),
                    "pdf_url": item.get("pdf_url"),
                }
                for _ in chunks
            ]
            indexed += VECTOR_STORE.add_texts(chunks, metadatas)
            stored_items.append(item)
            
            # Persist chunks to MongoDB
            chunks_data = [
                {"text": chunk, **metadata}
                for chunk, metadata in zip(chunks, metadatas)
            ]
            store_chunks(chunks_data)
        except Exception:
            continue

    if stored_items:
        upsert_synced_files(stored_items)

    return {"indexed_chunks": indexed}


def rebuild_vector_store_from_existing():
    """Rebuild vector store from existing synced files by re-downloading and processing them."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    synced_files = list_synced_files()
    if not synced_files:
        return 0
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    indexed = 0
    
    for item in synced_files:
        try:
            pdf_bytes = _download_pdf(item["pdf_url"])
            text = _extract_text(pdf_bytes)
            if not text.strip():
                continue
            
            chunks = splitter.split_text(text)
            metadatas = [
                {
                    "subject": item.get("subject"),
                    "date": item.get("date"),
                    "file_case_number": item.get("file_case_number"),
                    "pdf_url": item.get("pdf_url"),
                }
                for _ in chunks
            ]
            indexed += VECTOR_STORE.add_texts(chunks, metadatas)
            
            # Store chunks to MongoDB
            chunks_data = [
                {"text": chunk, **metadata}
                for chunk, metadata in zip(chunks, metadatas)
            ]
            store_chunks(chunks_data)
        except Exception:
            continue
    
    return indexed


def answer_question(question: str) -> str:
    # Load chunks from MongoDB if vector store is empty (after restart)
    if VECTOR_STORE._index is None or len(VECTOR_STORE._texts) == 0:
        all_chunks = get_all_chunks()
        if all_chunks:
            texts = [c.get("text", "") for c in all_chunks]
            metadatas = [
                {
                    "subject": c.get("subject", ""),
                    "date": c.get("date", ""),
                    "file_case_number": c.get("file_case_number", ""),
                    "pdf_url": c.get("pdf_url", ""),
                }
                for c in all_chunks
            ]
            VECTOR_STORE.add_texts(texts, metadatas)
        else:
            # If no chunks in db, try to rebuild from synced files
            rebuild_vector_store_from_existing()
    
    # Search with fewer results to keep context smaller
    results = VECTOR_STORE.similarity_search(question, k=2)
    
    # Build context with both text and metadata, limit to ~1500 tokens
    context_parts = []
    seen_files = set()
    total_chars = 0
    max_chars = 6000  # Rough limit to stay under token limits
    
    for r in results:
        meta = r.metadata or {}
        file_no = meta.get("file_case_number", "")
        
        # Include metadata header once per unique file
        if file_no and file_no not in seen_files:
            seen_files.add(file_no)
            meta_str = f"[Document: {file_no} | Subject: {meta.get('subject', '')} | Date: {meta.get('date', '')}]"
            context_parts.append(meta_str)
            total_chars += len(meta_str)
        
        # Truncate text if we're getting too large
        text = r.text
        if total_chars + len(text) > max_chars:
            text = text[:max(500, max_chars - total_chars)]
        
        context_parts.append(text)
        total_chars += len(text)
        
        if total_chars >= max_chars:
            break
    
    context = "\n\n".join(context_parts)

    if not context.strip():
        return "No synced PDF content found. Please run Sync Now and try again."

    messages = [
        {
            "role": "system",
            "content": (
                "Answer using ONLY the context provided. If answer not in context, say 'I don't know'. "
                "Be concise, 2-3 sentences max. No thinking tags."
            ),
        },
        {
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {question}",
        },
    ]

    LLM = _get_llm()
    return LLM.generate(messages)
