from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Commission, Delivery, Location, Parcel, ParcelStatus, Payment, Profile, RelayPoint, Role
from .services import STATUS_CREE, ensure_default_statuses, status, tracking_number

User = get_user_model()


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "name", "description"]


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "full_name", "email", "phone", "password", "role", "role_name", "status", "created_at"]
        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        return User.objects.create_user(password=password, **validated_data)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "full_name", "email", "phone", "password", "created_at"]
        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):
        role, _ = Role.objects.get_or_create(
            name="expeditor",
            defaults={"description": "Client expediteur"},
        )
        return User.objects.create_user(role=role, **validated_data)


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["id", "user", "photo", "address", "cni_number", "created_at"]
        read_only_fields = ["id", "created_at"]


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "name", "type", "parent", "latitude", "longitude"]


class RelayPointSerializer(serializers.ModelSerializer):
    class Meta:
        model = RelayPoint
        fields = [
            "id", "name", "owner", "phone", "region", "city", "area",
            "address_note", "latitude", "longitude", "status",
        ]


class ParcelStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParcelStatus
        fields = ["id", "name", "description", "order"]


class ParcelSerializer(serializers.ModelSerializer):
    status_name = serializers.CharField(source="status.name", read_only=True)

    class Meta:
        model = Parcel
        fields = [
            "id", "tracking_number", "expeditor", "recipient", "type", "weight",
            "description", "value", "status", "status_name", "payment_status", "created_at",
        ]
        read_only_fields = ["id", "tracking_number", "status", "status_name", "payment_status", "created_at"]

    def create(self, validated_data):
        ensure_default_statuses()
        validated_data["tracking_number"] = tracking_number()
        validated_data["status"] = status(STATUS_CREE)
        return super().create(validated_data)


class ClientParcelCreateSerializer(serializers.ModelSerializer):
    recipient_full_name = serializers.CharField(write_only=True, max_length=160)
    recipient_email = serializers.EmailField(write_only=True)
    recipient_phone = serializers.CharField(write_only=True, max_length=32)
    status_name = serializers.CharField(source="status.name", read_only=True)

    class Meta:
        model = Parcel
        fields = [
            "id", "tracking_number", "recipient_full_name", "recipient_email",
            "recipient_phone", "type", "weight", "description", "value",
            "status_name", "payment_status", "created_at",
        ]
        read_only_fields = ["id", "tracking_number", "status_name", "payment_status", "created_at"]

    def create(self, validated_data):
        ensure_default_statuses()
        recipient_data = {
            "full_name": validated_data.pop("recipient_full_name"),
            "email": validated_data.pop("recipient_email"),
            "phone": validated_data.pop("recipient_phone"),
        }
        recipient_role, _ = Role.objects.get_or_create(
            name="recipient",
            defaults={"description": "Destinataire"},
        )
        try:
            recipient = User.objects.get(email=recipient_data["email"])
            updates = []
            for field in ["full_name", "phone"]:
                if getattr(recipient, field) != recipient_data[field]:
                    setattr(recipient, field, recipient_data[field])
                    updates.append(field)
            if updates:
                recipient.save(update_fields=updates)
        except User.DoesNotExist:
            recipient = User.objects.create_user(
                **recipient_data,
                role=recipient_role,
                password=None,
            )
            recipient.set_unusable_password()
            recipient.save(update_fields=["password"])

        return Parcel.objects.create(
            **validated_data,
            expeditor=self.context["request"].user,
            recipient=recipient,
            tracking_number=tracking_number(),
            status=status(STATUS_CREE),
        )


class DeliverySerializer(serializers.ModelSerializer):
    tracking_number = serializers.CharField(source="parcel.tracking_number", read_only=True)
    from_location_name = serializers.CharField(source="from_location.name", read_only=True)
    to_location_name = serializers.CharField(source="to_location.name", read_only=True)

    class Meta:
        model = Delivery
        fields = [
            "id", "parcel", "tracking_number", "courier", "type",
            "from_location", "from_location_name", "to_location", "to_location_name", "status",
        ]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "parcel", "amount", "currency", "method", "transaction_id", "status"]


class CommissionSerializer(serializers.ModelSerializer):
    tracking_number = serializers.CharField(source="parcel.tracking_number", read_only=True)

    class Meta:
        model = Commission
        fields = ["id", "parcel", "tracking_number", "relay", "amount", "status"]


class PaymentWebhookSerializer(serializers.Serializer):
    tracking_number = serializers.CharField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    method = serializers.ChoiceField(choices=Payment.Method.choices)
    transaction_id = serializers.CharField()


class TrackingSerializer(serializers.Serializer):
    tracking_number = serializers.CharField()


class PinDeliverySerializer(serializers.Serializer):
    tracking_number = serializers.CharField()
    relay_id = serializers.IntegerField(required=False)
    pin = serializers.CharField(min_length=4, max_length=8)
