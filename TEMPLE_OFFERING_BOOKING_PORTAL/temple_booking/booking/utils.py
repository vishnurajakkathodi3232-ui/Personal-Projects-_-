from django.core.mail import send_mail
from django.conf import settings

def send_email_to_user(user_email, booking_id):
    """
    Sends a booking confirmation email from the admin email to the user.

    :param user_email: The recipient's email (User Email)
    :param booking_id: The booking ID for reference
    """
    subject = "Temple Booking Confirmation"
    message = (
        f"Dear Devotee,\n\n"
        f"Your booking has been confirmed successfully!\n"
        f"Booking ID: {booking_id}\n\n"
        f"Thank you for your devotion.\nTemple Administration"
    )

    sender_email = settings.EMAIL_HOST_USER  # ✅ Get sender email from settings.py

    try:
        send_mail(
            subject,
            message,
            sender_email,  # ✅ Uses settings.EMAIL_HOST_USER instead of passing manually
            [user_email],  # Receiver: User's Email
            fail_silently=False,
        )
        print(f"✅ Email sent successfully to {user_email}")
    except Exception as e:
        print(f"❌ Email sending failed: {e}")
