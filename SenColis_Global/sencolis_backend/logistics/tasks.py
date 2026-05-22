from celery import shared_task


@shared_task
def send_pin_sms(phone, tracking_number, pin):
    message = f"SenColis: votre colis {tracking_number} est arrive. Code PIN: {pin}."
    # Wire Africa's Talking here in production with settings.AFRICASTALKING_*.
    print(f"[SMS] {phone}: {message}")
    return {"phone": phone, "message": message}
