from django.urls import path
from .views import UploadView, HistoryView, DataView, SummaryView
from .pdf_views import generate_report

urlpatterns = [
    path('upload/', UploadView.as_view(), name='upload'),
    path('history/', HistoryView.as_view(), name='history'),
    path('data/<int:id>/', DataView.as_view(), name='data'),
    path('summary/<int:id>/', SummaryView.as_view(), name='summary'),
    path('report/<int:dataset_id>/', generate_report, name='generate_report'),
]
