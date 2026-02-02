from django.urls import path
from .views import SyncView, ChatView, MetadataBulkView

urlpatterns = [
    path("sync", SyncView.as_view(), name="sync"),
    path("chat", ChatView.as_view(), name="chat"),
    path("metadata/bulk", MetadataBulkView.as_view(), name="metadata-bulk"),
]
