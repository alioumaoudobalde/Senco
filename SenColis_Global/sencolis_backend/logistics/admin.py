from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.db.models import Sum

from .models import Commission, Delivery, Location, Parcel, ParcelStatus, Payment, Profile, RelayPoint, Role, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email", "full_name", "phone", "role_display", "status_badge", "is_staff")
    list_filter = ("role", "status", "is_staff", "created_at")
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
    readonly_fields = ("created_at", "last_login")

    def role_display(self, obj):
        if obj.role:
            return f"👤 {obj.role.name.title()}"
        return "—"
    role_display.short_description = "Rôle"

    def status_badge(self, obj):
        colors = {
            "ACTIVE": "#28a745",
            "INACTIVE": "#6c757d",
            "SUSPENDED": "#dc3545",
        }
        color = colors.get(obj.status, "#000")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display(),
        )
    status_badge.short_description = "Statut"


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "user_count")
    search_fields = ("name",)
    readonly_fields = ("user_count",)

    def user_count(self, obj):
        count = obj.users.count()
        return f"{count} utilisateur{'s' if count != 1 else ''}"
    user_count.short_description = "Nombre d'utilisateurs"


class ProfileInline(admin.TabularInline):
    model = Profile
    extra = 0
    fields = ("photo", "address", "cni_number")
    readonly_fields = ("created_at",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user_email", "cni_number", "created_at")
    search_fields = ("user__full_name", "user__email", "cni_number")
    readonly_fields = ("created_at",)

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = "Utilisateur"


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "parent", "location_count", "latitude", "longitude")
    list_filter = ("type",)
    search_fields = ("name", "parent__name")

    def location_count(self, obj):
        return obj.children.count()
    location_count.short_description = "Sous-emplacements"


@admin.register(RelayPoint)
class RelayPointAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "phone", "city", "area", "status_badge", "commission_total")
    list_filter = ("status", "region", "city", "created_at")
    search_fields = ("name", "owner__full_name", "phone", "city", "area")
    readonly_fields = ("commission_total",)
    fieldsets = (
        ("Info de base", {"fields": ("name", "owner", "phone", "status")}),
        ("Localisation", {"fields": ("region", "city", "area", "address_note", "latitude", "longitude")}),
        ("Commissions", {"fields": ("commission_total",)}),
    )

    def status_badge(self, obj):
        colors = {"ACTIVE": "#28a745", "INACTIVE": "#6c757d", "PENDING": "#ffc107"}
        color = colors.get(obj.status, "#000")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display(),
        )
    status_badge.short_description = "Statut"

    def commission_total(self, obj):
        total = obj.commissions.filter(status="PAID").aggregate(Sum("amount"))["amount__sum"] or 0
        return f"💰 {total} XOF"
    commission_total.short_description = "Commissions payées"


@admin.register(ParcelStatus)
class ParcelStatusAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "description", "parcel_count")
    ordering = ("order",)
    readonly_fields = ("parcel_count",)

    def parcel_count(self, obj):
        count = obj.parcels.count()
        return f"{count} colis"
    parcel_count.short_description = "Nombre de colis"


