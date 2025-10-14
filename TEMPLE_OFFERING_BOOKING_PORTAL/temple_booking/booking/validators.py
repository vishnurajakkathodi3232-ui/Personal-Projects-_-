import re
from django.core.exceptions import ValidationError

def mobile_validator(value):
    """
    Validator to ensure the mobile number:
    - Contains exactly 10 digits
    - Starts with 6, 7, 8, or 9 (Valid for Indian numbers)
    """
    if not re.fullmatch(r"[6789]\d{9}", value):
        raise ValidationError("Enter a valid 10-digit Indian mobile number starting with 6, 7, 8, or 9.")
