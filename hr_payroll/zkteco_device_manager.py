from django.contrib import messages
from django.http import JsonResponse
from django.views import View
from django.shortcuts import redirect
from django.utils import timezone
from django.db import transaction
from zk import ZK
from zk.exception import ZKNetworkError, ZKErrorResponse
import logging
from django.utils.dateparse import parse_datetime
from .models import ZkDevice, Employee, AttendanceLog, Company, Department, Designation, ShiftType

logger = logging.getLogger(__name__)

class ZKTecoConnectionChecker(View):
    """Class-based view for checking ZKTeco device connections"""
    
    def post(self, request):
        device_ids = request.POST.getlist('_selected_action')
        
        if not device_ids:
            messages.error(request, "No devices selected.")
            return redirect('admin:hr_payroll_zkteco_device_list')
        
        devices = ZkDevice.objects.filter(id__in=device_ids)
        results = self.check_multiple_devices(devices)
        
        for result in results:
            if result['success']:
                messages.success(request, f"{result['device_name']}: {result['message']}")
            else:
                messages.error(request, f"{result['device_name']}: {result['message']}")
        
        return redirect('admin:hr_payroll_zkteco_device_list')
    
    def check_multiple_devices(self, devices):
        """Check connection to multiple ZKTeco devices"""
        results = []
        for device in devices:
            result = self.check_single_connection(device)
            results.append(result)
        return results
    
    def check_single_connection(self, device):
        """Check connection to a single ZKTeco device"""
        try:
            password = int(device.password) if device.password and str(device.password).isdigit() else 0
            zk = ZK(device.ip_address, port=device.port, timeout=30, password=password, force_udp=True, ommit_ping=True)
            conn = zk.connect()
            
            if conn:
                device_info = conn.get_device_name()
                user_count = len(conn.get_users())
                attendance_count = len(conn.get_attendance())
                conn.disconnect()
                
                return {
                    'device_name': device.name,
                    'success': True,
                    'message': f'Connected successfully. Device: {device_info}, Users: {user_count}, Attendance: {attendance_count}'
                }
            else:
                logger.error(f"Failed to connect to device {device.name} at {device.ip_address}")
                return {
                    'device_name': device.name,
                    'success': False,
                    'message': 'Failed to establish connection'
                }
                
        except ZKNetworkError as e:
            logger.error(f"Network error for device {device.name}: {str(e)}")
            return {
                'device_name': device.name,
                'success': False,
                'message': f'Network error: {str(e)}'
            }
        except ZKErrorResponse as e:
            logger.error(f"ZK error for device {device.name}: {str(e)}")
            return {
                'device_name': device.name,
                'success': False,
                'message': f'ZK error: {str(e)}'
            }
        except Exception as e:
            logger.error(f"Unexpected error for device {device.name}: {str(e)}")
            return {
                'device_name': device.name,
                'success': False,
                'message': f'Unexpected error: {str(e)}'
            }

