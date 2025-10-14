from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Booking
from django.utils.timezone import now

# ✅ Auto-update booking status when date is passed
@receiver(post_save, sender=Booking)
def update_booking_status(sender, instance, **kwargs):
    if instance.date < now().date():
        instance.status = 'Completed'
    else:
        instance.status = 'Pending'
    
