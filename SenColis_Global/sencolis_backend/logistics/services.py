import random
from decimal import Decimal

from django.db import transaction
from django.utils.crypto import get_random_string
from rest_framework import serializers

from .models import Commission, Parcel, ParcelStatus, Payment
from .tasks import send_pin_sms


STATUS_CREE = "CREE"
STATUS_PAYE = "PAYE"
STATUS_DEPOSE_EN_RELAIS = "DEPOSE_EN_RELAIS"
STATUS_EN_TRANSIT = "EN_TRANSIT"
STATUS_ARRIVE_EN_RELAIS = "ARRIVE_EN_RELAIS"
STATUS_LIVRE = "LIVRE"


def tracking_number():
    return f"SC{get_random_string(10, allowed_chars='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')}"


def status(name):
    return ParcelStatus.objects.get(name=name)


def ensure_default_statuses():
    labels = [
        (STATUS_CREE, "Colis cree", 1),
        (STATUS_PAYE, "Paiement confirme", 2),
        (STATUS_DEPOSE_EN_RELAIS, "Depose au relais de depart", 3),
        (STATUS_EN_TRANSIT, "En transit avec un livreur", 4),
        (STATUS_ARRIVE_EN_RELAIS, "Arrive au relais final", 5),
        (STATUS_LIVRE, "Livre au destinataire", 6),
    ]
    for name, description, order in labels:
        ParcelStatus.objects.get_or_create(
            name=name,
            defaults={"description": description, "order": order},
        )


def transition(parcel, expected, target):
    if parcel.status.name != expected:
        raise serializers.ValidationError(
            {"status": f"Transition invalide: attendu {expected}, statut actuel {parcel.status.name}."}
        )
    parcel.status = status(target)
    parcel.save(update_fields=["status"])
    return parcel


@transaction.atomic
def confirm_payment(parcel, amount, method, transaction_id):
    Payment.objects.update_or_create(
        transaction_id=transaction_id,
        defaults={
            "parcel": parcel,
            "amount": amount,
            "currency": "XOF",
            "method": method,
            "status": Payment.Status.SUCCESS,
        },
    )
    parcel.payment_status = Parcel.PaymentStatus.PAID
    parcel.status = status(STATUS_PAYE)
    parcel.save(update_fields=["payment_status", "status"])
    return parcel


def deposit_at_relay(parcel):
    return transition(parcel, STATUS_PAYE, STATUS_DEPOSE_EN_RELAIS)


def mark_in_transit(parcel):
    return transition(parcel, STATUS_DEPOSE_EN_RELAIS, STATUS_EN_TRANSIT)


def arrive_at_relay(parcel):
    if parcel.status.name != STATUS_EN_TRANSIT:
        raise serializers.ValidationError({"status": "Le colis doit etre en transit."})
    parcel.status = status(STATUS_ARRIVE_EN_RELAIS)
    parcel.delivery_pin = str(random.randint(100000, 999999))
    parcel.save(update_fields=["status", "delivery_pin"])
    send_pin_sms.delay(parcel.recipient.phone, parcel.tracking_number, parcel.delivery_pin)
    return parcel


@transaction.atomic
def deliver_with_pin(parcel, relay, pin):
    if parcel.status.name != STATUS_ARRIVE_EN_RELAIS:
        raise serializers.ValidationError({"status": "Le colis n'est pas disponible pour livraison."})
    if parcel.delivery_pin != pin:
        raise serializers.ValidationError({"pin": "Code PIN invalide."})
    parcel.status = status(STATUS_LIVRE)
    parcel.delivery_pin = ""
    parcel.save(update_fields=["status", "delivery_pin"])
    commission_amount = max(parcel.value * Decimal("0.02"), Decimal("500.00"))
    Commission.objects.get_or_create(
        parcel=parcel,
        relay=relay,
        defaults={"amount": commission_amount, "status": Commission.Status.PENDING},
    )
    return parcel
