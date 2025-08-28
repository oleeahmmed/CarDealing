from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.utils.functional import lazy
from django.templatetags.static import static
static_lazy = lazy(static, str)

UNFOLD = {
    "SITE_TITLE": "Car Detailing Admin",
    "SITE_HEADER": "Car Detailing Admin Panel",
    "SITE_LOGO": static_lazy("images/logo/logo.svg"),
    "SITE_URL": "/",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "ENVIRONMENT": "config.settings.unfold_admin.environment_callback",
    "LOGIN": {
        "image": "images/login-bg.jpg",
        "redirect_after": lambda request: "/",
    },
    # "COLORS": {
    #     "primary": {
    #         "50": "239 246 255",   # blue-50
    #         "100": "219 234 254",  # blue-100
    #         "200": "191 219 254",  # blue-200
    #         "300": "147 197 253",  # blue-300
    #         "400": "96 165 250",   # blue-400
    #         "500": "59 130 246",   # blue-500 (main brand color)
    #         "600": "37 99 235",    # blue-600
    #         "700": "29 78 216",    # blue-700
    #         "800": "30 64 175",    # blue-800
    #         "900": "30 58 138",    # blue-900
    #     },
    #     "secondary": {
    #         "50": "248 250 252",   # slate-50
    #         "100": "241 245 249",  # slate-100
    #         "200": "226 232 240",  # slate-200
    #         "300": "203 213 225",  # slate-300
    #         "400": "148 163 184",  # slate-400
    #         "500": "100 116 139",  # slate-500
    #         "600": "71 85 105",    # slate-600
    #         "700": "51 65 85",     # slate-700
    #         "800": "30 41 59",     # slate-800
    #         "900": "15 23 42",     # slate-900
    #     },
    #     "success": {
    #         "50": "240 253 244",   # green-50
    #         "100": "220 252 231",  # green-100
    #         "200": "187 247 208",  # green-200
    #         "300": "134 239 172",  # green-300
    #         "400": "74 222 128",   # green-400
    #         "500": "34 197 94",    # green-500
    #         "600": "22 163 74",    # green-600
    #         "700": "21 128 61",    # green-700
    #         "800": "22 101 52",    # green-800
    #         "900": "20 83 45",     # green-900
    #     },
    #     "warning": {
    #         "50": "255 251 235",   # amber-50
    #         "100": "254 243 199",  # amber-100
    #         "200": "253 230 138",  # amber-200
    #         "300": "252 211 77",   # amber-300
    #         "400": "251 191 36",   # amber-400
    #         "500": "245 158 11",   # amber-500
    #         "600": "217 119 6",    # amber-600
    #         "700": "180 83 9",     # amber-700
    #         "800": "146 64 14",    # amber-800
    #         "900": "120 53 15",    # amber-900
    #     },
    #     "error": {
    #         "50": "254 242 242",   # red-50
    #         "100": "254 226 226",  # red-100
    #         "200": "254 202 202",  # red-200
    #         "300": "252 165 165",  # red-300
    #         "400": "248 113 113",  # red-400
    #         "500": "239 68 68",    # red-500
    #         "600": "220 38 38",    # red-600
    #         "700": "185 28 28",    # red-700
    #         "800": "153 27 27",    # red-800
    #         "900": "127 29 29",    # red-900
    #     },
    #     "info": {
    #         "50": "240 249 255",   # sky-50
    #         "100": "224 242 254",  # sky-100
    #         "200": "186 230 253",  # sky-200
    #         "300": "125 211 252",  # sky-300
    #         "400": "56 189 248",   # sky-400
    #         "500": "14 165 233",   # sky-500
    #         "600": "2 132 199",    # sky-600
    #         "700": "3 105 161",    # sky-700
    #         "800": "7 89 133",     # sky-800
    #         "900": "12 74 110",    # sky-900
    #     },
    # },
    "THEME": "auto",  # Options: "light", "dark", "auto"
    "STYLES": [
        lambda request: static("admin/css/custom-admin.css"),
    ],
    "SCRIPTS": [
        lambda request: static("admin/js/custom-admin.js"),
    ],
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Data And Analytics"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Dashboard"),
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Authentication"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Users"),
                        "icon": "people",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("User Profiles"),
                        "icon": "person",
                        "link": reverse_lazy("admin:Authentication_userprofile_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Groups"),
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Permissions"),
                        "icon": "lock",
                        "link": reverse_lazy("admin:auth_permission_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
            {
                "title": _("Car Dealing"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Customer Profiles"),
                        "icon": "person",
                        "link": reverse_lazy("admin:cardealing_customerprofile_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Dealer Profiles"),
                        "icon": "business",
                        "link": reverse_lazy("admin:cardealing_dealerprofile_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Commission History"),
                        "icon": "history",
                        "link": reverse_lazy("admin:cardealing_commissionhistory_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Vehicles"),
                        "icon": "directions_car",
                        "link": reverse_lazy("admin:cardealing_vehicle_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Service Categories"),
                        "icon": "category",
                        "link": reverse_lazy("admin:cardealing_servicecategory_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Services"),
                        "icon": "build",
                        "link": reverse_lazy("admin:cardealing_service_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Service Availability"),
                        "icon": "place",
                        "link": reverse_lazy("admin:cardealing_serviceavailability_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Service Slots"),
                        "icon": "schedule",
                        "link": reverse_lazy("admin:cardealing_serviceslot_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Promotions"),
                        "icon": "local_offer",
                        "link": reverse_lazy("admin:cardealing_promotion_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Bookings"),
                        "icon": "event",
                        "link": reverse_lazy("admin:cardealing_booking_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Webhook Configurations"),
                        "icon": "webhook",
                        "link": reverse_lazy("admin:cardealing_webhookconfiguration_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Webhook Events"),
                        "icon": "event_available",
                        "link": reverse_lazy("admin:cardealing_webhookevent_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Webhook Logs"),
                        "icon": "history",
                        "link": reverse_lazy("admin:cardealing_webhooklog_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Payments"),
                        "icon": "payment",
                        "link": reverse_lazy("admin:cardealing_payment_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Payout Requests"),
                        "icon": "account_balance",
                        "link": reverse_lazy("admin:cardealing_payoutrequest_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Virtual Cards"),
                        "icon": "credit_card",
                        "link": reverse_lazy("admin:cardealing_virtualcard_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Balance Transactions"),
                        "icon": "account_balance_wallet",
                        "link": reverse_lazy("admin:cardealing_balancetransaction_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Notifications"),
                        "icon": "notifications",
                        "link": reverse_lazy("admin:cardealing_notification_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Reviews"),
                        "icon": "star",
                        "link": reverse_lazy("admin:cardealing_review_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                    {
                        "title": _("Dealer Verification Documents"),
                        "icon": "verified",
                        "link": reverse_lazy("admin:cardealing_dealerverificationdocument_changelist"),
                        "permission": lambda request: request.user.is_superuser,
                    },
                ],
            },
        ],
    },
}

def environment_callback(request):
    """Return environment info for the admin header"""
    return ["Development", "warning"] if request.get_host() == "localhost:8000" else ["Production", "success"]