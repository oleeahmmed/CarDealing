from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Count, Q
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView, ListView, DetailView, View
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib import messages
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.mixins import PermissionRequiredMixin
from .models import (
    Employee, Department, Designation, Attendance, 
    LeaveApplication, ZkDevice, AttendanceLog
)
from .zkteco_device_manager import (
    ZKTecoConnectionChecker,
    ZKTecoEmployeeImporter,
    ZKTecoAttendanceImporter
)

@method_decorator(staff_member_required, name='dispatch')
class HRDashboardView(PermissionRequiredMixin, TemplateView):
    template_name = 'admin/hr_dashboard.html'
    permission_required = 'hr_payroll.view_dashboard'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Optimize queries using annotate and select_related
        context.update({
            'total_employees': Employee.objects.filter(is_active=True).count(),
            'total_departments': Department.objects.count(),
            'total_designations': Designation.objects.count(),
            'active_devices': ZkDevice.objects.filter(is_active=True).count(),
        })
        
        # Today's attendance
        today = timezone.now().date()
        today_attendance = Attendance.objects.filter(date=today).aggregate(
            present=Count('id', filter=Q(status='P')),
            absent=Count('id', filter=Q(status='A')),
            leave=Count('id', filter=Q(status='L'))
        )
        context.update({
            'today_present': today_attendance['present'] or 0,
            'today_absent': today_attendance['absent'] or 0,
            'today_leave': today_attendance['leave'] or 0,
        })
        
        # Pending leave applications
        context['pending_leaves'] = LeaveApplication.objects.filter(status='pending').count()
        
        # Department-wise employee count
        dept_stats = Department.objects.annotate(
            employee_count=Count('employee', filter=Q(employee__is_active=True))
        ).values('name', 'employee_count')
        context['department_stats'] = list(dept_stats)
        
        # Recent attendance logs
        context['recent_logs'] = AttendanceLog.objects.select_related('employee', 'device').order_by('-timestamp')[:10]
        
        return context

@method_decorator(staff_member_required, name='dispatch')
class EmployeeAnalyticsView(PermissionRequiredMixin, TemplateView):
    template_name = 'admin/employee_analytics.html'
    permission_required = 'hr_payroll.view_employee_analytics'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Employee by department
        dept_data = Department.objects.annotate(
            count=Count('employee', filter=Q(employee__is_active=True))
        ).values('name', 'count')
        context['dept_chart_data'] = {
            'labels': [item['name'] for item in dept_data],
            'data': [item['count'] for item in dept_data]
        }
        
        # Employee by designation
        desig_data = Employee.objects.filter(is_active=True).values('designation__name').annotate(
            count=Count('id')
        )
        context['desig_chart_data'] = {
            'labels': [item['designation__name'] for item in desig_data],
            'data': [item['count'] for item in desig_data]
        }
        
        return context

@method_decorator(staff_member_required, name='dispatch')
class AttendanceAnalyticsView(PermissionRequiredMixin, TemplateView):
    template_name = 'admin/attendance_analytics.html'
    permission_required = 'hr_payroll.view_attendance_analytics'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get date range from GET parameters or default to last 30 days
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=30)
        
        if 'start_date' in self.request.GET and 'end_date' in self.request.GET:
            try:
                start_date = datetime.strptime(self.request.GET['start_date'], '%Y-%m-%d').date()
                end_date = datetime.strptime(self.request.GET['end_date'], '%Y-%m-%d').date()
            except ValueError:
                pass
        
        # Daily attendance statistics
        daily_attendance = Attendance.objects.filter(
            date__gte=start_date, date__lte=end_date
        ).values('date').annotate(
            present=Count('id', filter=Q(status='P')),
            absent=Count('id', filter=Q(status='A')),
            leave=Count('id', filter=Q(status='L'))
        ).order_by('date')
        
        context['daily_attendance_chart'] = {
            'labels': [item['date'].strftime('%Y-%m-%d') for item in daily_attendance],
            'present_data': [item['present'] for item in daily_attendance],
            'absent_data': [item['absent'] for item in daily_attendance],
            'leave_data': [item['leave'] for item in daily_attendance],
        }

        # Overall attendance summary
        overall_stats = Attendance.objects.filter(
            date__gte=start_date, date__lte=end_date
        ).aggregate(
            total_present=Count('id', filter=Q(status='P')),
            total_absent=Count('id', filter=Q(status='A')),
            total_leave=Count('id', filter=Q(status='L'))
        )
        
        context['overall_attendance_summary'] = {
            'total_present': overall_stats['total_present'] or 0,
            'total_absent': overall_stats['total_absent'] or 0,
            'total_leave': overall_stats['total_leave'] or 0,
        }
        
        return context

