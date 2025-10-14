from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Offering, Booking, BIRTHSTAR_CHOICES  # ✅ Corrected import
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User  # ✅ Import User model
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .forms import BookingForm
from .utils import send_email_to_user
from booking.models import Category


# 🏠 Home Page
def home(request):
    return render(request, 'home.html')  # ✅ Ensure correct path



# 📌 View for all offerings
def offerings(request):
    offerings = Offering.objects.all()
    return render(request, 'offerings.html', {'offerings': offerings})

# 🏠 Temple History
def temple_history(request):
    return render(request, 'booking/temple_history.html')

# 📚 Booking History (Logged-in Users & Guest Lookup)
@login_required
def booking_history(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'booking/booking_history.html', {'bookings': bookings})

def guest_booking_lookup(request):
    if request.method == "POST":
        try:
            booking_id = int(request.POST.get("booking_id", 0))  # Convert safely
        except ValueError:
            booking_id = None
        
        if booking_id and Booking.objects.filter(id=booking_id).exists():
            
            return redirect(reverse('booking_detail', kwargs={"booking_id": booking_id}))

        return render(request, 'booking/booking_history.html', {'guest_lookup': True, 'error': "Booking ID not found."})
    
    return render(request, 'booking/booking_history.html', {'guest_lookup': True})

# ✅ Review Bookings
def review_bookings(request):
    cart = request.session.get("cart", [])
    if not isinstance(cart, list):  # Ensure cart is a list
        cart = []
    total_price = sum(item.get('price', 0) for item in cart)
    return render(request, 'booking/review_bookings.html', {'cart': cart, 'total_price': total_price})

# 🛍️ Add Booking to Cart (AJAX)
@csrf_exempt
@require_POST
def add_to_cart(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
        offering_id = data.get("offering_id")
        name = data.get("name", "").strip()
        birthstar = data.get("birthstar", "").strip()
        mobile = data.get("mobile", "").strip()
        date = data.get("date", "").strip()
        address = data.get("address", "").strip()

        if not offering_id or not name or not mobile or not date:
            return JsonResponse({"success": False, "message": "Missing required fields: Offering, Name, Mobile, Date"}, status=400)

        offering = get_object_or_404(Offering, id=offering_id)

        cart = request.session.get("cart", [])
        if not isinstance(cart, list):
            cart = []

        cart.append({
            "offering_id": offering.id,
            "offering_name": offering.name,
            "price": offering.price or 0,
            "name": name,
            "birthstar": birthstar,
            "mobile": mobile,
            "date": date,
            "address": address,
        })

        request.session["cart"] = cart
        request.session.modified = True

        return JsonResponse({"success": True, "message": "Offering added to cart!", "cart_count": len(cart)})
    
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "message": "Invalid JSON format"}, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "message": f"Unexpected error: {str(e)}"}, status=400)



BIRTHSTAR_CHOICES = [
    ('Aswathy', 'Aswathy'), ('Bharani', 'Bharani'), ('Karthika', 'Karthika'), ('Rohini', 'Rohini'),
    ('Mageeram', 'Mageeram'), ('Thiruvathira', 'Thiruvathira'), ('Punardam', 'Punardam'), ('Pooyam', 'Pooyam'),
    ('Aayilyam', 'Aayilyam'), ('Magham', 'Magham'), ('Pooram', 'Pooram'), ('Uthram', 'Uthram'),
    ('Atham', 'Atham'), ('Chithira', 'Chithira'), ('Chothi', 'Chothi'), ('Vishakham', 'Vishakham'),
    ('Aneezham', 'Aneezham'), ('Thrikketta', 'Thrikketta'), ('Moolam', 'Moolam'), ('Pooradam', 'Pooradam'),
    ('Uthradam', 'Uthradam'), ('Thiruvonam', 'Thiruvonam'), ('Avittam', 'Avittam'), ('Chathayam', 'Chathayam'),
    ('Pooruruttathi', 'Pooruruttathi'), ('Uthrattathi', 'Uthrattathi'), ('Revathi', 'Revathi')
]

