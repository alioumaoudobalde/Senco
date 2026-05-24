from django.db.models import Sum
from rest_framework import permissions, status as http_status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Commission, Delivery, Location, Parcel, ParcelStatus, Payment, Profile, RelayPoint, Role, User
from .permissions import IsAdminOrReadOnly, IsAdminRole, IsCourierRole, IsRelayRole
from .serializers import (
    ClientParcelCreateSerializer,
    CommissionSerializer,
    DeliverySerializer,
    LocationSerializer,
    ParcelSerializer,
    ParcelStatusSerializer,
    PaymentSerializer,
    PaymentWebhookSerializer,
    PinDeliverySerializer,
    ProfileSerializer,
    RegisterSerializer,
    RelayPointSerializer,
    RoleSerializer,
    UserSerializer,
)
from .services import arrive_at_relay, confirm_payment, deposit_at_relay, ensure_default_statuses, mark_in_transit, deliver_with_pin


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdminOrReadOnly]


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("role")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=http_status.HTTP_201_CREATED)


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.select_related("user")
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return self.queryset
        return self.queryset.filter(user=self.request.user)


class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.select_related("parent")
    serializer_class = LocationSerializer
    permission_classes = [IsAdminOrReadOnly]


class RelayPointViewSet(viewsets.ModelViewSet):
    queryset = RelayPoint.objects.select_related("owner")
    serializer_class = RelayPointSerializer
    permission_classes = [IsAdminOrReadOnly]


class ParcelStatusViewSet(viewsets.ModelViewSet):
    queryset = ParcelStatus.objects.all()
    serializer_class = ParcelStatusSerializer
    permission_classes = [IsAdminOrReadOnly]


class ParcelViewSet(viewsets.ModelViewSet):
    queryset = Parcel.objects.select_related("expeditor", "recipient", "status")
    serializer_class = ParcelSerializer

    def get_permissions(self):
        if self.action == "track":
            return [permissions.AllowAny()]
        if self.action == "deposit":
            return [IsRelayRole()]
        if self.action in {"transit", "arrive"}:
            return [IsCourierRole()]
        if self.action in {"create", "update", "partial_update", "destroy"}:
            return [IsAdminRole()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = self.queryset
        user = self.request.user
        if self.action in {"deposit", "transit", "arrive"}:
            return queryset
        if not user.is_authenticated or user.is_staff:
            return queryset
        if user.role and user.role.name == "admin":
            return queryset
        return queryset.filter(expeditor=user) | queryset.filter(recipient=user)

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny], url_path="track/(?P<tracking_number>[^/.]+)")
    def track(self, request, tracking_number=None):
        parcel = get_object_or_404(Parcel.objects.select_related("expeditor", "recipient", "status"), tracking_number=tracking_number)
        return Response(self.get_serializer(parcel).data)

    @action(detail=True, methods=["post"], url_path="deposit")
    def deposit(self, request, pk=None):
        parcel = deposit_at_relay(self.get_object())
        return Response(self.get_serializer(parcel).data)

    @action(detail=True, methods=["post"], url_path="transit")
    def transit(self, request, pk=None):
        parcel = mark_in_transit(self.get_object())
        return Response(self.get_serializer(parcel).data)

    @action(detail=True, methods=["post"], url_path="arrive")
    def arrive(self, request, pk=None):
        parcel = arrive_at_relay(self.get_object())
        return Response(self.get_serializer(parcel).data)


class ClientParcelCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ClientParcelCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        parcel = serializer.save()
        return Response(ClientParcelCreateSerializer(parcel).data, status=http_status.HTTP_201_CREATED)


class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = Delivery.objects.select_related("parcel", "courier", "from_location", "to_location")
    serializer_class = DeliverySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff or (self.request.user.role and self.request.user.role.name == "admin"):
            return self.queryset
        return self.queryset.filter(courier=self.request.user)

    @action(detail=False, methods=["get"], url_path="mine")
    def mine(self, request):
        deliveries = self.get_queryset().filter(courier=request.user)
        return Response(self.get_serializer(deliveries, many=True).data)


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related("parcel")
    serializer_class = PaymentSerializer
    permission_classes = [IsAdminRole]


class CommissionViewSet(viewsets.ModelViewSet):
    queryset = Commission.objects.select_related("parcel", "relay")
    serializer_class = CommissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = self.queryset
        user = self.request.user
        if user.is_staff or (user.role and user.role.name == "admin"):
            return queryset
        if user.role and user.role.name == "relay":
            return queryset.filter(relay__owner=user)
        return queryset.none()

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        relay_id = request.query_params.get("relay_id")
        qs = self.get_queryset()
        if relay_id:
            qs = qs.filter(relay_id=relay_id)
        total = qs.aggregate(total=Sum("amount"))["total"] or 0
        return Response({"total": total, "items": self.get_serializer(qs, many=True).data})


class PaymentWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PaymentWebhookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        parcel = Parcel.objects.get(tracking_number=serializer.validated_data["tracking_number"])
        confirm_payment(
            parcel=parcel,
            amount=serializer.validated_data["amount"],
            method=serializer.validated_data["method"],
            transaction_id=serializer.validated_data["transaction_id"],
        )
        return Response({"status": "ok", "tracking_number": parcel.tracking_number})


class DeliverWithPinView(APIView):
    permission_classes = [IsRelayRole]

    def post(self, request):
        serializer = PinDeliverySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        parcel = Parcel.objects.get(tracking_number=serializer.validated_data["tracking_number"])
        relay_id = serializer.validated_data.get("relay_id")
        if relay_id:
            relay = RelayPoint.objects.get(id=relay_id)
        else:
            relay = get_object_or_404(RelayPoint, owner=request.user, status=RelayPoint.Status.ACTIVE)
        deliver_with_pin(parcel, relay, serializer.validated_data["pin"])
        return Response(ParcelSerializer(parcel).data)


@api_view(["POST"])
@permission_classes([IsAdminRole])
def seed_reference_data(request):
    ensure_default_statuses()
    for name, description in [
        ("expeditor", "Client expediteur"),
        ("recipient", "Destinataire"),
        ("relay", "Agent relais"),
        ("courier", "Livreur"),
        ("admin", "Administrateur"),
    ]:
        Role.objects.get_or_create(name=name, defaults={"description": description})
    return Response({"status": "seeded"}, status=http_status.HTTP_201_CREATED)

# Create your views here.