class ZKTecoEmployeeImporter(View):
    """Class-based view for importing employees from ZKTeco devices"""
    
    def post(self, request):
        device_ids = request.POST.getlist('_selected_action')
        
        if not device_ids:
            messages.error(request, "No devices selected.")
            return redirect('admin:hr_payroll_zkteco_device_list')
        
        devices = ZkDevice.objects.filter(id__in=device_ids)
        results = self.import_from_multiple_devices(devices)
        
        total_imported = sum(result['imported_count'] for result in results)
        total_updated = sum(result['updated_count'] for result in results)
        total_errors = sum(result['error_count'] for result in results)
        
        messages.info(request, 
            f"Total: {total_imported} employees imported, {total_updated} employees updated, {total_errors} errors")
        
        return redirect('admin:hr_payroll_zkteco_device_list')
    
    def import_from_multiple_devices(self, devices):
        """Import employees from multiple ZKTeco devices"""
        results = []
        for device in devices:
            try:
                result = self.import_from_single_device(device)
                results.append({
                    'device_name': device.name,
                    'imported_count': result['imported_count'],
                    'updated_count': result['updated_count'],
                    'error_count': result['error_count'],
                    'message': f"Imported {result['imported_count']} new, updated {result['updated_count']} existing employees"
                })
            except Exception as e:
                logger.error(f"Error importing employees from device {device.name}: {str(e)}")
                results.append({
                    'device_name': device.name,
                    'imported_count': 0,
                    'updated_count': 0,
                    'error_count': 1,
                    'message': f"Error: {str(e)}"
                })
        return results
    
    def import_from_single_device(self, device):
        """Import employees from a single ZKTeco device"""
        imported_count = 0
        updated_count = 0
        error_count = 0
        
        try:
            password = int(device.password) if device.password and str(device.password).isdigit() else 0
            zk = ZK(device.ip_address, port=device.port, timeout=30, password=password, force_udp=True, ommit_ping=True)
            conn = zk.connect()
            
            if not conn:
                raise Exception("Failed to connect to device")
            
            users = conn.get_users()
            conn.disconnect()
            
            default_company = self.get_default_company(device)
            default_department = self.get_default_department(device.company)
            default_designation = self.get_default_designation(device.company)
            default_shift = self.get_default_shift(device.company)
            
            if not all([default_company, default_department, default_designation, default_shift]):
                raise Exception("Required default values (company, department, designation, or shift) not found")
            
            with transaction.atomic():
                for user in users:
                    try:
                        employee, created = Employee.objects.get_or_create(
                            zktiko_id=str(user.uid),
                            defaults={
                                'company': default_company,
                                'department': default_department,
                                'designation': default_designation,
                                'default_shift': default_shift,
                                'employee_id': user.user_id or f"EMP{user.uid}",
                                'name': user.name or f"User {user.uid}",
                                'expected_working_hours': 8.0,
                                'overtime_grace_minutes': 30,
                                'is_active': True
                            }
                        )
                        
                        if created:
                            imported_count += 1
                            logger.info(f"Created new employee: {employee.name} (ZK ID: {user.uid})")
                        else:
                            employee.name = user.name or employee.name
                            employee.employee_id = user.user_id or employee.employee_id
                            employee.is_active = True
                            employee.save()
                            updated_count += 1
                            logger.info(f"Updated employee: {employee.name} (ZK ID: {user.uid})")
                            
                    except Exception as e:
                        logger.error(f"Error processing user {user.uid}: {str(e)}")
                        error_count += 1
                        continue
            
            return {
                'imported_count': imported_count,
                'updated_count': updated_count,
                'error_count': error_count
            }
            
        except Exception as e:
            logger.error(f"Error importing employees from device {device.name}: {str(e)}")
            raise e
    
    def get_default_company(self, device):
        """Get default company for the device"""
        if device.company:
            return device.company
        company = Company.objects.first()
        if not company:
            raise Exception("No company found for default assignment")
        return company
    
    def get_default_department(self, company):
        """Get or create default department"""
        department, created = Department.objects.get_or_create(
            company=company,
            name="General",
            defaults={'code': 'GEN', 'description': 'Default department for imported employees'}
        )
        return department
    
    def get_default_designation(self, company):
        """Get or create default designation"""
        designation, created = Designation.objects.get_or_create(
            company=company,
            name="Employee",
            defaults={'code': 'EMP', 'description': 'Default designation for imported employees'}
        )
        return designation
    
    def get_default_shift(self, company):
        """Get default shift"""
        shift = ShiftType.objects.filter(company=company).first()
        if not shift:
            raise Exception("No shift found for default assignment")
        return shift

