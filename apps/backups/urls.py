"""
URLs para el sistema de respaldos
Prefijo: /api/backups/
"""
from django.urls import path
from . import views

urlpatterns = [
    # CRUD de respaldos
    path('', views.backup_list, name='backup-list'),
    path('create/', views.backup_create, name='backup-create'),
    path('stats/', views.backup_stats, name='backup-stats'),
    path('restore/', views.backup_restore, name='backup-restore'),
    path('<int:pk>/', views.backup_detail, name='backup-detail'),
    path('<int:pk>/download/', views.backup_download, name='backup-download'),
    path('<int:pk>/verify/', views.backup_verify, name='backup-verify'),
    path('<int:pk>/delete/', views.backup_delete, name='backup-delete'),
    path('<int:pk>/export/excel/', views.backup_export_excel, name='backup-export-excel'),
    path('<int:pk>/export/pdf/', views.backup_export_pdf, name='backup-export-pdf'),
]