@method_decorator(staff_member_required, name='dispatch')
class SearchView(PermissionRequiredMixin, TemplateView):
    template_name = 'admin/search.html'
    permission_required = 'hr_payroll.view_search'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get('q', '')
        if query:
            context['employees'] = Employee.objects.filter(
                Q(name__icontains=query) | Q(employee_id__icontains=query),
                is_active=True
            ).select_related('department', 'designation')[:50]
        else:
            context['employees'] = []
        return context

@method_decorator(staff_member_required, name='dispatch')
class ZKAttendanceSyncPreviewView(PermissionRequiredMixin, TemplateView):
    template_name = 'attendance_sync_preview.html'
    permission_required = 'hr_payroll.sync_attendance'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sync_data = self.request.session.get('attendance_sync_data', [])
        context['sync_data'] = sync_data
        context['device_id'] = self.kwargs.get('pk')
        return context

    def post(self, request, *args, **kwargs):
        sync_data = request.session.get('attendance_sync_data', [])
        device_id = self.kwargs.get('pk')
        if not sync_data:
            messages.error(request, _("No attendance data found in session. Please sync again."))
            return redirect(reverse('hr_payroll:zkteco_device_detail', kwargs={'pk': device_id}))

        success_count = 0
        error_count = 0

        try:
            device = ZkDevice.objects.get(id=device_id)
            importer = ZKTecoAttendanceImporter()
            success_count, error_count, message = importer.import_attendance_logs(device, sync_data[0]['logs'])
            if success_count > 0:
                messages.success(request, f"Successfully imported {success_count} attendance logs.")
            if error_count > 0:
                messages.error(request, f"Failed to import {error_count} attendance logs. Check logs for details.")
        except ZkDevice.DoesNotExist:
            error_count = len([log for log in sync_data[0]['logs'] if log.get('status') == 'Ready to Import'])
            messages.error(request, f"Device not found.")
        except Exception as e:
            error_count = len([log for log in sync_data[0]['logs'] if log.get('status') == 'Ready to Import'])
            messages.error(request, f"Error importing logs: {str(e)}")

        # Clear session data
        if 'attendance_sync_data' in request.session:
            del request.session['attendance_sync_data']
            request.session.modified = True

        return redirect(reverse('hr_payroll:zkteco_device_detail', kwargs={'pk': device_id}))

@method_decorator(staff_member_required, name='dispatch')
class ZKDashboardView(PermissionRequiredMixin, TemplateView):
    template_name = 'zkteco/dashboard.html'
    permission_required = 'hr_payroll.view_zkteco_dashboard'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get statistics
        context['total_devices'] = ZkDevice.objects.filter(is_active=True).count()
        context['total_employees'] = Employee.objects.filter(is_active=True).count()
        
        # Recent attendance logs (last 24 hours)
        yesterday = timezone.now() - timedelta(days=1)
        context['recent_attendance'] = AttendanceLog.objects.filter(
            timestamp__gte=yesterday
        ).count()
        
        # Devices by company
        context['devices_by_company'] = ZkDevice.objects.filter(
            is_active=True
        ).values('company__name').annotate(
            device_count=Count('id')
        )
        
        return context