class ZKTecoAttendanceImporter(View):
    """Class-based view for importing attendance logs from ZKTeco devices"""
    
    def post(self, request):
        device_ids = request.POST.getlist('_selected_action')
        
        if not device_ids:
            messages.error(request, "No devices selected.")
            return redirect('admin:hr_payroll_zkteco_device_list')
        
        devices = ZkDevice.objects.filter(id__in=device_ids)
        results = self.import_from_multiple_devices(devices)
        
        total_imported = sum(result['imported_count'] for result in results)
        total_errors = sum(result['error_count'] for result in results)
        
        messages.info(request, f"Total: {total_imported} attendance records imported, {total_errors} errors")
        
        return redirect('admin:hr_payroll_zkteco_device_list')
    
    def import_from_multiple_devices(self, devices):
        """Import attendance logs from multiple ZKTeco devices"""
        results = []
        for device in devices:
            try:
                result = self.import_from_single_device(device)
                results.append({
                    'device_name': device.name,
                    'imported_count': result['imported_count'],
                    'error_count': result['error_count'],
                    'message': f"Imported {result['imported_count']} attendance records"
                })
            except Exception as e:
                logger.error(f"Error importing attendance from device {device.name}: {str(e)}")
                results.append({
                    'device_name': device.name,
                    'imported_count': 0,
                    'error_count': 1,
                    'message': f"Error: {str(e)}"
                })
        return results
    
    def import_from_single_device(self, device):
        """Import attendance logs from a single ZKTeco device"""
        imported_count = 0
        error_count = 0
        
        try:
            success, logs, message = self.sync_attendance_data(device)
            if not success:
                raise Exception(message)
            
            success_count, error_count, message = self.import_attendance_logs(device, logs)
            return {
                'imported_count': success_count,
                'error_count': error_count
            }
            
        except Exception as e:
            logger.error(f"Error importing attendance from device {device.name}: {str(e)}")
            raise e
    
    def sync_attendance_data(self, device):
        """Syncs attendance data from the ZK device and returns a list of logs for preview"""
        try:
            password = int(device.password) if device.password and str(device.password).isdigit() else 0
            zk = ZK(device.ip_address, port=device.port, timeout=30, password=password, force_udp=True, ommit_ping=True)
            conn = zk.connect()
            if not conn:
                logger.error(f"Failed to connect to device {device.name} at {device.ip_address}")
                return False, [], "Connection failed"

            attendance_logs = conn.get_attendance()
            logger.info(f"Retrieved {len(attendance_logs)} logs from {device.name}")

            logs = []
            for log in attendance_logs:
                try:
                    employee_id = str(log.user_id)
                    employee = None
                    try:
                        employee = Employee.objects.get(
                            company=device.company,
                            zktiko_id=employee_id
                        )
                    except Employee.DoesNotExist:
                        try:
                            employee = Employee.objects.get(
                                company=device.company,
                                employee_id=employee_id
                            )
                        except Employee.DoesNotExist:
                            logger.warning(f"Employee not found for zktiko_id/employee_id: {employee_id}")
                            logs.append({
                                'user_id': employee_id,
                                'employee_id': None,
                                'employee_name': getattr(log, 'name', '') or "Unknown",
                                'timestamp': log.timestamp.isoformat() if log.timestamp else None,
                                'status': "Not Matched"
                            })
                            continue

                    if not AttendanceLog.objects.filter(
                        employee=employee,
                        timestamp=log.timestamp,
                        device=device
                    ).exists():
                        logs.append({
                            'user_id': employee_id,
                            'employee_id': employee.employee_id,
                            'employee_name': employee.name,
                            'timestamp': log.timestamp.isoformat() if log.timestamp else None,
                            'status': "Ready to Import"
                        })
                    else:
                        logs.append({
                            'user_id': employee_id,
                            'employee_id': employee.employee_id,
                            'employee_name': employee.name,
                            'timestamp': log.timestamp.isoformat() if log.timestamp else None,
                            'status': "Duplicate"
                        })

                except Exception as log_error:
                    logger.error(f"Error processing log for user {employee_id}: {str(log_error)}")
                    logs.append({
                        'user_id': employee_id,
                        'employee_id': None,
                        'employee_name': getattr(log, 'name', '') or "Unknown",
                        'timestamp': log.timestamp.isoformat() if log.timestamp else None,
                        'status': f"Error: {str(log_error)}"
                    })

            conn.disconnect()
            device.last_synced = timezone.now()
            device.save()
            logger.info(f"Successfully synced {len(logs)} logs from {device.name}")
            return True, logs, "Successfully synced attendance data"

        except ZKNetworkError as e:
            logger.error(f"Network error with {device.name}: {str(e)}")
            return False, [], f"Network error: {str(e)}"
        except ZKErrorResponse as e:
            logger.error(f"ZK error from {device.name}: {str(e)}")
            return False, [], f"ZK error: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error syncing from {device.name}: {str(e)}")
            return False, [], f"Unexpected error: {str(e)}"

    def import_attendance_logs(self, device, logs):
        """Imports the provided attendance logs into the AttendanceLog model"""
        success_count = 0
        error_count = 0

        with transaction.atomic():
            for log in logs:
                if log.get('status') != "Ready to Import":
                    logger.info(f"Skipping log with status {log.get('status')} for user_id {log.get('user_id')}")
                    continue

                try:
                    employee = Employee.objects.get(
                        company=device.company,
                        employee_id=log['employee_id']
                    )
                    timestamp = parse_datetime(log['timestamp']) if log['timestamp'] else None
                    if not timestamp:
                        logger.error(f"Invalid timestamp for employee_id {log['employee_id']}: {log['timestamp']}")
                        error_count += 1
                        continue

                    if not AttendanceLog.objects.filter(
                        employee=employee,
                        timestamp=timestamp,
                        device=device
                    ).exists():
                        AttendanceLog.objects.create(
                            employee=employee,
                            timestamp=timezone.make_aware(timestamp) if not timezone.is_aware(timestamp) else timestamp,
                            source_type='device',
                            device=device
                        )
                        success_count += 1
                        logger.info(f"Imported log for employee {employee.employee_id} at {timestamp}")
                    else:
                        logger.info(f"Skipped duplicate log for employee {employee.employee_id} at {timestamp}")
                except Employee.DoesNotExist:
                    logger.error(f"Employee not found for employee_id: {log['employee_id']}")
                    error_count += 1
                except Exception as e:
                    logger.error(f"Error importing log for employee_id {log['employee_id']}: {str(e)}")
                    error_count += 1

        message = f"Imported {success_count} logs successfully. {error_count} errors occurred."
        return success_count, error_count, message

def check_device_connections(modeladmin, request, queryset):
    """Admin action to check device connections"""
    device_ids = [str(device.id) for device in queryset]
    request.POST = request.POST.copy()
    request.POST.setlist('_selected_action', device_ids)
    
    checker = ZKTecoConnectionChecker()
    return checker.post(request)

check_device_connections.short_description = "Check device connections"

def import_employees_from_devices(modeladmin, request, queryset):
    """Admin action to import employees from devices"""
    device_ids = [str(device.id) for device in queryset]
    request.POST = request.POST.copy()
    request.POST.setlist('_selected_action', device_ids)
    
    importer = ZKTecoEmployeeImporter()
    return importer.post(request)

import_employees_from_devices.short_description = "Import employees from devices"

def import_attendance_from_devices(modeladmin, request, queryset):
    """Admin action to import attendance logs from devices"""
    device_ids = [str(device.id) for device in queryset]
    request.POST = request.POST.copy()
    request.POST.setlist('_selected_action', device_ids)
    
    importer = ZKTecoAttendanceImporter()
    return importer.post(request)

import_attendance_from_devices.short_description = "Import attendance logs from devices"