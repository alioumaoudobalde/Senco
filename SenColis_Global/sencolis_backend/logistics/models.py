from decimal import Decimal

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone


class Role(models.Model):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "roles"
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("full_name", "Administrateur SenColis")
        extra_fields.setdefault("phone", "+221000000000")
        extra_fields.setdefault("status", User.Status.ACTIVE)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Actif"
        INACTIVE = "INACTIVE", "Inactif"
        SUSPENDED = "SUSPENDED", "Suspendu"

    full_name = models.CharField(max_length=160)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=32, unique=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="users", null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(default=timezone.now)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name", "phone"]

    class Meta:
        db_table = "users"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    photo = models.FileField(upload_to="profiles/", blank=True)
    address = models.TextField(blank=True)
    cni_number = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "profiles"


class Location(models.Model):
    class Type(models.TextChoices):
        COUNTRY = "COUNTRY", "Pays"
        REGION = "REGION", "Region"
        CITY = "CITY", "Ville"
        AREA = "AREA", "Quartier"

    name = models.CharField(max_length=120)
    type = models.CharField(max_length=20, choices=Type.choices)
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True, blank=True, related_name="children")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        db_table = "locations"
        unique_together = ("name", "type", "parent")
        ordering = ["type", "name"]

    def __str__(self):
        return self.name


class RelayPoint(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Actif"
        INACTIVE = "INACTIVE", "Inactif"
        PENDING = "PENDING", "En attente"

    name = models.CharField(max_length=140)
    owner = models.ForeignKey(User, on_delete=models.PROTECT, related_name="relay_points")
    phone = models.CharField(max_length=32)
    region = models.CharField(max_length=120)
    city = models.CharField(max_length=120)
    area = models.CharField(max_length=120, blank=True)
    address_note = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        db_table = "relay_points"
        ordering = ["city", "name"]

    def __str__(self):
        return self.name


class ParcelStatus(models.Model):
    name = models.CharField(max_length=60, unique=True)
    description = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "parcel_status"
        ordering = ["order"]
        verbose_name_plural = "parcel status"

    def __str__(self):
        return self.name


class Parcel(models.Model):
    class Type(models.TextChoices):
        STANDARD = "STANDARD", "Standard"
        FRAGILE = "FRAGILE", "Fragile"
        DOCUMENT = "DOCUMENT", "Document"

    class PaymentStatus(models.TextChoices):
        PENDING = "PENDING", "En attente"
        PAID = "PAID", "Paye"
        FAILED = "FAILED", "Echoue"

    tracking_number = models.CharField(max_length=32, unique=True)
    expeditor = models.ForeignKey(User, on_delete=models.PROTECT, related_name="sent_parcels")
    recipient = models.ForeignKey(User, on_delete=models.PROTECT, related_name="received_parcels")
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.STANDARD)
    weight = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True)
    value = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.ForeignKey(ParcelStatus, on_delete=models.PROTECT, related_name="parcels")
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    delivery_pin = models.CharField(max_length=8, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "parcels"
        ordering = ["-created_at"]

    def __str__(self):
        return self.tracking_number


class Delivery(models.Model):
    class Type(models.TextChoices):
        FIRST_MILE = "FIRST_MILE", "Premier kilometre"
        LINE_HAUL = "LINE_HAUL", "Transit"
        LAST_MILE = "LAST_MILE", "Dernier kilometre"

    class Status(models.TextChoices):
        ASSIGNED = "ASSIGNED", "Assignee"
        COLLECTED = "COLLECTED", "Collectee"
        IN_TRANSIT = "IN_TRANSIT", "En transit"
        DELIVERED = "DELIVERED", "Livree"
        CANCELLED = "CANCELLED", "Annulee"

    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, related_name="deliveries")
    courier = models.ForeignKey(User, on_delete=models.PROTECT, related_name="deliveries")
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.LINE_HAUL)
    from_location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="outgoing_deliveries")
    to_location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="incoming_deliveries")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ASSIGNED)

    class Meta:
        db_table = "deliveries"
        ordering = ["id"]


class Payment(models.Model):
    class Method(models.TextChoices):
        WAVE = "WAVE", "Wave"
        ORANGE_MONEY = "ORANGE_MONEY", "Orange Money"
        CASH = "CASH", "Cash"

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        SUCCESS = "SUCCESS", "Succes"
        FAILED = "FAILED", "Echoue"

    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="XOF")
    method = models.CharField(max_length=20, choices=Method.choices)
    transaction_id = models.CharField(max_length=120, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        db_table = "payments"
        ordering = ["-id"]


class Commission(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        PAID = "PAID", "Payee"

    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, related_name="commissions")
    relay = models.ForeignKey(RelayPoint, on_delete=models.PROTECT, related_name="commissions")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        db_table = "commissions"
        unique_together = ("parcel", "relay")
        ordering = ["-id"]

# Create your models here.
