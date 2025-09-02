from django.urls import path
from . import views

app_name = 'hr_payroll'

urlpatterns = [
    # General HR Dashboard and Analytics
    path('hr/dashboard/', views.HRDashboardView.as_view(), name='hr_dashboard'),
    path('hr/employee-analytics/', views.EmployeeAnalyticsView.as_view(), name='employee_analytics'),
    path('hr/attendance-analytics/', views.AttendanceAnalyticsView.as_view(), name='attendance_analytics'),
    path('hr/search/', views.SearchView.as_view(), name='search'),
    
    # ZKTeco Device Management
    path('zkteco/dashboard/', views.ZKDashboardView.as_view(), name='zkteco_dashboard'),
    path('zkteco/devices/', views.ZKDeviceListView.as_view(), name='zkteco_device_list'),
    path('zkteco/devices/<int:pk>/', views.ZKDeviceDetailView.as_view(), name='zkteco_device_detail'),
    path('zkteco/devices/<int:pk>/test-connection/', views.ZKDeviceConnectionTestView.as_view(), name='zkteco_test_connection'),
    path('zkteco/devices/<int:pk>/import-employees/', views.ZKEmployeeImportView.as_view(), name='zkteco_import_employees'),
    path('zkteco/devices/<int:pk>/import-attendance/', views.ZKAttendanceImportView.as_view(), name='zkteco_import_attendance'),
    path('zkteco/devices/<int:pk>/sync-attendance-preview/', views.ZKAttendanceSyncPreviewView.as_view(), name='zkteco_sync_attendance_preview'),
]