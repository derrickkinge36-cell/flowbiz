from django.conf import settings
from django.contrib import admin
from django.urls import path

from core.launch_readiness import readiness_view
from core.library import library_doc, library_index
from core.sales_views import meeting_prep, proposal_draft
from core.views import dashboard, review_queue
from core.workspace_views import billing_report, client_workspace, knowledge_history, lead_summary, retention_queue
from reports.views import report_download
from services.showcase_views import showcase_home, showcase_service, showcase_tour
from website import views as site

admin.site.site_header = "FLOWBIZ operating system"
admin.site.site_title = "FLOWBIZ"
admin.site.index_title = "Records and workflows"



def root(request):
    """Public preview mode: the public home page. Normal mode: the login-protected dashboard."""
    if settings.FLOWBIZ_DEMO_MODE:
        return site.home(request)
    return dashboard(request)


urlpatterns = [
    path("", root, name="dashboard"),
    path("review/", review_queue, name="review_queue"),
    path("clients/<uuid:pk>/", client_workspace, name="client_workspace"),
    path("leads/<uuid:pk>/summary/", lead_summary, name="lead_summary"),
    path("leads/<uuid:pk>/prep/", meeting_prep, name="meeting_prep"),
    path("leads/<uuid:pk>/proposal/", proposal_draft, name="proposal_draft"),
    path("knowledge/<slug:key>/", knowledge_history, name="knowledge_history"),
    path("retention/", retention_queue, name="retention_queue"),
    path("billing/", billing_report, name="billing_report"),
    path("reports/<uuid:pk>/download/", report_download, name="report_download"),
    path("readiness/", readiness_view, name="readiness"),
    path("library/", library_index, name="library_index"),
    path("library/<path:rel>", library_doc, name="library_doc"),
    path("site-content/", site.site_content_review, name="site_content_review"),
    # Public website: only reachable in public preview mode (see core.middleware).
    path("services/", site.services, name="site_services"),
    path("services/<slug:slug>/", site.service_detail, name="site_service"),
    path("how-it-works/", site.how_it_works, name="site_how"),
    path("about/", site.about, name="site_about"),
    path("faq/", site.faq, name="site_faq"),
    path("contact/", site.contact, name="site_contact"),
    path("demo/", showcase_home, name="showcase_home"),
    path("demo/tour/", showcase_tour, name="showcase_tour_start"),
    path("demo/tour/<int:step>/", showcase_tour, name="showcase_tour"),
    path("demo/<slug:code>/", showcase_service, name="showcase_service"),
    path("admin/", admin.site.urls),
]
