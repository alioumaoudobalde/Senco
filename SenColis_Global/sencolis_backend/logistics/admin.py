from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Commission, Delivery, Location, Parcel, ParcelStatus, Payment, Profile, RelayPoint, Role, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email", "full_name", "phone", "role", "status", "is_staff")
    list_filter = ("role", "status", "is_staff")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Infos", {"fields": ("full_name", "phone", "role", "status")}),
        ("Permissions", {"fields": ("is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "created_at")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "full_name", "phone", "password1", "password2")}),
    )
    search_fields = ("email", "full_name", "phone")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "cni_number", "created_at")
    search_fields = ("user__full_name", "user__email", "cni_number")


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "parent", "latitude", "longitude")
    list_filter = ("type",)
    search_fields = ("name",)


@admin.register(RelayPoint)
class RelayPointAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "phone", "city", "area", "status")
    list_filter = ("status", "region", "city")
    search_fields = ("name", "owner__full_name", "phone", "city", "area")


@admin.register(ParcelStatus)
class ParcelStatusAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "description")
    ordering = ("order",)


@admin.register(Parcel)
class ParcelAdmin(admin.ModelAdmin):
    list_display = ("tracking_number", "expeditor", "recipient", "status", "payment_status", "weight", "value", "created_at")
    list_filter = ("status", "payment_status", "type")
    search_fields = ("tracking_number", "expeditor__full_name", "recipient__full_name", "recipient__phone")
    readonly_fields = ("tracking_number", "created_at")


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("parcel", "courier", "type", "from_location", "to_location", "status")
    list_filter = ("type", "status")
    search_fields = ("parcel__tracking_number", "courier__full_name")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("parcel", "amount", "currency", "method", "transaction_id", "status")
    list_filter = ("method", "status")
    search_fields = ("parcel__tracking_number", "transaction_id")


@admin.register(Commission)
class CommissionAdmin(admin.ModelAdmin):
    list_display = ("parcel", "relay", "amount", "status")
    list_filter = ("status",)
    search_fields = ("parcel__tracking_number", "relay__name")

# Register your models here.
