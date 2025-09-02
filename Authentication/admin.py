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



from django.contrib.admin.widgets import FilteredSelectMultiple
from django.utils.translation import gettext_lazy as _

from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
from django import forms
from django.contrib.sites.models import Site
# আগে যদি ডিফল্টভাবে রেজিস্টার্ড থাকে, আনরেজিস্টার করো (সেফ)
# আগে যদি ডিফল্টভাবে রেজিস্টার্ড থাকে, আনরেজিস্টার করো (সেফ)
for m in (SocialAccount, SocialApp, SocialToken):
    try:
        admin.site.unregister(m)
    except admin.sites.NotRegistered:
        pass

# ---- SocialAccount ----
@admin.register(SocialAccount)
class SocialAccountAdmin(ModelAdmin):
    list_display = ("id", "user", "provider", "uid", "last_login")
    search_fields = ("user__username", "user__email", "provider", "uid")
    list_filter = ("provider",)
    raw_id_fields = ("user",)
    fieldsets = (
        (_("Account"), {"fields": (("user", "provider", "uid"),)}),
        (_("Meta"), {"fields": (("last_login", "date_joined"),)}),
        (_("Profile Data"), {"fields": (("extra_data",),)}),
    )
    readonly_fields = ("extra_data", "last_login", "date_joined")

# ---- SocialApp ----
class SocialAppAdminForm(forms.ModelForm):
    class Meta:
        model = SocialApp
        fields = "__all__"
        widgets = {
            'sites': FilteredSelectMultiple(_("Sites"), is_stacked=False)
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "sites" in self.fields:
            self.fields["sites"].help_text = _("Select the sites where this app is active.")

@admin.register(SocialApp)
class SocialAppAdmin(ModelAdmin):
    form = SocialAppAdminForm
    list_display = ("id", "name", "provider", "client_id")
    search_fields = ("name", "provider", "client_id")
    list_filter = ("provider",)
    filter_horizontal = ("sites",)  # Multi-select widget for sites
    raw_id_fields = ()  # raw_id_fields থেকে sites সরানো হয়েছে, কারণ filter_horizontal ব্যবহার করা হচ্ছে

    def get_fieldsets(self, request, obj=None):
        fieldsets = [
            (_("App Info"), {
                "fields": (("name", "provider"), ("client_id", "secret"))
            }),
            (_("Configuration"), {
                "fields": ("key",),
            }),
            (_("Sites"), {
                "fields": ("sites",),
                "description": _("Select the sites where this social app will be active.")
            }),
        ]
        return fieldsets

# ---- SocialToken ----
@admin.register(SocialToken)
class SocialTokenAdmin(ModelAdmin):
    list_display = ("id", "account", "app", "expires_at")
    search_fields = ("account__user__username", "account__uid", "app__name")
    list_filter = ("app__provider", "expires_at")
    raw_id_fields = ("account", "app")
    fieldsets = (
        (_("Token"), {"fields": (("account", "app"), ("token", "token_secret"), ("expires_at",))}),
    )
    readonly_fields = ()

# ---- Site ----
try:
    admin.site.unregister(Site)
except admin.sites.NotRegistered:
    pass

@admin.register(Site)
class SiteAdmin(ModelAdmin):
    list_display = ("id", "domain", "name")
    search_fields = ("domain", "name")
    fieldsets = (
        (_("Site Info"), {"fields": (("domain", "name"),)}),
    )