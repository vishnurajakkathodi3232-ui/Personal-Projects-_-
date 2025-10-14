from django.contrib import admin
from .models import Donation  # Import your Donation model

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('name', 'mobile', 'donation_type', 'amount', 'created_at')  # Changed 'donation_date' to 'created_at'
    search_fields = ('name', 'mobile', 'donation_type')
    list_filter = ('donation_type', 'created_at')  # Changed 'donation_date' to 'created_at'
