from django.urls import path
from .views import ReportExportView, ReportListView

urlpatterns = [
    path("", ReportListView.as_view(), name="report-list"),
    path("export/<str:report_type>/", ReportExportView.as_view(), name="report-export"),
]
