from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from logistics.models import Delivery, Location, Parcel, RelayPoint, Role
from logistics.services import STATUS_CREE, confirm_payment, ensure_default_statuses, status, tracking_number

User = get_user_model()


class Command(BaseCommand):
    help = "Create demo roles, users, locations, relay points, and one paid parcel."

    def handle(self, *args, **options):
        ensure_default_statuses()
        roles = self.create_roles()
        users = self.create_users(roles)
        locations = self.create_locations()
        relay = self.create_relay(users["relay"])
        parcel = self.create_paid_parcel(users["expeditor"], users["recipient"])
        self.create_delivery(parcel, users["courier"], locations["dakar"], locations["thies"])

        self.stdout.write(self.style.SUCCESS("Demo SenColis creee."))
        self.stdout.write("Comptes de test:")
        self.stdout.write("  Client: client@sencolis.test / Passer123!")
        self.stdout.write("  Relais: relais@sencolis.test / Passer123!")
        self.stdout.write("  Livreur: livreur@sencolis.test / Passer123!")
        self.stdout.write(f"  Relais ID: {relay.id}")
        self.stdout.write(f"  Colis paye: {parcel.tracking_number}")

    def create_roles(self):
        data = {
            "expeditor": "Client expediteur",
            "recipient": "Destinataire",
            "relay": "Agent relais",
            "courier": "Livreur",
            "admin": "Administrateur",
        }
        return {
            name: Role.objects.get_or_create(name=name, defaults={"description": description})[0]
            for name, description in data.items()
        }

    def create_users(self, roles):
        specs = {
            "expeditor": ("Client Demo", "client@sencolis.test", "+221770001001", roles["expeditor"]),
            "recipient": ("Destinataire Demo", "destinataire@sencolis.test", "+221770001002", roles["recipient"]),
            "relay": ("Agent Relais Demo", "relais@sencolis.test", "+221770001003", roles["relay"]),
            "courier": ("Livreur Demo", "livreur@sencolis.test", "+221770001004", roles["courier"]),
        }
        users = {}
        for key, (full_name, email, phone, role) in specs.items():
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"full_name": full_name, "phone": phone, "role": role},
            )
            if created:
                user.set_password("Passer123!")
            user.full_name = full_name
            user.phone = phone
            user.role = role
            user.status = User.Status.ACTIVE
            user.save()
            users[key] = user
        return users

    def create_locations(self):
        dakar, _ = Location.objects.get_or_create(
            name="Dakar",
            type=Location.Type.REGION,
            defaults={"latitude": Decimal("14.716677"), "longitude": Decimal("-17.467686")},
        )
        thies, _ = Location.objects.get_or_create(
            name="Thies",
            type=Location.Type.REGION,
            defaults={"latitude": Decimal("14.791005"), "longitude": Decimal("-16.935860")},
        )
        return {"dakar": dakar, "thies": thies}

    def create_relay(self, owner):
        relay, _ = RelayPoint.objects.get_or_create(
            name="Relais Plateau Demo",
            defaults={
                "owner": owner,
                "phone": owner.phone,
                "region": "Dakar",
                "city": "Dakar",
                "area": "Plateau",
                "address_note": "A cote de la mairie",
                "latitude": Decimal("14.667145"),
                "longitude": Decimal("-17.435957"),
                "status": RelayPoint.Status.ACTIVE,
            },
        )
        relay.owner = owner
        relay.status = RelayPoint.Status.ACTIVE
        relay.save()
        return relay

    def create_paid_parcel(self, expeditor, recipient):
        parcel, created = Parcel.objects.get_or_create(
            tracking_number="SCDEMO0001",
            defaults={
                "expeditor": expeditor,
                "recipient": recipient,
                "type": Parcel.Type.STANDARD,
                "weight": Decimal("2.50"),
                "description": "Colis de demonstration",
                "value": Decimal("25000.00"),
                "status": status(STATUS_CREE),
            },
        )
        if created:
            confirm_payment(parcel, Decimal("2500.00"), "WAVE", "DEMO-TX-0001")
        return parcel

    def create_delivery(self, parcel, courier, from_location, to_location):
        Delivery.objects.get_or_create(
            parcel=parcel,
            courier=courier,
            defaults={
                "type": Delivery.Type.LINE_HAUL,
                "from_location": from_location,
                "to_location": to_location,
                "status": Delivery.Status.ASSIGNED,
            },
        )