@method_decorator(staff_member_required, name='dispatch')
class ZKDeviceListView(PermissionRequiredMixin, ListView):
    model = ZkDevice
    template_name = 'zkteco/device_list.html'
    context_object_name = 'devices'
    paginate_by = 20
    permission_required = 'hr_payroll.view_zkdevice'
    
    def get_queryset(self):
        queryset = ZkDevice.objects.select_related('company')
        
        # Filter by company if specified
        company_id = self.request.GET.get('company')
        if company_id:
            queryset = queryset.filter(company_id=company_id)
        
        # Filter by active status
        is_active = self.request.GET.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active == 'true')
        
        return queryset.order_by('-created_at')

@method_decorator(staff_member_required, name='dispatch')
class ZKDeviceDetailView(PermissionRequiredMixin, DetailView):
    model = ZkDevice
    template_name = 'zkteco/device_detail.html'
    context_object_name = 'device'
    permission_required = 'hr_payroll.view_zkdevice'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        device = self.get_object()
        
        # Get employees associated with this device's company
        context['employees'] = Employee.objects.filter(
            company=device.company,
            is_active=True
        ).count()
        
        # Get recent attendance logs from this device
        context['recent_logs'] = AttendanceLog.objects.filter(
            device=device
        ).select_related('employee').order_by('-timestamp')[:10]
        
        # Get attendance count for last 7 days
        week_ago = timezone.now() - timedelta(days=7)
        context['weekly_attendance'] = AttendanceLog.objects.filter(
            device=device,
            timestamp__gte=week_ago
        ).count()
        
        return context

@method_decorator(staff_member_required, name='dispatch')
class ZKDeviceConnectionTestView(PermissionRequiredMixin, View):
    permission_required = 'hr_payroll.test_zkdevice_connection'
    
    def post(self, request, pk):
        device = get_object_or_404(ZkDevice, pk=pk)
        checker = ZKTecoConnectionChecker()
        
        result = checker.check_single_connection(device)
        
        return JsonResponse({
            'success': result['success'],
            'message': result['message'],
            'device_name': device.name
        })

@method_decorator(staff_member_required, name='dispatch')
class ZKEmployeeImportView(PermissionRequiredMixin, View):
    permission_required = 'hr_payroll.import_employees'
    
    def post(self, request, pk):
        device = get_object_or_404(ZkDevice, pk=pk)
        importer = ZKTecoEmployeeImporter()
        
        try:
            results = importer.import_from_single_device(device)
            
            return JsonResponse({
                'success': True,
                'imported_count': results['imported_count'],
                'updated_count': results['updated_count'],
                'error_count': results['error_count'],
                'message': f"Successfully processed employees from {device.name}"
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f"Error importing employees: {str(e)}"
            })

@method_decorator(staff_member_required, name='dispatch')
class ZKAttendanceImportView(PermissionRequiredMixin, View):
    permission_required = 'hr_payroll.import_attendance'
    
    def post(self, request, pk):
        device = get_object_or_404(ZkDevice, pk=pk)
        importer = ZKTecoAttendanceImporter()
        
        try:
            results = importer.import_from_single_device(device)
            
            return JsonResponse({
                'success': True,
                'imported_count': results['imported_count'],
                'error_count': results['error_count'],
                'message': f"Successfully imported attendance from {device.name}"
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f"Error importing attendance: {str(e)}"
            })

@method_decorator(staff_member_required, name='dispatch')
class ZKAttendanceSyncView(PermissionRequiredMixin, View):
    permission_required = 'hr_payroll.sync_attendance'
    
    def post(self, request, pk):
        device = get_object_or_404(ZkDevice, pk=pk)
        importer = ZKTecoAttendanceImporter()
        
        try:
            success, logs, message = importer.sync_attendance_data(device)
            if success:
                request.session['attendance_sync_data'] = [{
                    'device_id': device.id,
                    'device_name': device.name,
                    'logs': logs
                }]
                request.session.modified = True
                messages.success(request, message)
                return redirect(reverse('hr_payroll:zkteco_sync_attendance_preview', kwargs={'pk': pk}))
            else:
                messages.error(request, message)
                return redirect(reverse('hr_payroll:zkteco_device_detail', kwargs={'pk': pk}))
        except Exception as e:
            messages.error(request, f"Error syncing attendance: {str(e)}")
            return redirect(reverse('hr_payroll:zkteco_device_detail', kwargs={'pk': pk}))