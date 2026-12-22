from django.urls import path
from . import views

app_name = 'verification'

urlpatterns = [
    path('', views.index, name='index'),   # main verification page
    path('upload/', views.document_upload, name='upload'),   # form upload page
    # path('verify/', views.verify_document, name='verify_document'),  # single document extraction API
    path('session/<int:session_id>/', views.extraction_result, name='extraction_result'),  # session results
    path('document/<int:doc_id>/', views.document_detail, name='document_detail'),  # individual document detail
    path('result/<int:doc_id>/', views.verification_result, name='result'),  # backwards compatibility
]