@admin.register(Parcel)
class ParcelAdmin(admin.ModelAdmin):
    list_display = ("tracking_number", "expeditor_name", "recipient_name", "status_badge", "payment_badge", "weight", "value", "created_at")
    list_filter = ("status", "payment_status", "type", "created_at")
    search_fields = ("tracking_number", "expeditor__full_name", "expeditor__email", "recipient__full_name", "recipient__phone")
    readonly_fields = ("tracking_number", "created_at", "delivery_pin")
    fieldsets = (
        ("Info du colis", {"fields": ("tracking_number", "type", "weight", "description", "value", "created_at")}),
        ("Utilisateurs", {"fields": ("expeditor", "recipient")}),
        ("Statuts", {"fields": ("status", "payment_status")}),
        ("Livraison", {"fields": ("delivery_pin",)}),
    )

    def expeditor_name(self, obj):
        return f"📤 {obj.expeditor.full_name}"
    expeditor_name.short_description = "Expéditeur"

    def recipient_name(self, obj):
        return f"📥 {obj.recipient.full_name}"
    recipient_name.short_description = "Destinataire"

    def status_badge(self, obj):
        colors = {
            "CREE": "#17a2b8",
            "PAYE": "#28a745",
            "DEPOSE_EN_RELAIS": "#ffc107",
            "EN_TRANSIT": "#007bff",
            "ARRIVE_EN_RELAIS": "#fd7e14",
            "LIVRE": "#20c997",
        }
        color = colors.get(obj.status.name if obj.status else "CREE", "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.status.name if obj.status else "—",
        )
    status_badge.short_description = "Statut"

    def payment_badge(self, obj):
        colors = {"PENDING": "#ffc107", "PAID": "#28a745", "FAILED": "#dc3545"}
        color = colors.get(obj.payment_status, "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">💳 {}</span>',
            color,
            obj.get_payment_status_display(),
        )
    payment_badge.short_description = "Paiement"


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("parcel_tracking", "courier_name", "type_display", "status_badge", "from_to_locations")
    list_filter = ("type", "status", "created_at")
    search_fields = ("parcel__tracking_number", "courier__full_name", "courier__email")
    readonly_fields = ("created_at",)

    def parcel_tracking(self, obj):
        return f"📦 {obj.parcel.tracking_number}"
    parcel_tracking.short_description = "Colis"

    def courier_name(self, obj):
        return f"🚚 {obj.courier.full_name}"
    courier_name.short_description = "Livreur"

    def type_display(self, obj):
        icons = {"FIRST_MILE": "🏢", "LINE_HAUL": "🚛", "LAST_MILE": "🚪"}
        return f"{icons.get(obj.type, '📦')} {obj.get_type_display()}"
    type_display.short_description = "Type"

    def status_badge(self, obj):
        colors = {"ASSIGNED": "#17a2b8", "COLLECTED": "#ffc107", "IN_TRANSIT": "#007bff", "DELIVERED": "#28a745", "CANCELLED": "#dc3545"}
        color = colors.get(obj.status, "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display(),
        )
    status_badge.short_description = "Statut"

    def from_to_locations(self, obj):
        return f"{obj.from_location.name} → {obj.to_location.name}"
    from_to_locations.short_description = "Route"


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("parcel_tracking", "amount_display", "method_display", "status_badge", "transaction_id", "created_at")
    list_filter = ("method", "status", "created_at")
    search_fields = ("parcel__tracking_number", "transaction_id")
    readonly_fields = ("transaction_id", "created_at")

    def parcel_tracking(self, obj):
        return f"📦 {obj.parcel.tracking_number}"
    parcel_tracking.short_description = "Colis"

    def amount_display(self, obj):
        return f"💰 {obj.amount} {obj.currency}"
    amount_display.short_description = "Montant"

    def method_display(self, obj):
        icons = {"WAVE": "📱", "ORANGE_MONEY": "📱", "CASH": "💵"}
        return f"{icons.get(obj.method, '💳')} {obj.get_method_display()}"
    method_display.short_description = "Méthode"

    def status_badge(self, obj):
        colors = {"PENDING": "#ffc107", "SUCCESS": "#28a745", "FAILED": "#dc3545"}
        color = colors.get(obj.status, "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display(),
        )
    status_badge.short_description = "Statut"


@admin.register(Commission)
class CommissionAdmin(admin.ModelAdmin):
    list_display = ("parcel_tracking", "relay_name", "amount_display", "status_badge", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("parcel__tracking_number", "relay__name")
    readonly_fields = ("created_at",)

    def parcel_tracking(self, obj):
        return f"📦 {obj.parcel.tracking_number}"
    parcel_tracking.short_description = "Colis"

    def relay_name(self, obj):
        return f"🏪 {obj.relay.name}"
    relay_name.short_description = "Point Relais"

    def amount_display(self, obj):
        return f"💰 {obj.amount} XOF"
    amount_display.short_description = "Commission"

    def status_badge(self, obj):
        colors = {"PENDING": "#ffc107", "PAID": "#28a745"}
        color = colors.get(obj.status, "#6c757d")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_status_display(),
        )
    status_badge.short_description = "Statut"
