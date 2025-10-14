from django.contrib import admin
from django.db.models import Sum
from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from django.contrib.admin.widgets import FilteredSelectMultiple
from django import forms
from django.utils.timezone import now
from .models import Offering, Booking, Category

# ✅ Custom Booking Status Filter
class BookingStatusFilter(admin.SimpleListFilter):
    title = "Booking Status"
    parameter_name = "booking_status"

    def lookups(self, request, model_admin):
        return [
            ('pending', 'Pending'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ]  # ✅ Hardcoded choices to avoid missing attribute error

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(booking_status=self.value())  # ✅ Ensure correct filtering

# ✅ Category Admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')  
    search_fields = ('name',)

# ✅ Offering Admin
@admin.register(Offering)
class OfferingAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price')
    list_filter = ('category',)
    search_fields = ('name',)
    
# ✅ Booking Form (For JavaScript Price Update)
class BookingAdminForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = '__all__'

    offerings = forms.ModelMultipleChoiceField(
        queryset=Offering.objects.all().order_by('-id'),  # ✅ Show latest offerings first
        widget=FilteredSelectMultiple("Offerings", is_stacked=False)
    )

    date = forms.DateField(
        widget=forms.widgets.DateInput(attrs={'type': 'date', 'min': (now().date().isoformat())}),
        help_text="Bookings can be made from tomorrow onwards."
    )

    class Media:
        js = ('admin/js/update_total_price.js',)  # ✅ JavaScript for price update

# ✅ Booking Admin Panel
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    form = BookingAdminForm

    list_display = ('booking_id', 'name', 'birthstar', 'mobile', 'email', 'date', 'display_total_price', 'booking_status')  # ✅ Fixed status field
    list_filter = ('date', 'birthstar', BookingStatusFilter)  # ✅ Using custom filter
    search_fields = ('name', 'mobile', 'email')
    ordering = ['-booking_id']  # ✅ Show newest bookings first
    
    readonly_fields = ('booking_id', 'total_price')  # ✅ Prevent manual editing

    fieldsets = (
        ('Booking Details', {
            'fields': ('name', 'birthstar', 'mobile', 'email', 'date', 'address', 'booking_id', 'total_price')
        }),
        ('Offerings', {
            'fields': ('offerings',)
        }),
    )

    filter_horizontal = ('offerings',)

    @admin.display(description="Total Price (₹)")
    def display_total_price(self, obj):
        return f'₹ {obj.total_price}'

    @admin.display(description="Status")
    def booking_status(self, obj):
          

    # ✅ Prevent NoReverseMatch error
        def view_on_site(self, obj):
            return None  # ✅ Explicitly override to prevent errors

# ✅ Auto-update total_price when Offerings are changed
@receiver(m2m_changed, sender=Booking.offerings.through)
def update_total_price(sender, instance, action, **kwargs):
    if action in ["post_add", "post_remove", "post_clear"]:
        if not hasattr(instance, '_prevent_signal_loop'):  # ✅ Prevent infinite recursion
            instance._prevent_signal_loop = True  # Set flag
            total = instance.offerings.aggregate(total=Sum('price'))['total'] or 0
            instance.total_price = total
            instance.save(update_fields=["total_price"])
            del instance._prevent_signal_loop  # Remove flag after saving