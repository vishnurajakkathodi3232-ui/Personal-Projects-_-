from django.urls import path
from django.contrib import admin
from . import views
from booking.views import signup_view  # ✅ Corrected import
from .views import temple_history


app_name = "booking"  # 🏷️ Namespace for the booking app

urlpatterns = [
    # 🏠 Home Page
    path('', views.home, name='home'),  # 🔹 Ensure `home` exists in `views.py`

    # 📌 Offerings & Booking
    path('offerings/', views.offerings, name='offerings'),
    path('make_booking/<int:offering_id>/', views.make_booking, name='make_booking'),  # ✅ Restored make_booking
    
    # 🔐 Admin Panel
    path('admin/', admin.site.urls),

    # 🛒 Cart System
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/review/', views.review_bookings, name='review_bookings'),

    # 🛍️ Booking Details & History
    
    path('booking/<int:booking_id>/', views.booking_detail, name='booking_detail'),
    path('booking/history/', views.booking_history, name='booking_history'),
    path('booking/lookup/', views.guest_booking_lookup, name='guest_booking_lookup'),

    # 🔐 Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
      
     # ✅ Fixed import issue
    path('signup/', signup_view, name='signup'), 


    # 🎉 Booking Success Page
    path('booking-success/<int:booking_id>/', views.booking_success, name='booking_success'),

    # 💳 Booking & Payment
    path('payment/<int:booking_id>/', views.payment_page, name='payment_page'),  # ✅ Fixed <str:booking_id> to <int:booking_id>
    path('payment/success/', views.payment_success, name='payment_success'),

    # 🔢 Cart Count API
    path('cart/count/', views.get_cart_count, name='get_cart_count'),

    # 📞 Contact & Temple History
    path('contact/', views.contact, name='contact'),
    path('temple-history/', temple_history, name='temple_history'),

    
]
