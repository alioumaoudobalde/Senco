from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ClientParcelCreateView,
    CommissionViewSet,
    DeliverWithPinView,
    DeliveryViewSet,
    LocationViewSet,
    ParcelStatusViewSet,
    ParcelViewSet,
    PaymentViewSet,
    PaymentWebhookView,
    ProfileViewSet,
    RelayPointViewSet,
    RoleViewSet,
    MeView,
    RegisterView,
    UserViewSet,
    seed_reference_data,
)

router = DefaultRouter()
router.register("roles", RoleViewSet)
router.register("users", UserViewSet)
router.register("profiles", ProfileViewSet)
router.register("locations", LocationViewSet)
router.register("relay-points", RelayPointViewSet)
router.register("parcel-status", ParcelStatusViewSet)
router.register("parcels", ParcelViewSet)
router.register("deliveries", DeliveryViewSet)
router.register("payments", PaymentViewSet)
router.register("commissions", CommissionViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/me/", MeView.as_view(), name="me"),
    path("client/parcels/", ClientParcelCreateView.as_view(), name="client-parcel-create"),
    path("webhooks/payment/", PaymentWebhookView.as_view(), name="payment-webhook"),
    path("relay/deliver-with-pin/", DeliverWithPinView.as_view(), name="deliver-with-pin"),
    path("seed/", seed_reference_data, name="seed-reference-data"),
]
