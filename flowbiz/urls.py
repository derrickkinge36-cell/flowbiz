from django.contrib import admin
from django.urls import path

from core.views import dashboard, review_queue
from reports.views import report_download

admin.site.site_header = "FLOWBIZ operating system"
admin.site.site_title = "FLOWBIZ"
admin.site.index_title = "Records and workflows"

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("review/", review_queue, name="review_queue"),
    path("reports/<uuid:pk>/download/", report_download, name="report_download"),
    path("admin/", admin.site.urls),
]
