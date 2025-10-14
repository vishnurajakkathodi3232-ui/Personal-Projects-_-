from django.test import TestCase
from booking.models import Category, Offering, Booking

class BookingTestCase(TestCase):

    def setUp(self):
        """Set up initial test data"""
        self.category = Category.objects.create(name="Ganapathi")
        self.offering1 = Offering.objects.create(category=self.category, name="Ganapathi Homam", price=500)
        self.offering2 = Offering.objects.create(category=self.category, name="Archana", price=50)

    def test_category_creation(self):
        """Test if category is created successfully"""
        self.assertEqual(str(self.category), "Ganapathi")

    def test_offering_creation(self):
        """Test if offerings are created and linked to the category"""
        self.assertEqual(self.offering1.category.name, "Ganapathi")
        self.assertEqual(self.offering2.price, 50)

    def test_booking_creation(self):
        """Test if a booking can be created successfully"""
        booking = Booking.objects.create(name="Vishnu", birthstar="Aswathy", mobile="9876543210")
        booking.offerings.add(self.offering1, self.offering2)  # Add offerings

        booking.refresh_from_db()  # Reload data from DB
        self.assertEqual(booking.total_price, 550)  # ✅ 500 + 50 = 550

    def test_booking_price_updates(self):
        """Test if total price updates correctly when offerings change"""
        booking = Booking.objects.create(name="Vishnu", birthstar="Aswathy", mobile="9876543210")
        booking.offerings.add(self.offering1)
        booking.refresh_from_db()
        self.assertEqual(booking.total_price, 500)

        booking.offerings.add(self.offering2)  # Adding another offering
        booking.refresh_from_db()
        self.assertEqual(booking.total_price, 550)  # ✅ 500 + 50

        booking.offerings.remove(self.offering1)  # Removing one offering
        booking.refresh_from_db()
        self.assertEqual(booking.total_price, 50)  # ✅ Only 50 remains

