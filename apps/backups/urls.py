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

    # Restauración de emergencia (sin registros BackupLog)
    path('emergency/files/', views.backup_available_files, name='backup-emergency-files'),
    path('emergency/restore/', views.backup_emergency_restore, name='backup-emergency-restore'),

    path('<str:pk>/', views.backup_detail, name='backup-detail'),
    path('<str:pk>/download/', views.backup_download, name='backup-download'),
    path('<str:pk>/verify/', views.backup_verify, name='backup-verify'),
    path('<str:pk>/delete/', views.backup_delete, name='backup-delete'),
    path('<str:pk>/export/excel/', views.backup_export_excel, name='backup-export-excel'),
    path('<str:pk>/export/pdf/', views.backup_export_pdf, name='backup-export-pdf'),
]
