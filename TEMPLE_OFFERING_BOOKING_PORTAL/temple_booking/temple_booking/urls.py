from django.contrib import admin
from django.urls import path, include
from booking.views import home, login_view, logout_view, contact  # ✅ Proper Import
from booking.views import temple_history
from django.views.generic import TemplateView

# 🔹 Customizing Admin Panel Header
admin.site.site_header = "Temple Booking Admin"
admin.site.site_title = "Temple Booking Portal"
admin.site.index_title = "Welcome to Temple Booking Management"

urlpatterns = [
    # 🔹 Admin Panel

    
    path('admin/', admin.site.urls),

    # 🏠 Home Page (Ensures Home is Not Overwritten)
    path('', home, name='home'),

    # 🔹 Booking & Offerings URLs
    
    path('booking/', include(('booking.urls', 'booking'), namespace='booking')),  # ✅ Ensure correct structure

    # 💰 Donations App (Ensure `app_name = 'donations'` is set in donations/urls.py)
    path('donations/', include('donations.urls', namespace='donations')),

    # 🔐 Authentication (Login / Logout)
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    # 📞 Contact Us Page
    path('contact/', contact, name='contact'),  
    path('temple-history/', temple_history, name='temple_history'),
]
