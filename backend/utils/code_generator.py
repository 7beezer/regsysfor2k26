"""
Generate school codes in C##-### format.
"""
import random
import string


def generate_school_code(registration_model=None):
    """
    Generate a school code in the format: C##-###
    Where ## is a 2-digit year (25 for 2025, 26 for 2026) and ### is a 3-digit number.
    """
    year = 26  # CODE2K26
    max_attempts = 100
    
    for _ in range(max_attempts):
        # Generate 3 random digits
        number_part = ''.join(random.choices(string.digits, k=3))
        code = f"C{year}-{number_part}"
        
        # Check if code already exists if model is provided
        if registration_model:
            if not registration_model.objects.filter(school_code=code).exists():
                return code
        else:
            return code
    
    # Fallback: add more randomness if collision occurs
    return f"C{year}-{''.join(random.choices(string.digits, k=3))}-{''.join(random.choices(string.ascii_uppercase, k=1))}"

