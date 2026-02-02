from django.conf import settings
from pymongo import MongoClient, UpdateOne
from pymongo.uri_parser import parse_uri


_client = None
_db_name = None


def get_client():
    global _client
    if _client is None:
        _client = MongoClient(settings.MONGODB_URL)
    return _client


def get_db_name():
    global _db_name
    if _db_name is None:
        try:
            parsed = parse_uri(settings.MONGODB_URL)
            _db_name = parsed.get("database") or "rag_app"
        except Exception:
            _db_name = "rag_app"
    return _db_name


def get_collection(name: str):
    client = get_client()
    db_name = get_db_name()
    return client[db_name][name]


def upsert_synced_files(items):
    if not items:
        return
    col = get_collection("synced_files")
    ops = []
    for item in items:
        ops.append(
            UpdateOne(
                {"pdf_url": item["pdf_url"]},
                {"$set": item},
                upsert=True,
            )
        )
    if ops:
        col.bulk_write(ops)


def list_synced_files():
    col = get_collection("synced_files")
    return list(col.find({}, {"_id": 0}).sort("date", -1))


def get_existing_pdf_urls():
    col = get_collection("synced_files")
    return set(doc.get("pdf_url") for doc in col.find({}, {"pdf_url": 1}))


def store_chunks(chunks_data):
    """Store PDF text chunks in MongoDB for persistence across restarts."""
    if not chunks_data:
        return
    col = get_collection("pdf_chunks")
    try:
        col.insert_many(chunks_data, ordered=False)
    except Exception as e:
        # Skip duplicate key errors
        pass


def get_all_chunks():
    """Retrieve all stored chunks from MongoDB."""
    col = get_collection("pdf_chunks")
    chunks = list(col.find({}, {"_id": 0}))
    return chunks


def clear_chunks():
    """Clear all chunks from MongoDB (used during force reindex)."""
    col = get_collection("pdf_chunks")
    col.delete_many({})


def bulk_update_metadata(entries):
    if not entries:
        return 0
    col = get_collection("synced_files")
    ops = []
    for entry in entries:
        file_no = entry.get("file_case_number")
        if not file_no:
            continue
        ops.append(
            UpdateOne(
                {"file_case_number": file_no},
                {"$set": {"subject": entry.get("subject", ""), "date": entry.get("date", "")}},
                upsert=False,
            )
        )
    if not ops:
        return 0
    result = col.bulk_write(ops)
    return result.modified_count
