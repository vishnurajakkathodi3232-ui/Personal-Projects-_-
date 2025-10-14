from django.urls import path
from .views import donations_home, donation_review, donation_payment

# ✅ Ensuring namespace consistency
app_name = 'donations'

urlpatterns = [
    path('', donations_home, name='donations_home'),  # 🔹 Renamed name to avoid confusion with the app name
    path('review/', donation_review, name='donation_review'),
    path('payment/', donation_payment, name='donation_payment'),
]
