from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail, BadHeaderError
from django.http import HttpResponse
from .models import Donation
from django.views.decorators.http import require_POST


def donations_home(request):
    return render(request, 'donations/donations.html')


def donation_review(request):
    if request.method == "POST":
        donation = Donation.objects.create(
            name=request.POST['name'],
            address=request.POST['address'],
            mobile=request.POST['mobile'],
            email=request.POST['email'],
            donation_type=request.POST['donation_type'],
            amount=request.POST['amount']
        )
        return render(request, 'donations/donation_review.html', {'donation': donation})  # ✅ Fixed path

    return redirect('donations:donations_home')  # ✅ Fixed redirection


def donation_payment(request):
    if request.method == "POST":
        donation_id = request.POST.get('donation_id')

        if not donation_id:  # ✅ Prevents crash if missing
            return redirect('donations:donations_home')

        donation = get_object_or_404(Donation, id=donation_id)

        # Simulate Payment Success
        donation.is_paid = True
        donation.save()

        # Send Confirmation Email with Error Handling
        try:
            send_mail(
                subject="Temple Donation Confirmation",
                message=f"Dear {donation.name},\n\nYour donation of ₹{donation.amount} for {donation.donation_type} has been received.\nThank you for your support!\n\nSivankunnu Temple Administration",
                from_email="templeauthorityxyz@gmail.com",  # ✅ Ensure EMAIL settings exist in settings.py
                recipient_list=[donation.email],
                fail_silently=False  # ✅ Ensures errors are raised
            )
        except BadHeaderError:
            return HttpResponse("Invalid header found.")  # Debugging response
        except Exception as e:
            return HttpResponse(f"Email Error: {e}")  # ✅ Displays actual error

        return render(request, 'donations/donation_success.html', {'donation': donation})  # ✅ Fixed path

    return redirect('donations:donations_home')  # ✅ Fixed redirection
