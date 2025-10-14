from django.db import models
from django.core.validators import RegexValidator

# ✅ Define donation types separately for reusability
DONATION_CHOICES = [
    ('Annadhanam', 'Annadhanam'),
    ('General Donation', 'General Donation')
]

class Donation(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField(blank=True)
    
    # ✅ Mobile number validation (Only digits allowed)
    mobile = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^\d{10,15}$', message="Enter a valid mobile number")]
    )
    
    email = models.EmailField()
    donation_type = models.CharField(max_length=20, choices=DONATION_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)  # ✅ Timestamp when created

    def __str__(self):
        return f"{self.name} - ₹{self.amount}"
