from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import (
    CustomerProfile,
    DealerProfile,
    Vehicle,
    ServiceCategory,
    Service,
    ServiceAvailability,
    ServiceSlot,
    Booking,
    Promotion,
    WebhookConfiguration,
    WebhookEvent,
    WebhookLog,
    Payment,
    PayoutRequest,
    VirtualCard,
    BalanceTransaction,
    Notification,
    Review,
    DealerVerificationDocument,
    CommissionHistory,
)
from Authentication.models import UserProfile

class DealerVerificationDocumentInline(admin.StackedInline):
    model = DealerVerificationDocument
    extra = 1
    fields = ['document_type', 'document_file', 'status', 'admin_notes', 'reviewed_by', 'reviewed_at']
    readonly_fields = ['uploaded_at', 'reviewed_at']
    can_delete = True

@admin.register(CustomerProfile)
class CustomerProfileAdmin(ModelAdmin):
    list_display = ['user', 'user_type', 'date_of_birth', 'city', 'preferred_notification_method', 'created_at']
    list_filter = ['preferred_notification_method', 'city', 'created_at']
    search_fields = ['user__username', 'user__email', 'city', 'postal_code']
    fieldsets = (
        (None, {
            'fields': ('user', 'date_of_birth', 'preferred_notification_method')
        }),
        ('Address Details', {
            'fields': ('address', 'city', 'postal_code')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['user']

    def user_type(self, obj):
        return obj.user.profile.user_type if hasattr(obj.user, 'profile') else 'N/A'
    user_type.short_description = 'User Type'

@admin.register(DealerProfile)
class DealerProfileAdmin(ModelAdmin):
    list_display = ['user', 'user_type', 'business_name', 'city', 'commission_percentage', 'is_approved', 'rating', 'created_at']
    list_filter = ['is_approved', 'city', 'has_external_website', 'created_at']
    search_fields = ['user__username', 'user__email', 'business_name', 'business_license', 'city']
    fieldsets = (
        (None, {
            'fields': ('user', 'business_name', 'business_license', 'commission_percentage', 'is_approved')
        }),
        ('Address Details', {
            'fields': ('address', 'city', 'postal_code', 'latitude', 'longitude', 'service_radius')
        }),
        ('Banking Information', {
            'fields': ('bank_account_name', 'bank_account_number', 'bank_name', 'bank_routing_number')
        }),
        ('Webhook Integration', {
            'fields': ('has_external_website', 'webhook_url', 'webhook_secret')
        }),
        ('Metrics', {
            'fields': ('rating', 'total_reviews', 'current_balance')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at', 'rating', 'total_reviews', 'current_balance']
    autocomplete_fields = ['user']
    inlines = [DealerVerificationDocumentInline]

    def user_type(self, obj):
        return obj.user.profile.user_type if hasattr(obj.user, 'profile') else 'N/A'
    user_type.short_description = 'User Type'

@admin.register(CommissionHistory)
class CommissionHistoryAdmin(ModelAdmin):
    list_display = ['dealer', 'commission_percentage', 'effective_date', 'created_at']
    list_filter = ['effective_date', 'created_at']
    search_fields = ['dealer__user__username', 'reason']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'commission_percentage', 'effective_date', 'reason')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']
    autocomplete_fields = ['dealer']

@admin.register(Vehicle)
class VehicleAdmin(ModelAdmin):
    list_display = ['owner', 'make', 'model', 'year', 'license_plate', 'is_primary']
    list_filter = ['fuel_type', 'is_primary', 'created_at']
    search_fields = ['owner__username', 'make', 'model', 'license_plate', 'vin']
    fieldsets = (
        (None, {
            'fields': ('owner', 'make', 'model', 'year', 'color', 'license_plate', 'vin', 'fuel_type', 'is_primary')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['owner']

@admin.register(ServiceCategory)
class ServiceCategoryAdmin(ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'icon', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']

@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    list_display = ['name', 'dealer', 'category', 'base_price', 'is_active', 'created_at']
    list_filter = ['is_active', 'category', 'created_at']
    search_fields = ['name', 'description', 'dealer__username']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'category', 'name', 'description', 'base_price', 'estimated_duration', 'max_concurrent_slots', 'is_active')
        }),
        ('External Tracking', {
            'fields': ('external_service_id', 'is_synced_from_external')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['dealer', 'category']

@admin.register(ServiceAvailability)
class ServiceAvailabilityAdmin(ModelAdmin):
    list_display = ['service', 'location', 'start_date', 'end_date', 'is_active', 'created_at']
    list_filter = ['is_active', 'start_date', 'created_at']
    search_fields = ['service__name', 'location']
    fieldsets = (
        (None, {
            'fields': ('service', 'start_date', 'end_date', 'location', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']
    autocomplete_fields = ['service']

@admin.register(ServiceSlot)
class ServiceSlotAdmin(ModelAdmin):
    list_display = ['service', 'start_time', 'end_time', 'is_available', 'slot_number']
    list_filter = ['is_available', 'start_time', 'created_at']
    search_fields = ['service__name', 'external_slot_id']
    fieldsets = (
        (None, {
            'fields': ('service', 'start_time', 'end_time', 'is_available', 'slot_number')
        }),
        ('External Tracking', {
            'fields': ('external_slot_id', 'is_synced_from_external')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['service']

@admin.register(Promotion)
class PromotionAdmin(ModelAdmin):
    list_display = ['code', 'description', 'discount_percentage', 'discount_amount', 'is_active', 'created_at']
    list_filter = ['is_active', 'start_date', 'end_date', 'created_at']
    search_fields = ['code', 'description']
    fieldsets = (
        (None, {
            'fields': ('code', 'description', 'discount_percentage', 'discount_amount', 'start_date', 'end_date', 'is_active', 'max_uses', 'current_uses')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']

@admin.register(Booking)
class BookingAdmin(ModelAdmin):
    list_display = ['customer', 'service_slot', 'vehicle', 'source', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'source', 'booking_for', 'created_at']
    search_fields = ['customer__username', 'service_slot__service__name', 'vehicle__license_plate']
    fieldsets = (
        (None, {
            'fields': ('customer', 'service_slot', 'vehicle', 'promotion', 'source', 'booking_for', 'status')
        }),
        ('Financial Details', {
            'fields': ('total_amount', 'platform_commission', 'dealer_amount')
        }),
        ('Additional Information', {
            'fields': ('friend_vehicle_info', 'special_instructions', 'cancellation_reason', 'dealer_response_deadline')
        }),
        ('External Tracking', {
            'fields': ('external_booking_id', 'is_synced_from_external')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['customer', 'service_slot', 'vehicle', 'promotion']

@admin.register(WebhookConfiguration)
class WebhookConfigurationAdmin(ModelAdmin):
    list_display = ['dealer', 'endpoint_url', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['dealer__username', 'endpoint_url']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'endpoint_url', 'secret_key', 'is_active', 'subscribed_events')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['dealer']

@admin.register(WebhookEvent)
class WebhookEventAdmin(ModelAdmin):
    list_display = ['dealer', 'event_type', 'status', 'retry_count', 'created_at']
    list_filter = ['event_type', 'status', 'created_at']
    search_fields = ['dealer__username', 'event_type', 'external_id']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'event_type', 'event_data', 'external_id', 'status')
        }),
        ('Retry Information', {
            'fields': ('error_message', 'retry_count', 'max_retries')
        }),
        ('Metadata', {
            'fields': ('created_at', 'processed_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'processed_at']
    autocomplete_fields = ['dealer']

@admin.register(WebhookLog)
class WebhookLogAdmin(ModelAdmin):
    list_display = ['webhook_event', 'request_url', 'response_status_code', 'created_at']
    list_filter = ['response_status_code', 'created_at']
    search_fields = ['webhook_event__event_type', 'request_url']
    fieldsets = (
        (None, {
            'fields': ('webhook_event', 'request_url', 'request_headers', 'request_body')
        }),
        ('Response Details', {
            'fields': ('response_status_code', 'response_headers', 'response_body', 'execution_time_ms')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'response_headers', 'response_body', 'execution_time_ms']
    autocomplete_fields = ['webhook_event']

@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ['booking', 'transaction_id', 'payment_method', 'amount', 'status', 'created_at']
    list_filter = ['status', 'payment_method', 'payment_gateway', 'created_at']
    search_fields = ['booking__id', 'transaction_id']
    fieldsets = (
        (None, {
            'fields': ('booking', 'payment_gateway', 'transaction_id', 'payment_method', 'virtual_card', 'amount', 'currency', 'status')
        }),
        ('Response Details', {
            'fields': ('gateway_response', 'processed_at')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'processed_at']
    autocomplete_fields = ['booking', 'virtual_card']

@admin.register(PayoutRequest)
class PayoutRequestAdmin(ModelAdmin):
    list_display = ['dealer', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['dealer__username', 'amount']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'amount', 'status', 'bank_details')
        }),
        ('Admin Details', {
            'fields': ('admin_notes', 'processed_by', 'processed_at')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'processed_at']
    autocomplete_fields = ['dealer', 'processed_by']

@admin.register(VirtualCard)
class VirtualCardAdmin(ModelAdmin):
    list_display = ['dealer', 'card_number', 'balance', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['dealer__username', 'card_number', 'external_card_id']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'card_number', 'expiry_date', 'cvv', 'balance', 'is_active', 'external_card_id')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['dealer']

@admin.register(BalanceTransaction)
class BalanceTransactionAdmin(ModelAdmin):
    list_display = ['dealer', 'transaction_type', 'amount', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['dealer__user__username', 'description']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'transaction_type', 'amount', 'description', 'related_booking', 'related_payout')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']
    autocomplete_fields = ['dealer', 'related_booking', 'related_payout']

@admin.register(Notification)
class NotificationAdmin(ModelAdmin):
    list_display = ['recipient', 'message_preview', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['recipient__username', 'message']
    fieldsets = (
        (None, {
            'fields': ('recipient', 'message', 'is_read')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']
    autocomplete_fields = ['recipient']

    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message'

@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ['customer', 'dealer', 'booking', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['customer__username', 'dealer__username', 'comment']
    fieldsets = (
        (None, {
            'fields': ('customer', 'dealer', 'booking', 'rating', 'comment')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at']
    autocomplete_fields = ['customer', 'dealer', 'booking']

@admin.register(DealerVerificationDocument)
class DealerVerificationDocumentAdmin(ModelAdmin):
    list_display = ['dealer', 'document_type', 'status', 'uploaded_at']
    list_filter = ['document_type', 'status', 'uploaded_at']
    search_fields = ['dealer__user__username', 'document_type']
    fieldsets = (
        (None, {
            'fields': ('dealer', 'document_type', 'document_file', 'status')
        }),
        ('Admin Review', {
            'fields': ('admin_notes', 'reviewed_by', 'reviewed_at')
        }),
        ('Metadata', {
            'fields': ('uploaded_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['uploaded_at', 'reviewed_at']
    autocomplete_fields = ['dealer', 'reviewed_by']