# ✅ Booking Detail View
def booking_detail(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
    
        return render(request, 'booking/booking_detail.html', {'booking': booking})


from datetime import datetime

def make_booking(request, offering_id=None):
    name = "Guest"
    categories = Category.objects.all()  # Fetch all categories
    offerings = Offering.objects.all()   # Fetch all offerings
    selected_offering = None
    offerings_selected = []  

    if offering_id:
        selected_offering = get_object_or_404(Offering, id=offering_id)
        offerings_selected.append(str(offering_id))

    booking = None  

    if request.method == 'POST':
        name = request.POST.get('customer_name', '').strip()
        if not name:
            name = request.user.username if request.user.is_authenticated else "Guest"

        birthstar = request.POST.get('birthstar', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        date_str = request.POST.get('date', '').strip()  # ✅ Get the date as a string
        address = request.POST.get('address', '').strip()
        email = request.POST.get("email", "").strip()  # ✅ Get user email
        offerings_selected = request.POST.getlist('offerings')


        # ✅ Convert date string to datetime.date
        try:
            booking_date = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else None
        except ValueError:
            return render(request, 'booking/make_booking.html', {
                'offerings': offerings,
                'categories': categories,
                'selected_offering': selected_offering,
                'birthstars': BIRTHSTAR_CHOICES,
                'offering_id': offering_id,
                'error': "Invalid date format. Please use YYYY-MM-DD.",
                'offerings_selected': offerings_selected,
            })

        if not name or not mobile or not booking_date or not offerings_selected:
            return render(request, 'booking/make_booking.html', {
                'offerings': offerings,
                'categories': categories,
                'selected_offering': selected_offering,
                'birthstars': BIRTHSTAR_CHOICES,
                'offering_id': offering_id,
                'error': "All fields are required.",
                'offerings_selected': offerings_selected,
            })

        if birthstar and birthstar not in dict(BIRTHSTAR_CHOICES):
            return render(request, 'booking/make_booking.html', {
                'offerings': offerings,
                'categories': categories,
                'selected_offering': selected_offering,
                'birthstars': BIRTHSTAR_CHOICES,
                'offering_id': offering_id,
                'error': "Invalid birthstar selection.",
                'offerings_selected': offerings_selected,
            })
        
        offering_objects = Offering.objects.filter(id__in=offerings_selected)

        if not offering_objects.exists():
            return render(request, 'booking/make_booking.html', {
        'offerings': offerings,
        'categories': categories,
        'selected_offering': selected_offering,
        'birthstars': BIRTHSTAR_CHOICES,
        'offering_id': offering_id,
        'error': "Invalid offering selection.",
        'offerings_selected': offerings_selected,
    })


        total_price = sum(o.price or 0 for o in offering_objects)

        booking = Booking.objects.create(
            user=request.user if request.user.is_authenticated else None,
            name=name,
            birthstar=birthstar,
            mobile=mobile,
            date=booking_date,  # ✅ Fixed: Use converted date
            address=address,
            total_price=total_price,
            payment_status=False  
        )

        booking.offerings.set(offering_objects)
        booking.save()

        if not booking.id:
            print("❌ Booking ID not assigned! Something went wrong.")

        print(f"Booking ID: {booking.id}") 
        print(f"Booking Object: {booking}")  

        # ✅ Call the new function from `utils.py`
        send_email_to_user(settings.DEFAULT_FROM_EMAIL, email, booking.id)  # ✅ Use system-configured email


        return redirect(reverse('booking:booking_success', kwargs={"booking_id": booking.id}))

    return render(request, 'booking/make_booking.html', {
        'offerings': offerings,
        'categories': categories,
        'selected_offering': selected_offering,
        'birthstars': BIRTHSTAR_CHOICES,
        'offering_id': offering_id,
        'offerings_selected': offerings_selected  
    })

# 💷 Payment Page
@login_required
def payment_page(request):
    user_bookings = Booking.objects.filter(user=request.user, payment_status=False).order_by('-created_at')
    total_amount = sum(booking.total_price or 0 for booking in user_bookings)

    if not user_bookings.exists() or total_amount == 0:
        return redirect('booking:offerings')  # ✅ Ensured proper redirect path

    if request.method == "POST":
        user_bookings.update(payment_status=True, payment_date=timezone.now())
        return redirect('booking:payment_success')

    return render(request, 'booking/payment.html', {'bookings': user_bookings, 'total_amount': total_amount})

# ✅ Payment Success Page
@login_required
def payment_success(request):
    latest_booking = Booking.objects.filter(user=request.user, payment_status=True).order_by('-id').first()
    if not latest_booking:
        return redirect("home")  # ✅ Redirect if no valid booking found
    return render(request, 'booking/payment_success.html', {'booking_id': latest_booking.id})  # ✅ Ensure ID is passed

# 🛡️ Authentication Views
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")
        return render(request, "auth/login.html", {"error": "Invalid credentials"})  # ✅ Fixed template path
    return render(request, "auth/login.html")  # ✅ Fixed template path

@login_required
def logout_view(request):
    logout(request)
    return redirect("home")
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        # Check if passwords match
        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect("signup")  # Check namespace if needed

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken.")
            return redirect("booking:signup")

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered.")
            return redirect("signup")

        # Create new user
        user = User.objects.create_user(username=username, email=email, password=password1)
        user.save()

        # Auto-login after successful registration
        login(request, user)

        messages.success(request, "Registration successful! You are now logged in.")
        return redirect("home")  # Change to your homepage or dashboard

    return render(request, "auth/signup.html")  # ✅ Ensure this template exists

# 📞 Contact Page
def contact(request):
    return render(request, "contact.html")


# 🛒 Get Cart Count
def get_cart_count(request):
    cart = request.session.get("cart", [])
    if not isinstance(cart, list):
        cart = []
    return JsonResponse({"count": len(cart)})

def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, 'booking/booking_success.html', {'booking': booking})

def temple_history(request):
    return render(request, 'temple_history.html')


