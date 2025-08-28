from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User, Group, Permission
from unfold.admin import ModelAdmin
from .models import UserProfile

admin.site.unregister(User)
admin.site.unregister(Group)

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'

class UserAdmin(BaseUserAdmin, ModelAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_user_type', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'profile__user_type')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    
    def get_user_type(self, obj):
        return obj.profile.get_user_type_display() if hasattr(obj, 'profile') else 'N/A'
    get_user_type.short_description = 'User Type'

@admin.register(UserProfile)
class UserProfileAdmin(ModelAdmin):
    list_display = ('user', 'user_type', 'phone_number', 'is_verified', 'created_at')
    list_filter = ('user_type', 'is_verified', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone_number')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {'fields': ('user', 'user_type')}),
        ('Personal info', {'fields': ('phone_number', 'address', 'date_of_birth')}),
        ('Status', {'fields': ('is_verified',)}),
        ('Important dates', {'fields': ('created_at', 'updated_at')}),
    )

@admin.register(Group)
class GroupAdmin(ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    filter_horizontal = ('permissions',)
    fieldsets = (
        (None, {
            'fields': ('name', 'permissions')
        }),
    )

@admin.register(Permission)
class PermissionAdmin(ModelAdmin):
    list_display = ('name', 'codename', 'content_type')
    search_fields = ('name', 'codename')
    list_filter = ('content_type',)
    fieldsets = (
        (None, {
            'fields': ('name', 'codename', 'content_type')
        }),
    )

admin.site.register(User, UserAdmin)
