from decimal import Decimal

from django.test import TestCase

from .models import Commission, Parcel, RelayPoint, Role, User
from .services import (
    STATUS_ARRIVE_EN_RELAIS,
    STATUS_CREE,
    STATUS_DEPOSE_EN_RELAIS,
    STATUS_EN_TRANSIT,
    STATUS_LIVRE,
    STATUS_PAYE,
    arrive_at_relay,
    confirm_payment,
    deliver_with_pin,
    deposit_at_relay,
    ensure_default_statuses,
    mark_in_transit,
    status,
    tracking_number,
)


class ParcelLifecycleTests(TestCase):
    def setUp(self):
        ensure_default_statuses()
        self.role = Role.objects.create(name="tester", description="Tests")
        self.expeditor = User.objects.create_user(
            email="expeditor@sencolis.test",
            password="pass12345",
            full_name="Expeditor",
            phone="+221770000001",
            role=self.role,
        )
        self.recipient = User.objects.create_user(
            email="recipient@sencolis.test",
            password="pass12345",
            full_name="Recipient",
            phone="+221770000002",
            role=self.role,
        )
        self.relay = RelayPoint.objects.create(
            name="Relais Test",
            owner=self.expeditor,
            phone="+221770000003",
            region="Dakar",
            city="Dakar",
            status=RelayPoint.Status.ACTIVE,
        )
        self.parcel = Parcel.objects.create(
            tracking_number=tracking_number(),
            expeditor=self.expeditor,
            recipient=self.recipient,
            type=Parcel.Type.STANDARD,
            weight=Decimal("1.50"),
            value=Decimal("10000.00"),
            status=status(STATUS_CREE),
        )

    def test_full_lifecycle_generates_commission(self):
        confirm_payment(self.parcel, Decimal("1500.00"), "WAVE", "TX-1")
        self.parcel.refresh_from_db()
        self.assertEqual(self.parcel.status.name, STATUS_PAYE)

        deposit_at_relay(self.parcel)
        self.parcel.refresh_from_db()
        self.assertEqual(self.parcel.status.name, STATUS_DEPOSE_EN_RELAIS)

        mark_in_transit(self.parcel)
        self.parcel.refresh_from_db()
        self.assertEqual(self.parcel.status.name, STATUS_EN_TRANSIT)

        arrive_at_relay(self.parcel)
        self.parcel.refresh_from_db()
        pin = self.parcel.delivery_pin
        self.assertEqual(self.parcel.status.name, STATUS_ARRIVE_EN_RELAIS)
        self.assertTrue(pin)

        deliver_with_pin(self.parcel, self.relay, pin)
        self.parcel.refresh_from_db()
        self.assertEqual(self.parcel.status.name, STATUS_LIVRE)
        self.assertEqual(Commission.objects.count(), 1)

# Create your tests here.
