from django.dispatch import receiver
from djoser.signals import user_activated  # documented in Djoser signals :contentReference[oaicite:4]{index=4}

@receiver(user_activated)
def mark_email_verified(sender, user, request, **kwargs):
    if not user.is_email_verified:
        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])
