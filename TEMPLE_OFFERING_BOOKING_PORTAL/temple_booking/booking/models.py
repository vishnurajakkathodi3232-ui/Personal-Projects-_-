from django.db import models
from django.utils import timezone
from django.db.models.signals import m2m_changed, post_save
from django.db.models import Sum
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils.timezone import now


# ✅ Category Model
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Category Name")

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


# ✅ Offerings Model
class Offering(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="offerings")
    name = models.CharField(max_length=255, unique=True, verbose_name="Offering Name")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Price (₹)")

    def __str__(self):
        return f"{self.name} ({self.category.name}) - ₹{self.price}"


# ✅ Birthstar Choices
BIRTHSTAR_CHOICES = [
    ('Aswathy', 'Aswathy'), ('Bharani', 'Bharani'), ('Karthika', 'Karthika'), ('Rohini', 'Rohini'),
    ('Mageeram', 'Mageeram'), ('Thiruvathira', 'Thiruvathira'), ('Punardam', 'Punardam'), ('Pooyam', 'Pooyam'),
    ('Aayilyam', 'Aayilyam'), ('Magham', 'Magham'), ('Pooram', 'Pooram'), ('Uthram', 'Uthram'),
    ('Atham', 'Atham'), ('Chithira', 'Chithira'), ('Chothi', 'Chothi'), ('Vishakham', 'Vishakham'),
    ('Aneezham', 'Aneezham'), ('Thrikketta', 'Thrikketta'), ('Moolam', 'Moolam'), ('Pooradam', 'Pooradam'),
    ('Uthradam', 'Uthradam'), ('Thiruvonam', 'Thiruvonam'), ('Avittam', 'Avittam'), ('Chathayam', 'Chathayam'),
    ('Pooruruttathi', 'Pooruruttathi'), ('Uthrattathi', 'Uthrattathi'), ('Revathi', 'Revathi')
]

# ✅ Mobile Validator
mobile_validator = RegexValidator(
    regex=r'^\d{10}$',
    message="Enter a valid 10-digit mobile number."
)

# ✅ Booking Status Choices (Fixed)
BOOKING_STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]

# ✅ Booking Model
class Booking(models.Model):
    booking_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    name = models.CharField(max_length=255)
    birthstar = models.CharField(max_length=50, choices=BIRTHSTAR_CHOICES)
    mobile = models.CharField(max_length=10, validators=[mobile_validator])
    date = models.DateField()
    address = models.TextField(blank=True, null=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(default=now)
    payment_status = models.BooleanField(default=False)
    email = models.EmailField()
    booking_status = models.CharField(max_length=20, choices=BOOKING_STATUS_CHOICES, default='pending')
    

    # ✅ Many-to-Many Relationship with Offerings
    offerings = models.ManyToManyField(Offering, related_name="bookings", blank=True)

    class Meta:
        ordering = ["-date", "-created_at"]  # ✅ Orders by recent bookings first

    def __str__(self):
        return f"Booking {self.booking_id} - {self.name} ({self.booking_status})"


# ✅ Signal to Update Total Price Automatically
@receiver(m2m_changed, sender=Booking.offerings.through)
def update_total_price(sender, instance, action, **kwargs):
    if action in ["post_add", "post_remove", "post_clear"]:
        if not hasattr(instance, '_prevent_signal_loop'):  # ✅ Prevent infinite recursion
            instance._prevent_signal_loop = True
            total = instance.offerings.aggregate(total=Sum('price'))['total'] or 0
            if instance.total_price != total:
                instance.total_price = total
                instance.save(update_fields=['total_price'])
            del instance._prevent_signal_loop


# ✅ Signal to Auto-Complete Past Bookings
@receiver(post_save, sender=Booking)
def update_booking_status(sender, instance, **kwargs):
    if instance.date < now().date() and instance.booking_status != 'completed':  # ✅ Fixed case sensitivity
        instance.booking_status = 'completed'
        instance.save(update_fields=['booking_status'])
